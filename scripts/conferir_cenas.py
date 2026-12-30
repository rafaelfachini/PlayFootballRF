"""Confere as cenas já montadas (build/<nome>/shots/NNN.mp4) antes de mandar a prévia. Só aponta: o que ele acusa é para olhar quadro a quadro.

  python3 scripts/conferir_cenas.py <edl.py> build/<nome> cantos [início fim]   folha com os 4 cantos ampliados de cada clipe (build/<nome>_cantos.jpg)
  python3 scripts/conferir_cenas.py <edl.py> build/<nome> bordas [início fim]   fusão ou flash do vídeo original nos primeiros e nos últimos quadros
  python3 scripts/conferir_cenas.py <edl.py> build/<nome> cortes [início fim]   troca de plano, quadro preto ou imagem parada no meio da cena
[início fim] são números de cena (para dividir em partes e rodar ao mesmo tempo).
"""
import importlib.util, io, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) not in (4, 6): raise SystemExit(__doc__)
edl_, B, modo = sys.argv[1:4]
sp = importlib.util.spec_from_file_location("edl", edl_); edl = importlib.util.module_from_spec(sp); sp.loader.exec_module(edl)
CENAS = sorted(edl.S, key=lambda x: x[0]); a, b = map(int, sys.argv[4:6]) if len(sys.argv) == 6 else (0, len(CENAS))
CLIPES = [i for i, (t, x) in enumerate(CENAS) if a <= i < b and x.get("k") == "clip" and not str(x.get("cut")).startswith("sim_")]


def ff(*x): return subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", *x, "-"], capture_output=True).stdout
def cena(i): return f"{B}/shots/{i:03d}.mp4"


def cantos(i):
    p = ff("-ss", "1.0", "-i", cena(i), "-frames:v", "1", "-f", "image2pipe", "-c:v", "bmp"); o = Image.new("RGB", (240, 136), (255, 255, 0))
    if not p: return Image.new("RGB", (240, 136), (200, 0, 0))
    im = Image.open(io.BytesIO(p)).convert("RGB"); W, H = im.size; w, h = W // 5, H // 5
    for k, (x, y) in enumerate(((0, 0), (W - w, 0), (0, H - h), (W - w, H - h))): o.paste(im.crop((x, y, x + w, y + h)).resize((119, 67)), (k % 2 * 121, k // 2 * 69))
    ImageDraw.Draw(o).text((98, 56), str(i), font=F, fill=(255, 60, 255), stroke_width=2, stroke_fill=(0, 0, 0)); return o


def bordas(i):
    out = []
    for nome, corte in (("começo", ("-t", "1", "-i", cena(i))), ("fim", ("-sseof", "-1", "-i", cena(i)))):
        q = np.frombuffer(ff(*corte, "-vf", "scale=96:54", "-pix_fmt", "gray", "-f", "rawvideo"), np.uint8).reshape(-1, 54, 96).astype(float)
        if len(q) < 24: out.append(f"{nome}: cena curta"); continue
        d = np.abs(np.diff(q, axis=0)).mean((1, 2)); p, r = (d[:6].max(), np.median(d[8:])) if nome == "começo" else (d[-6:].max(), np.median(d[:-8]))
        if p > 2.2 * r + 2.5: out.append(f"{nome}: muda {p:.1f} (normal {r:.1f})")
    return i, out


def cortes(i):
    q = np.frombuffer(ff("-i", cena(i), "-vf", "scale=64:36:flags=fast_bilinear", "-pix_fmt", "rgb24", "-f", "rawvideo"), np.uint8).reshape(-1, 36, 64, 3).astype(np.int16)
    if len(q) < 55: return i, [f"curta: {len(q) / 30:.2f} s"]
    D = np.abs(np.diff(q, axis=0)).mean((1, 2, 3)); H = [np.histogramdd(x.reshape(-1, 3), bins=(6, 6, 6), range=((0, 256),) * 3)[0].ravel() / 2304 for x in q]
    HD = np.array([np.abs(H[k + 1] - H[k]).sum() / 2 for k in range(len(H) - 1)]); out = []; n = m = 0
    for k in range(len(D)):
        v = np.r_[D[max(0, k - 6):k], D[k + 1:k + 7]]; hv = np.r_[HD[max(0, k - 6):k], HD[k + 1:k + 7]]
        if D[k] > 12 and D[k] > 2.6 * np.median(v) + 3 and HD[k] > .2 and HD[k] > 2.2 * np.median(hv): out.append(f"corte em {(k + 1) / 30:.2f} s")
        n = n + 1 if D[k] < .05 else 0; m = max(m, n)
    lum = q.mean((1, 2, 3))
    if lum.min() < 6: out.append(f"escuro em {lum.argmin() / 30:.2f} s ({(lum < 6).sum()} quadros)")
    if m >= 20: out.append(f"parado por {m / 30:.1f} s")
    return i, out


with ThreadPoolExecutor(3) as ex:
    if modo == "cantos":
        F = ImageFont.truetype("mg/fonts/BebasNeue-Regular.ttf", 20); ims = list(ex.map(cantos, CLIPES)); n = 8
        sh = Image.new("RGB", (n * 243, -(-len(ims) // n) * 139))
        for k, im in enumerate(ims): sh.paste(im, (k % n * 243, k // n * 139))
        saida = f"{B.rstrip('/')}_cantos{'' if len(sys.argv) == 4 else f'_{a}'}.jpg"; sh.save(saida, quality=90); print(saida, sh.size)
    elif modo in ("bordas", "cortes"):
        t = 0
        for i, out in ex.map({"bordas": bordas, "cortes": cortes}[modo], CLIPES if modo == "bordas" else range(a, b)):
            if out: t += 1; print(f"cena {i} ({CENAS[i][0]:.1f} s, {CENAS[i][1].get('cut') or CENAS[i][1].get('k')}): " + "; ".join(out))
        print(f"{modo}: {t} cena(s) para olhar, de {b - a}")
    else: raise SystemExit(__doc__)
