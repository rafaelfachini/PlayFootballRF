"""Assemble the full video from audio parts + EDL + cards + photos + clips.
usage: python3 scripts/assemble.py [--preview] [--sheet]
  --preview  960x540 fast encode
  --sheet    only build the review contact sheet (first/middle/last frame of every shot) and the shot report
Channel rules enforced here (see CLAUDE.md): continuous clips (never cut back to the same clip, windows without
internal scene cuts), minimum shot length 2 s, watermark crops, black-border removal, cards synced to narration."""
import json, os, subprocess, sys, importlib.util, glob, hashlib, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from card_hash import card_src
import numpy as np
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
spec = importlib.util.spec_from_file_location("edl", "scripts/edl.py"); edl = importlib.util.module_from_spec(spec); spec.loader.exec_module(edl)
PREVIEW = "--preview" in sys.argv
SHEET = "--sheet" in sys.argv
Wd, Hd = (960, 540) if PREVIEW else (1920, 1080)
FPS = 30
SR = 48000
FONT = "mg/fonts/BebasNeue-Regular.ttf"
PARTS = "ABCDEFG"
MIN_SHOT = 2.0
B = "build/asm"; os.makedirs(f"{B}/shots", exist_ok=True)
def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: raise SystemExit(" ".join(a)[:400] + "\n" + r.stderr[-1500:])
    return r.stdout
def dur_of(f): return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f))
def load_audio(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2)

# ---------- 1. narration: trim edges, shrink pauses, add requested pauses ----------
KEEP_PAUSE = 0.28
pieces, off, acc = {}, {}, 0.0
for p in PARTS:
    words = [w for s in json.load(open(f"transcripts/parte_{p}.json")) for w in s["words"]]
    a = max(0.0, words[0]["s"] - 0.20); e = min(dur_of(f"audio/parte_{p}.wav"), words[-1]["e"] + 0.40)
    r = subprocess.run(["ffmpeg", "-i", f"audio/parte_{p}.wav", "-af", "silencedetect=noise=-38dB:d=0.40", "-f", "null", "-"], capture_output=True, text=True)
    st = [float(l.split("silence_start:")[1]) for l in r.stderr.splitlines() if "silence_start:" in l]
    en = [float(l.split("silence_end:")[1].split("|")[0]) for l in r.stderr.splitlines() if "silence_end:" in l]
    cuts = []
    for s0, s1 in zip(st, en):
        s0, s1 = max(s0, a), min(s1, e)
        if s1 - s0 > KEEP_PAUSE + 0.05: cuts.append((s0 + KEEP_PAUSE / 2, s1 - KEEP_PAUSE / 2))
    segs, cur = [], a
    for c0, c1 in cuts:
        if c0 > cur: segs.append(["a", cur, c0])
        cur = max(cur, c1)
    if e > cur: segs.append(["a", cur, e])
    for (pp, at, extra) in edl.EXTRA_PAUSES:            # requested dramatic pauses (silence inserted at local time `at`)
        if pp != p: continue
        for i, sg in enumerate(segs):
            if sg[0] == "a" and sg[1] <= at <= sg[2]:          # inside kept audio: split there
                segs[i:i + 1] = [["a", sg[1], at], ["s", at, extra], ["a", at, sg[2]]]; break
            if sg[0] == "a" and sg[1] > at:                     # inside a removed pause: insert at the cut
                segs.insert(i, ["s", sg[1] - 1e-4, extra]); break
    if p == PARTS[-1]: segs.append(["s", e, edl.END_SILENCE])
    pieces[p] = segs; off[p] = acc
    acc += sum((sg[2] - sg[1]) if sg[0] == "a" else sg[2] for sg in segs)
TOTAL = acc
def G(p, t):
    g = off[p]
    for sg in pieces[p]:
        if sg[0] == "a":
            if t <= sg[1]: break
            g += min(t, sg[2]) - sg[1]
        elif t > sg[1]: g += sg[2]
    return g
nar_raw = f"{B}/narration_raw.wav"; nar = f"{B}/narration.wav"
chunks = []
for p in PARTS:
    au = load_audio(f"audio/parte_{p}.wav")
    for sg in pieces[p]:
        if sg[0] == "a":
            x = au[int(sg[1] * SR):int(sg[2] * SR)].astype(np.float32)
            f = min(len(x), int(0.008 * SR))                 # 8 ms fades at every cut: no clicks
            if f > 1: x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
            chunks.append(x)
        else: chunks.append(np.zeros((int(sg[2] * SR), 2), np.float32))
with wave.open(nar_raw, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(chunks).astype(np.int16).tobytes())
# voice treatment: rumble cut, light denoise, mud cut, presence/air lift, de-esser, compression, limiter
VOICE = ("highpass=f=80,afftdn=nr=8:nf=-48,equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=2.5,"
         "equalizer=f=9500:t=q:w=0.8:g=1.5,deesser=i=0.4:m=0.5:f=0.5,"
         "acompressor=threshold=-21dB:ratio=3:attack=6:release=90:makeup=3,alimiter=limit=0.93:level=false")
sh("ffmpeg", "-y", "-v", "error", "-i", nar_raw, "-af", VOICE, "-ar", str(SR), nar)
TOTAL = dur_of(nar)
print(f"narration {TOTAL:.2f}s", {p: round(off[p], 2) for p in PARTS})

# ---------- 2. cards: timing from narration, render when changed ----------
cards = {c["id"]: c for c in json.load(open("mg/cards_list.json"))}
os.makedirs("build/cards", exist_ok=True)
def card_job(c):
    t0, t1 = G(c["part"], c["start"]), G(c.get("end_part", c["part"]), c["end"])
    p = json.loads(json.dumps(c["p"])); p["dur"] = round(t1 - t0, 3)
    for k, lt in c.get("cue", {}).items():
        v = round(G(c["part"], lt) - t0, 3)
        if "." in k: key, idx = k.split("."); p[key][int(idx)] = v
        else: p[k] = v
    c["g0"], c["g1"], c["params"] = t0, t1, p
    ext = "mov" if c.get("alpha") else "mp4"; out = f"build/cards/{c['id']}.{ext}"
    h = hashlib.md5((json.dumps(p, sort_keys=True) + card_src(p["type"])).encode()).hexdigest()  # ver scripts/card_hash.py
    hf = out + ".hash"
    if os.path.exists(out) and os.path.exists(hf) and open(hf).read() == h: return c["id"], "cached"
    args = ["node", "scripts/render_mg.js", "mg/cards.html", out, "30", "--hash", json.dumps(p, ensure_ascii=False)]
    if c.get("alpha"): args.append("--alpha")
    sh(*args); open(hf, "w").write(h); return c["id"], "rendered"
with ThreadPoolExecutor(3) as ex:
    for cid, st in ex.map(card_job, cards.values()): print("card", cid, st, flush=True)

# ---------- 3. shot list ----------
shots = []
for p in PARTS:
    for (t, kind, ref, src, desc, opt) in edl.S[p]:
        if kind == "mg": t = cards[ref]["start"]
        shots.append(dict(part=p, t=G(p, t), kind=kind, ref=ref, desc=desc, opt=dict(opt)))
shots.sort(key=lambda s: s["t"]); shots[0]["t"] = 0.0
for i, s in enumerate(shots): s["end"] = shots[i + 1]["t"] if i + 1 < len(shots) else TOTAL
# rule: consecutive shots of the same clip become one continuous shot
merged = []
for s in shots:
    if merged and s["kind"] == "yt" and merged[-1]["kind"] == "yt" and merged[-1]["ref"].split("@")[0] == s["ref"].split("@")[0]:
        merged[-1]["end"] = s["end"]; continue
    merged.append(s)
shots = merged
# rule: minimum shot length
changed = True
while changed:
    changed = False
    for i, s in enumerate(shots):
        if s["end"] - s["t"] >= MIN_SHOT - 1e-6: continue
        if i > 0 and shots[i - 1]["kind"] != "mg":   # give the time to the previous shot
            shots[i - 1]["end"] = s["end"]
        elif i + 1 < len(shots):                     # or to the next one
            shots[i + 1]["t"] = s["t"]
        else:
            shots[i - 1]["end"] = s["end"]
        del shots[i]; changed = True; break
for s in shots: s["dur"] = round(s["end"] - s["t"], 3)

# ---------- 4. clip windows: no internal cuts, no black borders, no watermark ----------
_scenes, _dur = {}, {}
def scenes(clip):
    if clip not in _scenes:
        r = subprocess.run(["ffmpeg", "-i", clip, "-vf", "select='gt(scene,0.18)',showinfo", "-f", "null", "-"], capture_output=True, text=True)
        sc = [float(l.split("pts_time:")[1].split()[0]) for l in r.stderr.splitlines() if "pts_time:" in l]
        _scenes[clip] = [x for x in sc if x > 0.05]
        _dur[clip] = dur_of(clip)
    return _scenes[clip]
_used = {}
def pick_window(clip, ss, need, rng=None, cut=None):
    sc = scenes(clip); D = _dur[clip] - 0.15
    lo, hi = (rng or (0.1, D)); hi = min(hi, D); lo = max(lo, 0.1)
    bad = edl.EXCLUDE.get(cut, [])
    def clean(x): return x >= lo and x + need <= hi and not any(x - 0.05 < c < x + need + 0.05 for c in sc) \
                         and not any(x < b1 and b0 < x + need for b0, b1 in bad)
    def fresh(x): return not any(x < u1 + 0.5 and u0 - 0.5 < x + need for u0, u1 in _used.get(clip, []))
    for want_fresh in (True, False):
        for delta in np.arange(0, 30, 0.25):
            for x in (ss + delta, ss - delta):
                if clean(x) and (fresh(x) or not want_fresh):
                    _used.setdefault(clip, []).append((x, x + need)); return x, True
    # no clean window long enough: take the longest clean stretch
    bounds = [0.0] + sc + [D]
    a, b = max(zip(bounds, bounds[1:]), key=lambda ab: ab[1] - ab[0])
    _used.setdefault(clip, []).append((a, b)); return a + 0.05, False
def cropdet(clip, ss, d):
    r = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{ss:.2f}", "-i", clip, "-t", f"{min(d, 6):.2f}", "-vf", "cropdetect=limit=28:round=2:reset=0", "-f", "null", "-"], capture_output=True, text=True)
    c = [l.split("crop=")[-1].strip() for l in r.stderr.splitlines() if "crop=" in l]
    if not c: return None
    w, h, x, y = map(int, c[-1].split(":"))
    W0, H0 = probe_wh(clip)
    return (w, h, x, y) if w > 0 and h > 0 and (w < W0 - 12 or h < H0 - 12) else None
_wh = {}
def probe_wh(clip):
    if clip not in _wh:
        w, h = sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", clip).strip().split(",")[:2]
        _wh[clip] = (int(w), int(h))
    return _wh[clip]
warnings = []
for s in shots:
    if s["kind"] != "yt": continue
    cut, _, ss = s["ref"].partition("@"); clip = f"footage/cuts/{cut}.mp4"
    if not os.path.exists(clip):
        warnings.append(f"FALTA {clip}" + (" (usando provisório " + s["opt"]["fallback"] + ")" if s["opt"].get("fallback") else ""))
        if not s["opt"].get("fallback"): continue
        s["ref"] = s["opt"]["fallback"]; cut, _, ss = s["ref"].partition("@"); clip = f"footage/cuts/{cut}.mp4"
    s["clip"] = clip
    need = s["dur"] * s["opt"].get("slow", 1.0)
    x, clean = pick_window(clip, float(ss or 0), need, edl.CLIP_RANGE.get(cut), cut)
    if not clean: warnings.append(f"{cut}: sem janela limpa de {need:.1f}s (usando trecho mais longo)")
    s["ss"] = round(x, 2)
# rule: the same stretch of a clip must not come back within 60 s
for i, s in enumerate(shots):
    for o in shots[:i]:
        if s["kind"] == "yt" and o["kind"] == "yt" and s.get("clip") == o.get("clip") and s["t"] - o["end"] < 60 \
           and "ss" in s and "ss" in o and s["ss"] < o["ss"] + o["dur"] * o["opt"].get("slow", 1) and o["ss"] < s["ss"] + s["dur"] * s["opt"].get("slow", 1):
            warnings.append(f"REPETIÇÃO {s['ref']} em {s['t']:.1f}s (já usado em {o['t']:.1f}s)")

# ---------- review sheet ----------
def frame_at(s, rel):
    """(file, time) of the source frame shown at a relative position of the shot"""
    if s["kind"] == "yt": return s["clip"], s["ss"] + rel * s["dur"] * s["opt"].get("slow", 1.0)
    if s["kind"] == "mg": return f"build/cards/{s['ref']}.mp4", min(rel * s["dur"], dur_of(f"build/cards/{s['ref']}.mp4") - 0.1)
    return f"images/{s['ref']}", 0
if SHEET:
    from PIL import Image, ImageDraw, ImageFont
    import shutil
    shutil.rmtree(f"{B}/sheet", ignore_errors=True); os.makedirs(f"{B}/sheet", exist_ok=True)
    fnt = ImageFont.truetype(FONT, 22)
    rows = []
    for i, s in enumerate(shots):
        ims = []
        for k, rel in enumerate((0.03, 0.27, 0.5, 0.73, 0.97)):
            f, t = frame_at(s, rel); o = f"{B}/sheet/{i:03d}_{k}.jpg"
            if s["kind"] == "img":
                im = Image.open(f).convert("RGB"); im.thumbnail((192, 108)); im.save(o); ims.append(o); continue
            vf = "scale=192:108:force_original_aspect_ratio=decrease,pad=192:108:-1:-1"
            if s["kind"] == "yt":
                cut = s["ref"].split("@")[0]; wm = edl.WATERMARK_CROP.get(cut)
                if wm: vf = f"crop=iw*{wm[2]-wm[0]}:ih*{wm[3]-wm[1]}:iw*{wm[0]}:ih*{wm[1]}," + vf
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.2f}", "-i", f, "-frames:v", "1", "-vf", vf, o])
            ims.append(o)
        rows.append((i, s, ims))
    per = 30
    for b in range(0, len(rows), per):
        ch = rows[b:b + per]; cols = 2; R = (len(ch) + 1) // 2
        S = Image.new("RGB", (cols * 1200, R * 140), (25, 25, 25)); d = ImageDraw.Draw(S)
        for j, (i, s, ims) in enumerate(ch):
            x0 = (j % cols) * 1200; y0 = (j // cols) * 140
            for k, o in enumerate(ims):
                if os.path.exists(o): S.paste(Image.open(o), (x0 + 236 + k * 192, y0 + 16))
            d.text((x0 + 4, y0 + 2), f"{i:03d} {int(s['t']//60)}:{s['t']%60:04.1f} {s['dur']:.1f}s", font=fnt, fill=(255, 220, 0))
            d.text((x0 + 4, y0 + 30), f"{s['kind']} {s['ref'][:22]}", font=fnt, fill=(255, 255, 255))
            d.text((x0 + 4, y0 + 58), s["desc"][:24], font=fnt, fill=(200, 200, 200))
        S.save(f"{B}/sheet/sheet_{b // per}.jpg", quality=82)
    print("\n".join(warnings) or "sem avisos")
    json.dump(shots, open(f"{B}/shots.json", "w"), ensure_ascii=False, indent=1)
    sys.exit(0)

# ---------- 5. render shots ----------
scale = f"scale={Wd}:{Hd}:force_original_aspect_ratio=increase,crop={Wd}:{Hd},setsar=1,fps={FPS}"
enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "medium", "-crf", "28" if PREVIEW else "18", "-pix_fmt", "yuv420p", "-an"]
def esc(s): return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")
fs = Hd / 1080
def add_label(path, text):
    tmp = path.replace(".mp4", "_l.mp4")
    sh("ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
       f"drawbox=x=iw*0.62:y=ih*0.08:w=iw*0.32:h=ih*0.13:color=0xf6f2ea@0.95:t=fill,"
       f"drawtext=fontfile={FONT}:text='{esc(text)}':x=w*0.78-tw/2:y=h*0.145-th/2:fontsize={int(90*fs)}:fontcolor=0x0a0908", *enc, tmp)
    os.replace(tmp, path)
stats = {"yt": 0.0, "img": 0.0, "mg": 0.0}
def render(i_s):
    i, s = i_s; out = f"{B}/shots/{i:03d}.mp4"; d = s["dur"]
    if s["kind"] == "mg":
        sh("ffmpeg", "-y", "-v", "error", "-i", f"build/cards/{s['ref']}.mp4", "-vf", f"{scale},tpad=stop_mode=clone:stop_duration=5", "-t", f"{d:.3f}", *enc, out)
    elif s["kind"] == "img":
        n = int(round(d * FPS)) + 1
        z = f"'1+0.10*on/{n}'" if i % 2 == 0 else f"'1.10-0.10*on/{n}'"
        sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", f"images/{s['ref']}",
           "-vf", f"scale={Wd*2}:{Hd*2}:force_original_aspect_ratio=increase,crop={Wd*2}:{Hd*2},zoompan=z={z}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={Wd}x{Hd}:fps={FPS},setsar=1",
           "-frames:v", str(int(round(d * FPS))), *enc, out)
        if s["opt"].get("label"): add_label(out, s["opt"]["label"])
        if s["opt"].get("fifa"):
            tmp = out.replace(".mp4", "_f.mp4")
            sh("ffmpeg", "-y", "-v", "error", "-i", out, "-vf",
               f"drawbox=x=0:y=ih-{int(70*fs)}:w=iw:h={int(70*fs)}:color=0x0a0908@0.75:t=fill,"
               f"drawtext=fontfile={FONT}:text='IMAGEM\\: FIFA':x={int(40*fs)}:y=h-{int(54*fs)}:fontsize={int(40*fs)}:fontcolor=0xf6f2ea", *enc, tmp)
            os.replace(tmp, out)
    else:
        o, clip, ss = s["opt"], s["clip"], s["ss"]
        cut = s["ref"].split("@")[0]
        vf = []
        if o.get("slow"): vf.append(f"setpts=PTS/{o['slow']}")
        cd = cropdet(clip, ss, d * o.get("slow", 1.0))
        W0, H0 = probe_wh(clip); w, h = W0, H0
        if cd: vf.append("crop=%d:%d:%d:%d" % cd); w, h = cd[0], cd[1]
        wm = edl.WATERMARK_CROP.get(cut)
        if wm:
            vf.append(f"crop=iw*{wm[2]-wm[0]:.3f}:ih*{wm[3]-wm[1]:.3f}:iw*{wm[0]:.3f}:ih*{wm[1]:.3f}")
            w, h = w * (wm[2] - wm[0]), h * (wm[3] - wm[1])
        if w / h < 1.6:   # vertical / square source: blurred fill behind the fitted picture
            vf.append(f"split[a][b];[a]scale={Wd}:{Hd}:force_original_aspect_ratio=increase,crop={Wd}:{Hd},boxblur=30:3,eq=brightness=-0.12[bg];"
                      f"[b]scale=-2:{Hd}[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1,fps={FPS}")
        else:
            vf.append(scale)
        if o.get("fifa"):
            vf.append(f"drawbox=x=0:y=ih-{int(70*fs)}:w=iw:h={int(70*fs)}:color=0x0a0908@0.75:t=fill,"
                      f"drawtext=fontfile={FONT}:text='IMAGENS\\: FIFA':x={int(40*fs)}:y=h-{int(54*fs)}:fontsize={int(40*fs)}:fontcolor=0xf6f2ea")
        if o.get("label"):
            vf.append(f"drawbox=x=iw*0.62:y=ih*0.08:w=iw*0.32:h=ih*0.13:color=0xf6f2ea@0.95:t=fill,"
                      f"drawtext=fontfile={FONT}:text='{esc(o['label'])}':x=w*0.78-tw/2:y=h*0.145-th/2:fontsize={int(90*fs)}:fontcolor=0x0a0908")
        sh("ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.2f}", "-i", clip, "-filter_complex", ",".join(vf), "-t", f"{d:.3f}", *enc, out)
    return i, s
with ThreadPoolExecutor(2) as ex:
    for i, s in ex.map(render, enumerate(shots)):
        stats[s["kind"]] += s["dur"]
        print(f"{i:03d} {s['part']} {s['t']:7.2f} {s['dur']:5.2f} {s['kind']:3s} {s['ref']}", flush=True)

# ---------- 6. concat + overlays + audio ----------
with open(f"{B}/list.txt", "w") as f:
    for i in range(len(shots)): f.write(f"file 'shots/{i:03d}.mp4'\n")
sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/video_base.mp4")
ov = [c for c in cards.values() if c.get("alpha")]
ins, fl, last = ["-i", f"{B}/video_base.mp4"], [], "0:v"
for k, c in enumerate(ov):
    ins += ["-itsoffset", f"{c['g0']:.3f}", "-i", f"build/cards/{c['id']}.mov"]
    fl.append(f"[{k+1}:v]scale={Wd}:{Hd}[o{k}];[{last}][o{k}]overlay=eof_action=pass:enable='between(t,{c['g0']:.3f},{c['g1']:.3f})'[v{k}]"); last = f"v{k}"
na = len(ov) + 1
ins += ["-i", nar]
music = [m for m in edl.MUSIC_ORDER if os.path.exists(m)]
if music:
    seq, tot = [], 0.0
    while tot < TOTAL + 5:
        for m in music:
            seq.append(m); tot += dur_of(m) - 3
            if tot >= TOTAL + 5: break
    bed = f"{B}/music_bed.wav"
    chain, prev = [], "0:a"
    for j in range(1, len(seq)):
        chain.append(f"[{prev}][{j}:a]acrossfade=d=3:c1=tri:c2=tri[x{j}]"); prev = f"x{j}"
    chain.append(f"[{prev}]atrim=0:{TOTAL:.3f},afade=t=in:d=0.5,afade=t=out:st={TOTAL-4:.2f}:d=4,aresample={SR}[bed]")
    sh("ffmpeg", "-y", "-v", "error", *sum([["-i", m] for m in seq], []), "-filter_complex", ";".join(chain), "-map", "[bed]", bed)
    ins += ["-i", bed]
    fl.append(f"[{na+1}:a]volume=0.26,equalizer=f=2800:t=q:w=1.2:g=-3[mus];[{na}:a]asplit[n1][n2];"
              f"[mus][n1]sidechaincompress=threshold=0.02:ratio=7:attack=12:release=380:makeup=1[duck];"
              f"[n2][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9[aout]")
else:
    fl.append(f"[{na}:a]loudnorm=I=-14:TP=-1.0:LRA=9[aout]")
out = "deliverables/estadios_copa2022_preview.mp4" if PREVIEW else "deliverables/estadios_copa2022.mp4"
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", f"[{last}]", "-map", "[aout]",
   "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "26" if PREVIEW else "20", "-pix_fmt", "yuv420p",
   "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out)
tot = sum(stats.values())
print("OUT", out, f"{TOTAL:.1f}s")
print({k: f"{v:.1f}s ({100*v/tot:.0f}%)" for k, v in stats.items()})
print("\n".join(warnings) or "sem avisos")
json.dump(shots, open(f"{B}/shots.json", "w"), ensure_ascii=False, indent=1)
