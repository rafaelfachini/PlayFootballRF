"""Monta o vídeo a partir de um EDL (scripts/edl_<nome>.py), da narração pronta, dos cortes, das fotos e dos cards.

uso: python3 scripts/montar_video.py scripts/edl_<jogador>.py <saida.mp4> [--music arquivo.mp3] [--final] [--sheet-only]
  --final       codificação final (mais lenta e com mais qualidade); sem ele, sai uma prévia rápida em 1080p
  --music       trilha da Biblioteca de Áudio do YouTube (vai em ducking sob a voz, fade-out de 4 s)
  --sheet-only  não renderiza nada: só confere as regras e lista as cenas
  --res 960x540      resolução de saída (prévia em 540p; os cards são renderizados em 1080p e reduzidos)
  --trechos "a-b,c-d" --audio mix.wav   prévia só dos trechos corrigidos (segundos do vídeo): renderiza só as cenas e os cards
                     desses trechos e junta os trechos num arquivo só, com a minutagem do vídeo no canto e o áudio da mix
  --dump <arq.json>  grava o trecho escolhido de cada cena (para travar as cenas que não mudam numa correção: clip(..., fix=True));
                     com --so-dump, só grava e sai

Regras do CLAUDE.md aplicadas aqui: janela sem corte interno em cada clipe (detecção de cena), cena mínima de 2 s,
nenhum trecho repetido em menos de 60 s, recorte de logo/placar, sem bordas pretas (fundo desfocado para fonte
vertical), Ken Burns em toda foto, cards com movimento até o fim, voz tratada sem redução de ruído, -14 LUFS.
Grava também <saida>_folha_*.jpg (início, meio e fim de cada cena, já com os cards) e <saida>_relatorio.md.

Opcionais no EDL:
  GRADE = [(t0, t1, "bw" | "cold"), ...]  preto e branco (piada dos nomes) ou cor fria e dessaturada (cenas sensíveis), por
                                          intervalo de tempo, aplicados antes dos cards (os cards ficam em cor)
  PLAYER = ("Musiala", "musiala")         nome do jogador e prefixo das fotos dele (resumo da composição)
  NOT_PLAYER = {...}                      cortes que não mostram o jogador (pessoas citadas, estádios), além de SUPPORT
  SUPPORT_LONG_OK = {...}                 apoios que podem passar de ~3 s
  clip(..., iv=True)                      cena de entrevista/bastidor dentro de uma fonte de lances (fora do limite de 4 s)
"""
import sys, os, json, hashlib, subprocess, importlib.util
import numpy as np
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
args = sys.argv[1:]
spec = importlib.util.spec_from_file_location("edl", args[0]); edl = importlib.util.module_from_spec(spec); spec.loader.exec_module(edl)
OUT = args[1]
FINAL = "--final" in args; SHEET_ONLY = "--sheet-only" in args
MUSIC = args[args.index("--music") + 1] if "--music" in args else None
FPS, SR, Wd, Hd = 30, 48000, 1920, 1080
if "--res" in args: Wd, Hd = map(int, args[args.index("--res") + 1].split("x"))
TRECHOS = [tuple(map(float, x.split("-"))) for x in args[args.index("--trechos") + 1].split(",")] if "--trechos" in args else None
no_trecho = lambda a, b: TRECHOS is None or any(a < y and x < b for x, y in TRECHOS)
B = "build/" + os.path.splitext(os.path.basename(OUT))[0]; os.makedirs(f"{B}/shots", exist_ok=True); os.makedirs("build/cards", exist_ok=True)
ENC = ["-c:v", "libx264", "-preset", "medium" if FINAL else "veryfast", "-crf", "17" if FINAL else "21", "-pix_fmt", "yuv420p", "-an"]


def sh(*a):
    for _ in range(3):  # "Assertion pkt failed": vídeo com carimbos de tempo quebrados -> recodificar uma cópia limpa e repetir
        r = subprocess.run(a, capture_output=True, text=True)
        if not (r.returncode and "Assertion" in r.stderr): break
        a = list(a)
        for i, x in enumerate(a):
            if isinstance(x, str) and x.startswith("footage/cuts/") and x.endswith(".mp4") and i and a[i - 1] == "-i":
                fx = "build/fix/" + os.path.basename(x); os.makedirs("build/fix", exist_ok=True)
                if not os.path.exists(fx):
                    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", x, "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
                                    "-pix_fmt", "yuv420p", "-c:a", "copy", fx], capture_output=True)
                a[i] = fx
    if r.returncode: raise SystemExit(" ".join(map(str, a))[:600] + "\n" + r.stderr[-2000:])
    return r.stdout


def dur_of(f): return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f))


_wh = {}
def wh(f):
    if f not in _wh:
        w, h = sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f).strip().split(",")[:2]
        _wh[f] = (int(w), int(h))
    return _wh[f]


TOTAL = dur_of(edl.AUDIO)
fr = lambda t: int(round(t * FPS))
# ---------- shots (início e fim em quadros inteiros: a soma bate com a narração) ----------
S = sorted(edl.S, key=lambda x: x[0])
shots = []
for i, (t, x) in enumerate(S):
    f0 = 0 if i == 0 else fr(t); f1 = fr(S[i + 1][0]) if i + 1 < len(S) else fr(TOTAL)
    shots.append(dict(i=i, t=f0 / FPS, end=f1 / FPS, n=f1 - f0, dur=(f1 - f0) / FPS, **x))
warn = []


def label(s):
    if s["k"] == "split": return "split " + "+".join(p["cut"] for p in s["panels"])
    if s["k"] == "insta": return "insta " + s["img"]
    return s.get("cut") or s.get("f") or s["p"]["type"]


def cut_file(cut):  # cópia recodificada em build/fix quando o original tem carimbos de tempo quebrados (ffmpeg aborta)
    fx = f"build/fix/{cut}.mp4"
    return fx if os.path.exists(fx) else f"footage/cuts/{cut}.mp4"
MISSING = []  # (t, what): cuts/images still to download -> rendered as a slate in the preview
for s_ in shots:
    for c in ([s_["cut"]] if s_["k"] == "clip" else [p["cut"] for p in s_["panels"]] if s_["k"] == "split" else []):
        if not os.path.exists(cut_file(c)): MISSING.append((s_["t"], c))
    if s_["k"] == "img" and not os.path.exists(f"images/{s_['f']}"): MISSING.append((s_["t"], s_["f"]))
    if s_["k"] == "insta" and not os.path.exists(f"images/{s_['img']}"): MISSING.append((s_["t"], s_["img"]))
    s_["missing"] = any(abs(t - s_["t"]) < 1e-6 for t, _ in MISSING)


# ---------- cards ----------
def card_params(p, t0, t1):
    p = json.loads(json.dumps(p)); p["dur"] = round(t1 - t0, 3)
    for k, v in (p.pop("cue", None) or {}).items():
        rel = round(max(0.05, v - t0), 3)
        if "." in k:
            key, idx = k.split("."); lst = p.setdefault(key, []); idx = int(idx)
            lst.extend([None] * (idx + 1 - len(lst))); lst[idx] = rel
        else: p[k] = rel
    return p


jobs = []
for s in shots:
    if s["k"] == "card":
        s["params"] = card_params(s["p"], s["t"], s["end"]); jobs.append((s["params"], False))
for o in edl.OVER:
    o["params"] = card_params(o["p"], o["t0"], o["t1"]); jobs.append((o["params"], True))
from card_hash import card_src  # só o código compartilhado + a função do tipo: mexer em um tipo não renderiza os outros


def card_file(p, alpha):
    h = hashlib.md5((json.dumps(p, sort_keys=True, ensure_ascii=False) + card_src(p["type"])).encode()).hexdigest()[:16]
    return f"build/cards/{h}.{'mov' if alpha else 'mp4'}"


def render_card(job):
    p, alpha = job; out = card_file(p, alpha)
    if os.path.exists(out): return "cache"
    a = ["node", "scripts/render_mg.js", "mg/cards.html", out + ".tmp." + ("mov" if alpha else "mp4"), str(FPS), "--hash", json.dumps(p, ensure_ascii=False)]
    if alpha: a.append("--alpha")
    sh(*a); os.replace(a[3], out); return "ok"


# ---------- clip windows ----------
_sc = {}
def scenes(f):
    # a detecção de cena num corte longo leva minutos: o resultado fica guardado em build/scenes (chave: nome, tamanho e data do arquivo)
    if f not in _sc:
        st = os.stat(f); ck = f"build/scenes/{os.path.basename(f)}_{st.st_size}_{int(st.st_mtime)}.json"
        if os.path.exists(ck): _sc[f] = json.load(open(ck))
        else:
            r = subprocess.run(["ffmpeg", "-i", f, "-vf", "select='gt(scene,0.2)',showinfo", "-f", "null", "-"], capture_output=True, text=True)
            _sc[f] = [float(l.split("pts_time:")[1].split()[0]) for l in r.stderr.splitlines() if "pts_time:" in l]
            os.makedirs("build/scenes", exist_ok=True); json.dump(_sc[f], open(ck, "w"))
    return _sc[f]


used = {}  # clip -> [(a, b, t)]
def pick(s):
    cut = s["cut"]; f = cut_file(cut); s["file"] = f
    if not os.path.exists(f): return s["ss"]
    need = s["dur"] * s["slow"]; D = dur_of(f) - 0.1; bad = edl.EXCLUDE.get(cut, [])
    if s.get("fix"):  # trecho travado (correções: a cena fica igual à versão aprovada; ver --dump)
        used.setdefault(cut, []).append((s["ss"], s["ss"] + need, s["t"])); return s["ss"]
    # falsos cortes (câmera rápida) conferidos quadro a quadro: SCENE_IGNORE = {corte: [(a, b), ...]} no EDL
    sc = [c for c in scenes(f) if not any(a < c < b for a, b in getattr(edl, "SCENE_IGNORE", {}).get(cut, []))]
    ok = lambda x: x >= 0 and x + need <= D and not any(x - .04 < c < x + need + .04 for c in sc) and not any(x < b1 and b0 < x + need for b0, b1 in bad)
    fresh = lambda x: not any(x < b and a < x + need and abs(s["t"] - t) < 60 for a, b, t in used.get(cut, []))
    for want in (True, False):
        for d in np.arange(0, 40, .1):
            for x in (s["ss"] + d, s["ss"] - d):
                if ok(x) and (fresh(x) or not want):
                    if not fresh(x): warn.append(f"REPETIÇÃO {cut}@{x:.1f} em {s['t']:.1f}s (usado há menos de 60 s)")
                    if abs(x - s["ss"]) > 1.5: warn.append(f"{cut}: janela pedida {s['ss']} -> {x:.1f} (corte interno ou fim do arquivo) em {s['t']:.1f}s")
                    used.setdefault(cut, []).append((x, x + need, s["t"])); return round(x, 2)
    warn.append(f"SEM JANELA LIMPA {cut} ({need:.1f}s) em {s['t']:.1f}s"); return s["ss"]


for s in shots:
    if s["k"] == "clip": s["ss0"] = pick(s)
    if s["k"] == "split":
        for q in s["panels"]:
            sub = dict(cut=q["cut"], ss=q["ss"], slow=q.get("slow", 1), dur=s["end"] - q["t"], t=q["t"], fix=q.get("fix")); q["ss0"] = pick(sub); q["file"] = cut_file(q["cut"])


if "--dump" in args:  # trecho escolhido de cada cena, para travar as cenas que não mudam numa correção
    dp = args[args.index("--dump") + 1]
    json.dump([dict(t=s["t"], k=s["k"], cut=s.get("cut"), ss=s.get("ss"), ss0=s.get("ss0"), slow=s.get("slow"), dur=s["dur"])
               for s in shots], open(dp, "w"), indent=0)
    if "--so-dump" in args: sys.exit(0)


def cropdet(f, ss, d):
    r = subprocess.run(["ffmpeg", "-ss", f"{ss:.2f}", "-i", f, "-t", f"{min(d, 4):.2f}", "-vf", "cropdetect=limit=24:round=2:reset=0", "-f", "null", "-"], capture_output=True, text=True)
    c = [l.split("crop=")[-1].strip() for l in r.stderr.splitlines() if "crop=" in l]
    if not c: return None
    w, h, x, y = map(int, c[-1].split(":")); W0, H0 = wh(f)
    return (w, h, x, y) if w > 0 and h > 0 and (w < W0 - 16 or h < H0 - 16) else None


# ---------- rule checks ----------
def checks():
    rep = []
    for s in shots:
        if s["dur"] < 2 - 1e-6: rep.append(f"CENA CURTA {s['t']:.1f}s {label(s)} {s['dur']:.2f}s")
    # same photo (any crop) within 60 s
    last = {}
    for s in shots:
        if s["k"] == "img":
            if s["f"] in last and s["t"] - last[s["f"]] < 60: rep.append(f"FOTO REPETIDA {s['f']} em {s['t']:.1f}s (há {s['t'] - last[s['f']]:.0f}s)")
            last[s["f"]] = s["end"]
    # copyright limits
    uses = {}
    for s in shots:
        if s["k"] == "clip" and s["cut"] in edl.SOURCE:
            src = edl.SOURCE[s["cut"]]; uses.setdefault(src, []).append(s)
    for src, ss in uses.items():
        tier = edl.TIER[src]; lim = 3.1 if tier == "red" else 4.3
        if tier not in ("red", "yellow"): continue  # entrevistas e coletivas: sem limite de usos nem de duração
        mx = getattr(edl, "SOURCE_MAX", {}).get(src, 2)
        if len(ss) > mx: rep.append(f"FONTE {tier} {src} usada {len(ss)}x (máx. {mx})")
        for s in ss:
            if s["dur"] > lim and s["cut"] not in getattr(edl, "INTERVIEW", set()) and not s.get("iv"): rep.append(f"FONTE {tier} {src} {s['dur']:.1f}s em {s['t']:.1f}s (máx. {lim:.0f}s)")
    # photos: at most 5% of the video
    imgt = sum(s["dur"] for s in shots if s["k"] in ("img", "insta"))
    if imgt > 0.05 * TOTAL + 1e-6: rep.append(f"FOTOS {imgt:.0f}s = {100 * imgt / TOTAL:.1f}% do vídeo (máx. 5%)")
    # highlights (scenepack / broadcast) max 4 s per use
    for s in shots:
        if s["k"] == "clip" and edl.TIER.get(edl.SOURCE.get(s["cut"], ""), "") in ("red", "yellow") and s["dur"] > 4.05 and s["cut"] not in getattr(edl, "INTERVIEW", set()) and not s.get("iv"):
            rep.append(f"HIGHLIGHT LONGO {s['cut']} {s['dur']:.1f}s em {s['t']:.1f}s (máx. 4 s)")
    # support imagery (not the player) max ~3 s
    for s in shots:
        if (s.get("f") in edl.SUPPORT or s.get("cut") in edl.SUPPORT) and s["dur"] > 3.3 and s.get("cut") not in getattr(edl, "SUPPORT_LONG_OK", set()):
            rep.append(f"APOIO LONGO {label(s)} {s['dur']:.1f}s em {s['t']:.1f}s")
    # A/B alternation: never 3 of the same model in a row
    seq = sorted([(s["t"], s["p"]["type"][0]) for s in shots if s["k"] == "card"] + [(o["t0"], o["p"]["type"][0]) for o in edl.OVER])
    for i in range(2, len(seq)):
        if seq[i][1] == seq[i - 1][1] == seq[i - 2][1]: rep.append(f"MODELO {seq[i][1]} 3x SEGUIDAS em {seq[i][0]:.1f}s")
    return rep, seq


rep, seq = checks()
tot = {"clip": 0, "img": 0, "card": 0, "split": 0, "insta": 0}
for s in shots: tot[s["k"]] += s["dur"]
ovt = sum(o["t1"] - o["t0"] for o in edl.OVER)
PNAME, PPREF = getattr(edl, "PLAYER", ("Jogador", "jogador")); NOTP = set(edl.SUPPORT) | set(getattr(edl, "NOT_PLAYER", set()))
garn = sum(s["dur"] for s in shots if (s["k"] == "img" and s["f"].startswith(PPREF)) or (s["k"] == "clip" and s["cut"] not in NOTP))
summary = [f"duração {TOTAL:.1f}s, {len(shots)} cenas, {len(edl.OVER)} sobreposições",
           "composição: " + ", ".join(f"{k} {v:.0f}s ({100 * v / TOTAL:.0f}%)" for k, v in tot.items()) + f"; sobreposições {ovt:.0f}s",
           f"{PNAME} na tela (fotos e clipes dele): {garn:.0f}s ({100 * garn / TOTAL:.0f}%), mais os cards por cima",
           "sequência de modelos: " + "".join(m for _, m in seq)]
if MISSING: summary.append(f"FALTA BAIXAR ({len(set(c for _, c in MISSING))}): " + ", ".join(sorted(set(c for _, c in MISSING))))
print("\n".join(summary)); print("\n".join(rep + warn) or "regras: ok")
if SHEET_ONLY:
    for s in shots: print(f"{s['t']:7.2f} {s['dur']:5.2f} {s['k']:4s} {label(s)} {s.get('ss0', '')}")
    sys.exit(0)

if TRECHOS:  # só os cards dos trechos
    jobs = [(s["params"], False) for s in shots if s["k"] == "card" and no_trecho(s["t"], s["end"])] + \
           [(o["params"], True) for o in edl.OVER if no_trecho(o["t0"], o["t1"])]
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(render_card, jobs): pass
print("cards ok", flush=True)


# ---------- render shots ----------
def esc(t): return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")


RCODE = hashlib.md5(open(__file__, "rb").read()).hexdigest().encode()  # código mudou: renderiza de novo


def render(s):
    out = f"{B}/shots/{s['i']:03d}.mp4"; n = s["n"]
    key = hashlib.md5(json.dumps({k: v for k, v in s.items() if k not in ("i",)}, sort_keys=True, default=str).encode() + str(FINAL).encode() + f"{Wd}x{Hd}".encode() + (card_file(s["params"], False).encode() if s["k"] == "card" else b"") + (open("mg/insta.html", "rb").read() + open(f"images/{s['img']}", "rb").read()[:4096] if s["k"] == "insta" else b"") + RCODE).hexdigest()
    if os.path.exists(out) and os.path.exists(out + ".key") and open(out + ".key").read() == key: return s
    if s.get("missing"):
        what = esc("FALTA BAIXAR: " + label(s)); fnt = "mg/fonts/BebasNeue-Regular.ttf"
        sh("ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x3a2215:s={Wd}x{Hd}:r={FPS}", "-vf",
           f"drawtext=fontfile={fnt}:text='{what}':fontcolor=0xf6f2ea:fontsize=64:x=(w-tw)/2+20*sin(t):y=(h-th)/2", "-frames:v", str(n), *ENC, out)
    elif s["k"] == "insta":
        p = dict(img="../images/" + s["img"], dur=round(s["dur"], 3), box=s["box"], lines=s.get("lines"), tZoom=s.get("tZoom", .3),
                 tHl=round(max(.1, s["tHl"] - s["t"]), 3), hlDur=s.get("hlDur", 1.8))
        for k_ in ("color", "dark"):
            if s.get(k_): p[k_] = s[k_]
        tmp = out + ".tmp.mp4"; sh("node", "scripts/render_mg.js", "mg/insta.html", tmp, str(FPS), "--hash", json.dumps(p))
        sh("ffmpeg", "-y", "-v", "error", "-i", tmp, "-vf", f"fps={FPS},tpad=stop_mode=clone:stop_duration=2,setsar=1", "-frames:v", str(n), *ENC, out); os.remove(tmp)
    elif s["k"] == "split":
        # vertical panels side by side, each appearing on its cue (the person named in the narration)
        N = len(s["panels"]); pw = Wd // N; ins = ["-f", "lavfi", "-i", f"color=c=0x24140b:s={Wd}x{Hd}:r={FPS}"]; fl = []; last = "0:v"
        for j, q in enumerate(s["panels"]):
            rel = max(0, q["t"] - s["t"]); need = s["end"] - q["t"]
            ins += ["-ss", f"{q['ss0']:.3f}", "-t", f"{need + .3:.3f}", "-i", q["file"]]
            ch = []
            wm = edl.WATERMARK_CROP.get(q["cut"])
            if wm: ch.append(f"crop=iw*{wm[2] - wm[0]:.3f}:ih*{wm[3] - wm[1]:.3f}:iw*{wm[0]:.3f}:ih*{wm[1]:.3f}")
            cx = q.get("cx", .5)
            ch += [f"fps={FPS}", f"scale=-2:{Hd}", f"crop={pw}:{Hd}:max(0\\,min(iw-{pw}\\,iw*{cx}-{pw // 2})):0", "format=rgba",
                   "fade=t=in:st=0:d=0.25:alpha=1", f"setpts=PTS-STARTPTS+{rel:.3f}/TB"]
            fl.append(f"[{j + 1}:v]{','.join(ch)}[p{j}];[{last}][p{j}]overlay=x={j * pw}:y=0:eof_action=pass[s{j}]"); last = f"s{j}"
        fl.append(f"[{last}]drawbox=x=0:y=0:w={Wd}:h={Hd}:color=0x0a0908@0:t=fill" + "".join(f",drawbox=x={j * pw - 3}:y=0:w=6:h={Hd}:color=0xf6f2ea:t=fill" for j in range(1, N)) + ",setsar=1[v]")
        sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[v]", "-frames:v", str(n), *ENC, out)
    elif s["k"] == "card":
        sh("ffmpeg", "-y", "-v", "error", "-i", card_file(s["params"], False), "-vf", f"fps={FPS},scale={Wd}:{Hd},tpad=stop_mode=clone:stop_duration=2,setsar=1", "-frames:v", str(n), *ENC, out)
    elif s["k"] == "img":
        f = f"images/{s['f']}"; W0, H0 = wh(f)
        z0, z1 = s["z0"], s["z1"]; fx, fy = s["fx"], s["fy"]; px, py = s.get("px", fx), s.get("py", fy)
        U = 3  # zoompan on a 3x canvas: sub-pixel smooth motion
        if s.get("fit") == "blur":
            # vertical photo: whole photo over a heavily blurred, dark, desaturated copy of itself
            pre = (f"split[a][b];[a]scale={Wd // 8}:{Hd // 8}:force_original_aspect_ratio=increase,crop={Wd // 8}:{Hd // 8},boxblur=6:3,"
                   f"scale={Wd}:{Hd},eq=brightness=-0.32:saturation=0.45[bg];"
                   f"[b]scale=-2:{Hd}[fg];[bg][fg]overlay=(W-w)/2:0,scale={Wd * U}:{Hd * U}")
            fx = fy = px = py = .5
        else:
            # fill: crop the 16:9 canvas around the focus point (not the centre), then zoom on the focus inside it
            sc = max(Wd * U / W0, Hd * U / H0); iw, ih = W0 * sc, H0 * sc
            ox = min(max(0, fx * iw - Wd * U / 2), iw - Wd * U); oy = min(max(0, fy * ih - Hd * U / 2), ih - Hd * U)
            pre = f"scale={int(round(iw))}:{int(round(ih))},crop={Wd * U}:{Hd * U}:{int(ox)}:{int(oy)}"
            tr = lambda a, b, o, size, full: (a * full - o) / size
            fx, px = tr(fx, 0, ox, Wd * U, iw), tr(px, 0, ox, Wd * U, iw); fy, py = tr(fy, 0, oy, Hd * U, ih), tr(py, 0, oy, Hd * U, ih)
        zz = f"({z0}+({z1}-{z0})*on/{n})"
        cx = f"(({fx})+(({px})-({fx}))*on/{n})*iw"; cy = f"(({fy})+(({py})-({fy}))*on/{n})*ih"
        xe = f"max(0,min(iw-iw/zoom,{cx}-iw/zoom/2))"; ye = f"max(0,min(ih-ih/zoom,{cy}-ih/zoom/2))"
        vf = f"{pre},zoompan=z='{zz}':x='{xe}':y='{ye}':d={n}:s={Wd}x{Hd}:fps={FPS},setsar=1"
        sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", f, "-filter_complex", vf, "-frames:v", str(n), *ENC, out)
    else:
        f, ss, slow = s["file"], s["ss0"], s["slow"]; need = s["dur"] * slow
        vf = []
        cd = cropdet(f, ss, need); w, h = wh(f)
        if cd: vf.append("crop=%d:%d:%d:%d" % cd); w, h = cd[0], cd[1]
        wm = s.get("crop") or edl.WATERMARK_CROP.get(s["cut"])  # crop por cena (zoom num lance) tem prioridade
        if wm:
            vf.append(f"crop=iw*{wm[2] - wm[0]:.3f}:ih*{wm[3] - wm[1]:.3f}:iw*{wm[0]:.3f}:ih*{wm[1]:.3f}"); w, h = w * (wm[2] - wm[0]), h * (wm[3] - wm[1])
        interp = slow != 1 and s.get("interp")  # câmera lenta forte num trecho curto: quadros intermediários por movimento (suave)
        if interp: pass
        elif slow != 1: vf.append(f"setpts=PTS/{slow},framerate=fps={FPS}")
        else: vf.append(f"fps={FPS}")
        if w / h < 1.6:
            vf.append(f"split[a][b];[a]scale={Wd}:{Hd}:force_original_aspect_ratio=increase,crop={Wd}:{Hd},boxblur=40:4,eq=brightness=-0.18[bg];"
                      f"[b]scale=-2:{Hd}[fg];[bg][fg]overlay=(W-w)/2:0")
        else:
            vf.append(f"scale={Wd}:{Hd}:force_original_aspect_ratio=increase,crop={Wd}:{Hd}")
        if interp: vf.append(f"setpts=PTS/{slow},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
        vf.append("setsar=1")
        sh("ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{need + 0.3:.3f}", "-i", f, "-filter_complex", ",".join(vf),
           "-frames:v", str(n), *ENC, out)
    got = int(sh("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out))
    if got != n:  # pad with slow last frames? no: a frozen frame is forbidden; stretch the shot instead
        tmp = out + ".fix.mp4"
        sh("ffmpeg", "-y", "-v", "error", "-i", out, "-vf", f"setpts=PTS*{n / max(got, 1):.5f},fps={FPS}", "-frames:v", str(n), *ENC, tmp); os.replace(tmp, out)
        if abs(got - n) > 2: warn.append(f"cena {s['i']} ({label(s)}): {got} quadros em vez de {n}, esticada")
    open(out + ".key", "w").write(key)
    return s


if TRECHOS:
    shots_r = [s for s in shots if no_trecho(s["t"], s["end"])]
    with ThreadPoolExecutor(3) as ex:
        for s in ex.map(render, shots_r): print(f"{s['i']:03d} {s['t']:7.2f} {s['dur']:5.2f} {s['k']:4s} {label(s)}", flush=True)
    MIX = args[args.index("--audio") + 1]; segs = []
    for j, (a, b) in enumerate(TRECHOS):
        ss_ = [s for s in shots if s["t"] < b and a < s["end"]]; t0s = ss_[0]["t"]
        lst = f"{B}/trecho_{j}.txt"; open(lst, "w").write("".join(f"file 'shots/{s['i']:03d}.mp4'\n" for s in ss_))
        base = f"{B}/trecho_{j}_base.mp4"; sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base)
        ovs = [o for o in sorted(edl.OVER, key=lambda o: o["t0"]) if o["t0"] < b and a < o["t1"]]
        ins, fl, last = ["-i", base], [], "0:v"
        for k, o in enumerate(ovs):
            ins += ["-itsoffset", f"{fr(o['t0']) / FPS - t0s:.4f}", "-i", card_file(o["params"], True)]
            fl.append(f"[{k + 1}:v]scale={Wd}:{Hd},format=rgba[o{k}];[{last}][o{k}]overlay=eof_action=pass:format=auto[v{k}]"); last = f"v{k}"
        if b >= TOTAL - 1e-3: fl.append(f"[{last}]fade=t=out:st={TOTAL - 1 - t0s:.3f}:d=1[vf]"); last = "vf"
        fl.append(f"[{last}]trim=start={a - t0s:.3f}:end={b - t0s:.3f},setpts=PTS-STARTPTS,"
                  f"drawtext=fontfile=mg/fonts/BebasNeue-Regular.ttf:text='%{{pts\\:hms\\:{a:.3f}}}':x=16:y=12:fontsize={Hd // 18}:"
                  f"fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8[v]")
        seg = f"{B}/trecho_{j}.mp4"
        sh("ffmpeg", "-y", "-v", "error", *ins, "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", MIX, "-filter_complex", ";".join(fl),
           "-map", "[v]", "-map", f"{len(ovs) + 1}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2", "-t", f"{b - a:.3f}", seg); segs.append(seg)
        print(f"trecho {j}: {a:.2f}-{b:.2f}", flush=True)
    open(f"{B}/trechos.txt", "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in segs))
    sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{B}/trechos.txt", "-c", "copy", "-movflags", "+faststart", OUT)
    print("OUT", OUT); sys.exit(0)

with ThreadPoolExecutor(3) as ex:
    for s in ex.map(render, shots): print(f"{s['i']:03d} {s['t']:7.2f} {s['dur']:5.2f} {s['k']:4s} {label(s)}", flush=True)

with open(f"{B}/list.txt", "w") as fl:
    for s in shots: fl.write(f"file 'shots/{s['i']:03d}.mp4'\n")
base = f"{B}/base.mp4"
sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", base)

# ---------- cor por trecho: P&B (piada dos nomes) e cor fria (cenas sensíveis), antes dos cards ----------
GRADE = getattr(edl, "GRADE", [])
if GRADE:
    fx = []
    for t0, t1, kind in GRADE:
        en = f"enable='between(t\\,{fr(t0) / FPS:.4f}\\,{fr(t1) / FPS - 0.001:.4f})'"
        if kind == "bw": fx.append(f"hue=s=0:{en}")
        elif kind == "cold": fx += [f"eq=saturation=0.5:brightness=-0.03:{en}", f"colorbalance=rs=-0.07:gs=-0.01:bs=0.09:rm=-0.05:bm=0.06:{en}"]
        else: raise SystemExit(f"GRADE desconhecido: {kind}")
    graded = f"{B}/base_grade.mp4"
    sh("ffmpeg", "-y", "-v", "error", "-i", base, "-vf", ",".join(fx), *ENC, graded); base = graded

# ---------- overlays, in batches (one ffmpeg pass per batch keeps memory low) ----------
cur = base
ovs = sorted(edl.OVER, key=lambda o: o["t0"])
for b in range(0, len(ovs), 10):
    ins, fl, last = ["-i", cur], [], "0:v"
    for k, o in enumerate(ovs[b:b + 10]):
        t0 = fr(o["t0"]) / FPS
        ins += ["-itsoffset", f"{t0:.4f}", "-i", card_file(o["params"], True)]
        fl.append(f"[{k + 1}:v]format=rgba[o{k}];[{last}][o{k}]overlay=eof_action=pass:format=auto[v{k}]"); last = f"v{k}"
    if b + 10 >= len(ovs):  # fim do vídeo: a imagem some num fade-out de 1 s (o áudio já termina com 1 s de silêncio)
        fl.append(f"[{last}]fade=t=out:st={TOTAL - 1:.3f}:d=1[vend]"); last = "vend"
    nxt = f"{B}/ov_{b // 10}.mp4"
    sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", f"[{last}]", *ENC, nxt); cur = nxt
video = cur

# ---------- audio ----------
nar = f"{B}/voz.wav"
# voz gerada por IA: passa-alta, EQ (tira embolado, presença e ar), de-esser, compressão e limitador. SEM redução de ruído.
VOICE = "anull" if getattr(edl, "VOZ_TRATADA", False) else (  # VOZ_TRATADA: narração já masterizada (scripts/masterizar_narracao.py)
        "highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=2,equalizer=f=9500:t=q:w=0.8:g=1.2,"
        "deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,alimiter=limit=0.93:level=false")
sh("ffmpeg", "-y", "-v", "error", "-i", edl.AUDIO, "-af", VOICE, "-ar", str(SR), "-ac", "2", nar)
# batida grave nas pausas longas (sub sintetizado, decaimento de 1,2 s)
n = int(TOTAL * SR); hits = np.zeros(n, np.float32)
tt = np.arange(int(1.4 * SR)) / SR
boom = (np.sin(2 * np.pi * (52 * tt - 18 * tt ** 2)) * np.exp(-tt * 3.2) * np.minimum(1, tt / 0.004)).astype(np.float32) * 0.5
for p in edl.PAUSES:
    i0 = int((p + 0.08) * SR); seg = boom[: max(0, min(len(boom), n - i0))]; hits[i0:i0 + len(seg)] += seg
hw = f"{B}/batidas.wav"
sh("ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", hw) if False else None
import wave
with wave.open(hw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(hits, -1, 1) * 32767).astype(np.int16).tobytes())
ins = ["-i", video, "-i", nar, "-i", hw]
fl = "[2:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=0.8[hit];"
if MUSIC:
    ins += ["-stream_loop", "-1", "-i", MUSIC]
    fl += (f"[3:a]aresample={SR},atrim=0:{TOTAL:.3f},afade=t=in:d=1,afade=t=out:st={TOTAL - 4:.3f}:d=4,volume=0.22[mus];"
           f"[1:a]asplit[n1][n2];[mus][n1]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400[duck];"
           f"[n2][duck][hit]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9[a]")
else:
    fl += f"[1:a][hit]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9[a]"
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fl, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
   "-ar", str(SR), "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", OUT)

# ---------- contact sheet (from the finished video, overlays included) ----------
from PIL import Image, ImageDraw, ImageFont
fnt = ImageFont.truetype("mg/fonts/BebasNeue-Regular.ttf", 24)
os.makedirs(f"{B}/sheet", exist_ok=True)
rows = []
for s in shots:
    ims = []
    for k, rel in enumerate((0.04, 0.5, 0.96)):
        o = f"{B}/sheet/{s['i']:03d}_{k}.jpg"; tt = s["t"] + rel * s["dur"]
        sh("ffmpeg", "-y", "-v", "error", "-ss", f"{tt:.3f}", "-i", OUT, "-frames:v", "1", "-vf", "scale=320:180", o); ims.append(o)
    rows.append((s, ims))
per = 24; base_out = os.path.splitext(OUT)[0]
for b in range(0, len(rows), per):
    ch = rows[b:b + per]; R = (len(ch) + 1) // 2
    Sh = Image.new("RGB", (2 * 1240, R * 214), (22, 22, 22)); d = ImageDraw.Draw(Sh)
    for j, (s, ims) in enumerate(ch):
        x0 = (j % 2) * 1240; y0 = (j // 2) * 214
        for k, o in enumerate(ims): Sh.paste(Image.open(o), (x0 + 230 + k * 330, y0 + 26))
        d.text((x0 + 6, y0 + 4), f"{s['i']:03d}  {int(s['t'] // 60)}:{s['t'] % 60:05.2f}  {s['dur']:.1f}s", font=fnt, fill=(255, 210, 0))
        d.text((x0 + 6, y0 + 40), s["k"], font=fnt, fill=(255, 255, 255))
        d.text((x0 + 6, y0 + 70), label(s)[:20], font=fnt, fill=(210, 210, 210))
    Sh.save(f"{base_out}_folha_{b // per + 1}.jpg", quality=80)
rep, seq = checks()
with open(f"{base_out}_relatorio.md", "w") as f:
    f.write("# Relatório da montagem\n\n" + "\n".join(f"- {x}" for x in summary) + "\n\n## Avisos\n" + ("\n".join(f"- {x}" for x in rep + warn) or "- nenhum") + "\n\n## Cenas\n")
    for s in shots: f.write(f"- {int(s['t'] // 60)}:{s['t'] % 60:05.2f} ({s['dur']:.1f}s) {s['k']} {label(s)}" + (f" @ {s['ss0']}s x{s['slow']}" if s["k"] == "clip" else "") + "\n")
print("OUT", OUT); print("\n".join(rep + warn) or "regras: ok")
