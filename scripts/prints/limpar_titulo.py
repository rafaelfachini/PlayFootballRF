"""Apaga um texto claro sobre fundo escuro com detalhes (inpaint), para escrever a tradução por cima.
uso: python3 scripts/prints/limpar_titulo.py entrada.png saida.png x0 y0 x1 y1 [limiar] [x0 y0 x1 y1 limiar2 ...]
(retângulos extras com limiar mais alto protegem detalhes cinza do fundo, como a marca d'água atrás do título)"""
import sys, cv2, numpy as np
src, out = sys.argv[1:3]; x0, y0, x1, y1 = map(int, sys.argv[3:7]); thr = int(sys.argv[7]) if len(sys.argv) > 7 else 150
extra = [list(map(int, sys.argv[i:i + 5])) for i in range(8, len(sys.argv), 5)]
im = cv2.imread(src); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
m = np.zeros_like(g); roi = g[y0:y1, x0:x1]
m[y0:y1, x0:x1] = (roi > thr).astype(np.uint8) * 255
for a0, b0, a1, b1, t2 in extra: m[b0:b1, a0:a1] = (g[b0:b1, a0:a1] > t2).astype(np.uint8) * 255
m = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=2)
cv2.imwrite(out, cv2.inpaint(im, m, 6, cv2.INPAINT_TELEA))
