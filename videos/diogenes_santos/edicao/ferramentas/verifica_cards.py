"""Card x rosto/bola: para cada card sobreposto, compara a máscara do quadro final com os rostos (YuNet, 4 fps) e a bola (YOLOv8m, 3 fps)
do vídeo por baixo. Uso: verifica_cards.py parte total [indices]. Saída: linhas com o que está coberto; grava build/verif_<parte>.json"""
import sys, json, os, subprocess
sys.path.insert(0, '../pip/lib'); import cv2, numpy as np
from PIL import Image
cv2.setNumThreads(1)
k, n = int(sys.argv[1]), int(sys.argv[2]); so = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
M = json.load(open('build/mapa.json')); C, S = M['cards'], M['shots']; W, H = 960, 540
yn = cv2.FaceDetectorYN.create('../mod/yunet.onnx', '', (W, H), .6, .3, 50); yo = cv2.dnn.readNetFromONNX('../mod/yolov8m.onnx')
def quadros(s, a, b, fps):
    c = s.get('crop') or (0, 0, 1, 1); sl = s['slow'] or 1; ss = s['ss'] + (a - s['t']) * sl; d = (b - a) * sl
    vf = f"fps={fps / sl:.4f},crop=iw*{c[2]-c[0]}:ih*{c[3]-c[1]}:iw*{c[0]}:ih*{c[1]},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    q = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', f"footage/cuts/{s['cut']}.mp4", '-t', f'{d:.3f}', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(q, np.uint8).reshape(-1, H, W, 3)
def bolas(f):
    q = np.zeros((640, 640, 3), np.uint8); q[:360] = cv2.resize(f, (640, 360)); yo.setInput(cv2.dnn.blobFromImage(q, 1 / 255., (640, 640), swapRB=True)); o = yo.forward()[0].T
    r = [(v[0], v[1], v[2], v[3], v[4 + 32]) for v in o if v[4 + 32] > .22]; r.sort(key=lambda v: -v[4]); out = []
    for v in r:
        if all(abs(v[0] - u[0]) + abs(v[1] - u[1]) > 12 for u in out): out.append(v)
    return [(v[0] * 1.5, v[1] * 1.5, v[2] * 1.5, v[3] * 1.5, v[4]) for v in out[:4]]
R = {}
I = [i for i, c in enumerate(C) if c['ov'] and (so is None or i in so)]
for i in I[k::n]:
    c = C[i]; al = np.array(Image.open('build/stills/' + os.path.basename(c['f']).split('.')[0] + '.png').convert('RGBA').resize((W, H)))[..., 3]
    m = al > (150 if c['type'] != 'A.frase' else 225); F, B = [], []
    for s in S:
        a, b = max(c['t0'], s['t']), min(c['t1'], s['end'])
        if s['k'] != 'clip' or b - a < .2: continue
        for j, f in enumerate(quadros(s, a, b, 4)):
            t = a + j / 4
            _, fs = yn.detect(f)
            for v in (fs if fs is not None else []):
                x, y, w, h = [int(z) for z in v[:4]]; y0 = int(y - .3 * h); box = m[max(0, y0):max(0, y + h), max(0, x):max(0, x + w)]
                if box.size and h > 38 and box.mean() > .02: F.append((round(t, 2), round(float(box.mean()), 2), h * 2))
            if j % 2 == 0:
                for x, y, w, h, p in bolas(f):
                    x0, y0, x1, y1 = [int(z) for z in (x - w / 2, y - h / 2, x + w / 2, y + h / 2)]; box = m[max(0, y0):y1 + 1, max(0, x0):x1 + 1]
                    if box.size and box.mean() > .15: B.append((round(t, 2), int(x * 2), int(y * 2), round(float(p), 2)))
    R[i] = dict(F=F, B=B)
    if F or B: print(f"CARD {i+1} {c['t0']:.1f}-{c['t1']:.1f} {c['type']} | ROSTO {len(F)}x máx {max([v[1] for v in F], default=0)} {F[:3]} | BOLA {len(B)}x {B[:5]}", flush=True)
json.dump(R, open(f'build/verif_{k}.json', 'w'))
