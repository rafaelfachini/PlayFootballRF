"""Folhas de contato dos cortes baixados, para a conferência do passo 4 do MODELO_EDICAO.md.
    python3 scripts/folha_cortes.py footage/raphinha build/folhas_raphinha [NN_k ...] [--step 2] [--zoom]
Para cada corte grava <saida>/<corte>.jpg: até 48 quadros (8 por linha) com a minutagem no arquivo, um a cada `step` segundos
(padrão: duração/48, no mínimo 1,5 s). Com --zoom, grava também <corte>_cantos.jpg: os 4 cantos ampliados de 6 quadros
(marcas d'água pequenas só aparecem assim). Os cortes de cena (ffmpeg scene > 0,2) vão para <saida>/cenas.json."""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
a = [x for x in sys.argv[1:] if not x.startswith("--")]
src, out, only = a[0], a[1], set(a[2:])
step0 = float(sys.argv[sys.argv.index("--step") + 1]) if "--step" in sys.argv else None
if step0: only -= {str(step0), sys.argv[sys.argv.index("--step") + 1]}
ZOOM = "--zoom" in sys.argv
os.makedirs(out, exist_ok=True); tmp = os.path.join(out, "tmp"); os.makedirs(tmp, exist_ok=True)
font = ImageFont.truetype("mg/fonts/BebasNeue-Regular.ttf", 26)
files = sorted(f[:-4] for f in os.listdir(src) if f.endswith(".mp4") and (not only or f[:-4] in only))


def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)


def frame(f, t, w):
    o = os.path.join(tmp, f"{os.path.basename(f)}_{t:.2f}_{w}.jpg")
    if not os.path.exists(o):
        subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", f"scale={w}:-2", "-q:v", "3", o])
    return o


def sheet(c):
    f = f"{src}/{c}.mp4"; D = dur(f); step = step0 or max(1.5, D / 48); ts = []; t = .3
    while t < D - .2 and len(ts) < 48: ts.append(t); t += step
    tw, th = 240, 135; cols = 8; rows = (len(ts) + cols - 1) // cols
    im = Image.new("RGB", (cols * tw, rows * (th + 24) + 30), (20, 18, 16)); d = ImageDraw.Draw(im)
    d.text((6, 2), f"{c}  •  {D:.1f}s  •  um quadro a cada {step:.1f}s", font=font, fill=(255, 220, 120))
    for i, t in enumerate(ts):
        fr = frame(f, t, 480)
        if not os.path.exists(fr): continue
        x, y = (i % cols) * tw, 30 + (i // cols) * (th + 24)
        im.paste(Image.open(fr).resize((tw, th)), (x, y)); d.text((x + 4, y + th), f"{t:.1f}", font=font, fill=(240, 240, 240))
    im.save(f"{out}/{c}.jpg", quality=80)
    if ZOOM:  # 4 cantos (20% x 20% do quadro) de 6 quadros, ampliados
        zs = [ts[int(k * (len(ts) - 1) / 5)] for k in range(6)] if len(ts) >= 6 else ts
        cw, ch = 300, 170; z = Image.new("RGB", (4 * cw, len(zs) * (ch + 22)), (20, 18, 16)); dz = ImageDraw.Draw(z)
        for j, t in enumerate(zs):
            fr = Image.open(frame(f, t, 1920)); W, H = fr.size; bw, bh = int(W * .22), int(H * .22)
            for k, (x0, y0) in enumerate([(0, 0), (W - bw, 0), (0, H - bh), (W - bw, H - bh)]):
                z.paste(fr.crop((x0, y0, x0 + bw, y0 + bh)).resize((cw, ch)), (k * cw, j * (ch + 22) + 22))
            dz.text((4, j * (ch + 22)), f"{t:.1f}s   (sup. esq. | sup. dir. | inf. esq. | inf. dir.)", font=font, fill=(255, 220, 120))
        z.save(f"{out}/{c}_cantos.jpg", quality=80)
    return c


def scenes(c):
    r = subprocess.run(["ffmpeg", "-i", f"{src}/{c}.mp4", "-vf", "scale=480:-2,select='gt(scene,0.2)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return c, [round(float(l.split("pts_time:")[1].split()[0]), 2) for l in r.stderr.splitlines() if "pts_time:" in l]


with ThreadPoolExecutor(4) as ex: list(ex.map(sheet, files))
print("folhas:", len(files))
if "--scenes" in sys.argv:
    p = f"{out}/cenas.json"; S = json.load(open(p)) if os.path.exists(p) else {}
    with ThreadPoolExecutor(4) as ex:
        for c, sc in ex.map(scenes, [c for c in files if c not in S]): S[c] = sc; json.dump(S, open(p, "w"))
    print("cenas:", len(S))
