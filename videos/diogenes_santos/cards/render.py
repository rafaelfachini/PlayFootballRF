"""Cards do vídeo do Diógenes (só neste branch). Lê cards_list.json desta pasta e usa mg/cards.html e scripts/render_mg.js.

    python3 videos/diogenes_santos/cards/render.py --folhas        quadro final de cada card + folhas de aprovação
    python3 videos/diogenes_santos/cards/render.py [ids...]        renderiza os vídeos em build/diogenes/cards/

As folhas mostram os cards sobrepostos por cima das miniaturas públicas dos cortes, só para dar ideia do resultado. Os tempos
(dur, rowT, ptT...) são estimativas: o ajuste final é feito com a transcrição da narração.
"""
import json, os, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{AQUI}/../../..")
os.chdir(ROOT)
OUT = os.environ.get("DIOGENES_OUT", "build/diogenes")
SHORTS = {"5XTYsloS_bg", "aGM-xFSsRmU", "DuEqGeK78vs", "Y2wVjYARfeo", "KcgBBkc8w-Y", "j2x--c0KGnY", "HDuiOAkr6_Q", "J8R4fgFiP08", "C2dX-aHs6a0"}
folhas = "--folhas" in sys.argv
ids = [a for a in sys.argv[1:] if not a.startswith("--")]
L = json.load(open(f"{AQUI}/cards_list.json", encoding="utf-8"))
for d in ("cards", "quadros", "fundos", "perfil"):
    os.makedirs(f"{OUT}/{d}", exist_ok=True)


def fundo(ref):
    """miniatura do corte em 1920x1080: zoom ancorado embaixo à direita (tira o logo da Santos TV); shorts com recorte central.
    "id/n@y" escolhe a altura do recorte de um short; "id/n@x,y,largura" escolhe o recorte de um vídeo deitado (tudo de 0 a 1)"""
    ref, _, rec = ref.partition("@")
    rec = [float(v) for v in rec.split(",")] if rec else []
    vid, n = ref.split("/")
    p = f"{OUT}/fundos/{vid}_{n}.jpg"
    if not os.path.exists(p):
        for nome in (f"maxres{n}.jpg", f"hq{n}.jpg", f"{n}.jpg"):
            try:
                urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{vid}/{nome}", p); break
            except Exception:
                continue
    im = Image.open(p).convert("RGB"); w, h = im.size
    if vid in SHORTS:
        cw = h * 9 / 16; ch = cw * 9 / 16; x = (w - cw) / 2; y = h * (rec[0] if rec else .16)
        im = im.crop((int(x), int(y), int(x + cw), int(y + ch)))
    else:
        x, y, z = rec if len(rec) == 3 else (.2, .2, .8)
        im = im.crop((int(w * x), int(h * y), int(w * (x + z)), int(h * (y + z))))
    return im.resize((1920, 1080), Image.LANCZOS)


def perfil():
    """quadro provisório do card de perfil (miniatura da entrevista no CT); na edição entram os quadros do vídeo"""
    fundo("_jj-rrp6ziM/1")
    im = Image.open(f"{OUT}/fundos/_jj-rrp6ziM_1.jpg").convert("RGB"); w, h = im.size
    lw = h * 660 / 800; cx = w * .53
    im.crop((int(cx - lw / 2), 0, int(cx + lw / 2), h)).resize((660, 800), Image.LANCZOS).save(f"{OUT}/perfil/0001.jpg", quality=95)
    return os.path.abspath(f"{OUT}/perfil")


def run(c):
    p = {**c["p"], "dur": c["dur"]}
    if p["type"] == "A.perfil":
        p["a"] = PERFIL
    if folhas:
        t = round(c["dur"] - .75, 2); out = f"{OUT}/quadros/{c['id']}.png"; extra = ["--stills", str(t)]
    else:
        out = f"{OUT}/cards/{c['id']}." + ("mov" if c["alpha"] else "mp4"); extra = ["30"]
    cmd = ["node", "scripts/render_mg.js", "mg/cards.html", out, *extra, "--hash", json.dumps(p, ensure_ascii=False)] + (["--alpha"] if c["alpha"] else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    erro = [l for l in (r.stdout + r.stderr).splitlines() if "rror" in l][:2]
    if folhas and not erro:
        q = Image.open(f"{OUT}/quadros/{c['id']}_{t:.2f}.png").convert("RGBA")
        base = fundo(c["fundo"]).convert("RGBA") if c["alpha"] else Image.new("RGBA", q.size)
        Image.alpha_composite(base, q).convert("RGB").save(f"{OUT}/quadros/{c['id']}.jpg", quality=92)
        os.remove(f"{OUT}/quadros/{c['id']}_{t:.2f}.png")
    return c["id"], erro


PERFIL = perfil()
sel = [c for c in L if not ids or c["id"] in ids or c["id"][:2] in ids]
with ThreadPoolExecutor(4) as ex:
    for i, e in ex.map(run, sel):
        if e or not folhas: print(i, e or "ok", flush=True)
if folhas and not ids:
    POR, COL, TW, TH, CAB = 12, 3, 960, 540, 64
    f1 = ImageFont.truetype("mg/fonts/BebasNeue-Regular.ttf", 44)
    paginas = [L[i:i + POR] for i in range(0, len(L), POR)]
    for k, pg in enumerate(paginas, 1):
        lin = -(-len(pg) // COL)
        S = Image.new("RGB", (COL * TW + (COL + 1) * 20, lin * (TH + CAB + 20) + 20), (24, 14, 8)); d = ImageDraw.Draw(S)
        for j, c in enumerate(pg):
            x, y = 20 + (j % COL) * (TW + 20), 20 + (j // COL) * (TH + CAB + 20)
            d.text((x + 4, y + 8), f"{c['id'][:2]}  •  BLOCO {c['bloco']}  •  " + ("SOBREPOSTO" if c["alpha"] else "TELA CHEIA"), font=f1, fill=(246, 242, 234))
            S.paste(Image.open(f"{OUT}/quadros/{c['id']}.jpg").resize((TW, TH), Image.LANCZOS), (x, y + CAB))
        out = f"{AQUI}/folha_{k}.jpg"; S.save(out, quality=88); print(os.path.relpath(out, ROOT), S.size, os.path.getsize(out) // 1024, "KB")
