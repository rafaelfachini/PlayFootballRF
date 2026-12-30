"""card sobre a cena em qualquer tempo: olha.py saida.jpg card:t,card:t,... (card = número da folha)"""
import sys
from folha_cards import *
def um_(q):
    i, t = q; c = C[i]; b = fundo(t).resize((1920, 1080)); k = Image.open('build/stills/' + os.path.basename(c['f']).split('.')[0] + '.png').convert('RGBA'); b.paste(k, (0, 0), k); return b.resize((800, 450), Image.LANCZOS)
Q = [(int(a.split(':')[0]) - 1, float(a.split(':')[1])) for a in sys.argv[2].split(',')]
with ThreadPoolExecutor(4) as ex: R = list(ex.map(um_, Q))
W = Image.new('RGB', (3 * 806, ((len(R) + 2) // 3) * 484), (20, 14, 10)); d = ImageDraw.Draw(W)
for j, im in enumerate(R): x, y = j % 3 * 806, j // 3 * 484; W.paste(im, (x, y + 32)); d.text((x + 6, y + 1), f'CARD {Q[j][0]+1} t={Q[j][1]}', font=F, fill=(255, 214, 60))
W.save(sys.argv[1], quality=85)
