"""Imagens dos cards de um EDL para aprovação, antes de ter os vídeos.
    python3 scripts/stills_cards.py scripts/edl_raphinha_cards.py deliverables/raphinha_cards [fundo.jpg]
Lê FULL (tela cheia) e OVER (sobreposições) do EDL, renderiza cada card no momento em que todos os elementos já entraram
(mg/cards.html, 1920x1080), põe as sobreposições sobre um fundo provisório (o vídeo ainda não chegou) e grava
<pasta>/NN.jpg (1280x720, com a minutagem embaixo) e as folhas <pasta>/folha_K.jpg (6 cards por folha)."""
import sys, os, json, subprocess, importlib.util
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
edl_path, out = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("edl", edl_path); edl = importlib.util.module_from_spec(spec); spec.loader.exec_module(edl)
tmp = os.path.join("build", "stills_cards"); os.makedirs(tmp, exist_ok=True); os.makedirs(out, exist_ok=True)


def params(p, t0, t1):
    p = json.loads(json.dumps(p)); p["dur"] = round(t1 - t0, 3); last = 0.0
    for k, v in (p.pop("cue", None) or {}).items():
        rel = round(max(0.05, v - t0), 3); last = max(last, rel)
        if "." in k:
            key, idx = k.split("."); lst = p.setdefault(key, []); idx = int(idx)
            lst.extend([None] * (idx + 1 - len(lst))); lst[idx] = rel
        else: p[k] = rel
    for k in ("rowT", "lineT"):
        for v in p.get(k) or []: last = max(last, v or 0)
    return p, last


cards = [dict(c, full=True) for c in edl.FULL] + [dict(c, full=False) for c in edl.OVER]
cards.sort(key=lambda c: (c["t0"], not c["full"]))
for i, c in enumerate(cards, 1):
    c["i"] = i; c["params"], last = params(c["p"], c["t0"], c["t1"]); d = c["params"]["dur"]
    c["ts"] = round(min(d - .7, max(2.8, last + 1.3)) if c["full"] else min(d - .45, max(2.2, last + 1.1)), 2)


def render(c):
    base = os.path.join(tmp, f"{c['i']:02d}.png")
    a = ["node", "scripts/render_mg.js", "mg/cards.html", base, "30", "--stills", str(c["ts"]),
         "--hash", json.dumps(c["params"], ensure_ascii=False)]
    if not c["full"]: a.append("--alpha")
    r = subprocess.run(a, capture_output=True, text=True)
    c["png"] = base.replace(".png", f"_{c['ts']:.2f}.png")
    return c["i"], r.returncode, (r.stderr or "")[-300:]


with ThreadPoolExecutor(4) as ex:
    for i, rc, err in ex.map(render, cards):
        if rc: print("ERRO", i, err)

# fundo provisório para as sobreposições: imagem desfocada e escurecida (o vídeo do jogador entra no lugar)
if len(sys.argv) > 3: bg = Image.open(sys.argv[3]).convert("RGB").resize((1920, 1080))
else:
    bg = Image.new("RGB", (1920, 1080))
    px = bg.load()
    for y in range(1080):
        for x in range(0, 1920, 4):
            v = int(70 + 50 * (1 - abs(x - 960) / 960) - 30 * y / 1080)
            for dx in range(4): px[x + dx, y] = (v, int(v * .8), int(v * .62))
bg = bg.filter(ImageFilter.GaussianBlur(18))
font = ImageFont.truetype("mg/fonts/BebasNeue-Regular.ttf", 34)
font_s = ImageFont.truetype("mg/fonts/BebasNeue-Regular.ttf", 26)


def mmss(t): return f"{int(t // 60)}:{t % 60:04.1f}".replace(".", ",")


thumbs = []
for c in cards:
    im = Image.open(c["png"]).convert("RGBA")
    frame = bg.convert("RGBA") if not c["full"] else Image.new("RGBA", (1920, 1080), (0, 0, 0, 255))
    frame.alpha_composite(im)
    if not c["full"]:
        ImageDraw.Draw(frame).text((1900, 20), "FUNDO PROVISÓRIO (O VÍDEO ENTRA AQUI)", font=font_s, fill=(255, 255, 255, 150), anchor="ra")
    small = frame.convert("RGB").resize((1280, 720), Image.LANCZOS)
    canvas = Image.new("RGB", (1280, 770), (16, 14, 12)); canvas.paste(small, (0, 0))
    p = c["p"]; what = p.get("name") or p.get("head") or p.get("label") or p.get("title") or p.get("q1") or ""
    tag = f"{c['i']:02d}  •  {mmss(c['t0'])}–{mmss(c['t1'])}  •  {p['type']}  •  {'TELA CHEIA' if c['full'] else 'SOBRE O VÍDEO'}  •  {what}"
    ImageDraw.Draw(canvas).text((20, 745), tag, font=font, fill=(246, 242, 234), anchor="lm")
    f = os.path.join(out, f"{c['i']:02d}.jpg"); canvas.save(f, quality=86); thumbs.append(canvas)

# folhas: 2 colunas x 3 linhas
per = 6
for k in range(0, len(thumbs), per):
    sheet = Image.new("RGB", (2 * 1280 + 30, 3 * 770 + 40), (40, 30, 22))
    for j, t in enumerate(thumbs[k:k + per]):
        sheet.paste(t, (10 + (j % 2) * 1290, 10 + (j // 2) * 780))
    sheet.save(os.path.join(out, f"folha_{k // per + 1:02d}.jpg"), quality=82)
print(len(cards), "cards;", (len(thumbs) + per - 1) // per, "folhas em", out)
