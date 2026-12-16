# Teste da etapa 4 (expulsões até um contra um), com personagens.
#   python3 anim_etapa4.py saida.mp4 | python3 anim_etapa4.py q.png t1,t2
import sys, math, subprocess
import numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_gramado as ag
from anim_gramado import CX, GL, SPOT, NET_D, BOX_W, W, H, FPS, BOCA
import cards
from cards import C, E, prog, clamp, lerp, jround, txt, txtMid, txtArrow, fit, measure, asc, _dots

DUR = 20.15
import os; NOFADE = os.environ.get("NOFADE") == "1"
RED = '#c4262e'
SKIN = ['#c49a6c', '#8a5a3a', '#e0b892', '#6b4429', '#a87650', '#3d2618', '#d6a77a']
HAIR = ['#1a120c', '#2b1a10', '#120c08', '#4a2e1c', '#0a0908']

# ---------- câmeras ----------
CAM_GOAL = (CX - 88, 268, 2.5)
CAM_ROWS = (CX + 20, 621, 2.4)
CAM_END = (CX - 40, 300, 2.2)
def camera(t):
    if t < 5.9: k = t / 5.9; return (CAM_GOAL[0], CAM_GOAL[1], CAM_GOAL[2] + .05 * k)
    if t < 8.65:
        k = E.inOut(prog(t, 5.9, 7.2)); a = (CAM_GOAL[0], CAM_GOAL[1], CAM_GOAL[2] + .05)
        return (lerp(a[0], CAM_ROWS[0], k), lerp(a[1], CAM_ROWS[1], k), lerp(a[2], CAM_ROWS[2], k) + .03 * prog(t, 7.2, 8.65))
    if t < 17.7: k = prog(t, 8.65, 17.7); return (CAM_ROWS[0], CAM_ROWS[1], CAM_ROWS[2] + .05 * k)
    k = E.inOut(prog(t, 17.7, 19.0)); z0 = CAM_ROWS[2] + .05
    return (lerp(CAM_ROWS[0], CAM_END[0], k), lerp(CAM_ROWS[1], CAM_END[1], k), lerp(z0, CAM_END[2], k) + .04 * prog(t, 19.0, DUR))

# ---------- fileiras ----------
ROWC = CX + 20; SP = 40; ROWY = {'boca': 548, 'seu': 602}
def slot(team, i, n): return (ROWC + (i - (n - 1) / 2) * SP, ROWY[team])

# ---------- atores: lista de chaves (t, x, y) e de alfa ----------
class Actor:
    def __init__(s, team, num, kind='p', seed=0):
        r = np.random.default_rng(seed + num * 7 + (100 if team == 'boca' else 0))
        s.team, s.num, s.kind = team, num, kind; s.keys = []; s.akeys = [(0, 1)]; s.cards = []
        s.skin = SKIN[int(r.integers(0, len(SKIN)))]; s.hair = HAIR[int(r.integers(0, len(HAIR)))]; s.ph = r.uniform(0, 6)
    def at(s, t, x, y): s.keys.append((t, x, y)); return s
    def pos(s, t):
        ks = sorted(s.keys)
        if t <= ks[0][0]: return ks[0][1], ks[0][2], 0
        for (t0, x0, y0), (t1, x1, y1) in zip(ks, ks[1:]):
            if t0 <= t < t1:
                k = E.inOut(prog(t, t0, t1)); mv = math.hypot(x1 - x0, y1 - y0) > .5
                return lerp(x0, x1, k), lerp(y0, y1, k), (math.atan2(y1 - y0, x1 - x0) if mv else 0, mv)[0] if mv else 0
        return ks[-1][1], ks[-1][2], 0
    def moving(s, t):
        ks = sorted(s.keys)
        for (t0, x0, y0), (t1, x1, y1) in zip(ks, ks[1:]):
            if t0 <= t < t1 and math.hypot(x1 - x0, y1 - y0) > .5: return math.atan2(y1 - y0, x1 - x0), E.inOut(prog(t, t0, t1)) * math.hypot(x1 - x0, y1 - y0)
        return None, 0
    def alpha(s, t):
        ks = s.akeys
        for (t0, a0), (t1, a1) in zip(ks, ks[1:]):
            if t0 <= t < t1: return lerp(a0, a1, prog(t, t0, t1))
        return ks[-1][1] if t >= ks[-1][0] else ks[0][1]

def draw_char(g, x, y, a, t, ang=-math.pi / 2, sway=0, dive=0, dside=1, card=None):
    """personagem visto de cima: ombros com a camisa, cabeça, número nas costas; dive estica o goleiro para o lado"""
    if a is None: return
    team, kind = a.team, a.kind
    if kind == 'ref': shirt, numc = C['black'], C['white']
    elif kind == 'gk': shirt, numc = (C['brownLight'], C['black']) if team == 'seu' else (C['offwhite'], BOCA)
    else: shirt, numc = (C['white'], C['black']) if team == 'seu' else (BOCA, C['white'])
    al = a.alpha(t)
    if al <= 0: return
    g.save(); g.globalAlpha = al
    g.save(); g.translate(x, y); rot = ang + math.pi / 2 + sway
    if dive: rot = dside * (math.pi / 2) * E.out(dive) * .85
    g.translate(dside * 26 * E.out(dive), -3 * dive); g.rotate(rot)
    st = 1 + .5 * E.out(dive)
    g.fillStyle = 'rgba(0,0,0,.33)'; g.beginPath(); g.ellipse(3, 6, 16, 11 * st, 0, 0, 2 * math.pi); g.fill()
    # braços (com luva no goleiro); no mergulho eles vão para cima
    for sd in (-1, 1):
        ax, ay = sd * (15 - 9 * dive), 4 - 18 * dive
        g.fillStyle = shirt; g.beginPath(); g.arc(sd * 13, 3, 4.6, 0, 2 * math.pi); g.fill()
        g.strokeStyle = 'rgba(10,9,8,.35)' if shirt != C['black'] else 'rgba(246,242,234,.3)'; g.lineWidth = .8; g.stroke()
        g.fillStyle = (C['offwhite'] if team == 'seu' else C['brownDeep']) if kind == 'gk' else a.skin
        g.beginPath(); g.arc(ax, ay + 3, 3 if kind == 'gk' else 2.4, 0, 2 * math.pi); g.fill()
    g.fillStyle = shirt; g.beginPath(); g.ellipse(0, 3, 15, 9.5 * st, 0, 0, 2 * math.pi); g.fill()
    g.strokeStyle = 'rgba(10,9,8,.45)' if shirt != C['black'] else 'rgba(246,242,234,.35)'; g.lineWidth = 1; g.stroke()
    g.fillStyle = a.skin; g.beginPath(); g.arc(0, -3, 6.2, 0, 2 * math.pi); g.fill()
    g.fillStyle = a.hair; g.beginPath(); g.ellipse(0, -1.8, 5.6, 4.6, 0, 0, 2 * math.pi); g.fill()
    g.restore()
    if kind != 'ref' and not dive:   # número nas costas, sempre de pé para dar para ler
        ox, oy = math.cos(ang + math.pi / 2) * 0, 8
        txtMid(str(a.num), x, y + oy, {'size': 9, 'color': numc, 'align': 'center'})
    if card:   # cartão vermelho sobre a cabeça
        k = card; s = .4 + .6 * E.back(k) if hasattr(E, 'back') else k
        g.save(); g.translate(x + 6, y - 20 - 6 * k); g.rotate(.18); g.scale(s, s)
        g.fillStyle = RED; g.fillRect(-4.5, -6.5, 9, 13); g.strokeStyle = C['white']; g.lineWidth = 1.2; g.strokeRect(-4.5, -6.5, 9, 13)
        g.restore()
    g.restore()

# ---------- elenco ----------
BOCA_OUT = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]; SEU_OUT = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
A = {}
for n in BOCA_OUT: A[('boca', n)] = Actor('boca', n)
for n in SEU_OUT: A[('seu', n)] = Actor('seu', n)
A[('boca', 1)] = Actor('boca', 1, 'gk'); A[('seu', 1)] = Actor('seu', 1, 'gk'); REF = Actor('ref', 0, 'ref', seed=5)
CUT = 8.65

# parte 1: o 9 do Boca bate, provoca o goleiro e é expulso; o seu time tira o 6
KICK_STAND = (SPOT[0] + 22 - 18, SPOT[1] + 50); KICK_AT = (SPOT[0] + 8, SPOT[1] + 14)
TK, TG = 1.05, 1.40
GK_LINE = (CX, GL + 8)
nine = A[('boca', 9)]
nine.at(0, *KICK_STAND).at(.75, *KICK_STAND).at(TK, *KICK_AT).at(1.6, *KICK_AT).at(2.85, CX + 6, GL + 34).at(3.6, CX + 6, GL + 34) \
    .at(5.9, CX + 6, GL + 34).at(8.6, CX - 470, GL + 150)
nine.akeys = [(0, 1), (7.6, 1), (8.4, 0)]
gk = A[('seu', 1)]
gk.at(0, *GK_LINE).at(2.2, CX - 26, GL + 6).at(2.75, CX, GL + 12).at(CUT - .01, CX, GL + 12)
REF.at(0, CX + 150, 400).at(3.4, CX + 150, 400).at(4.5, CX + 40, GL + 44).at(6.4, CX + 40, GL + 44).at(CUT - .01, CX + 70, GL + 80)
bgk = A[('boca', 1)]; bgk.at(0, CX - BOX_W / 2 - 26, GL + 18)
boca_row1 = [n for n in BOCA_OUT if n != 9]; seu_row1 = SEU_OUT[:]
for i, n in enumerate(boca_row1): A[('boca', n)].at(0, *slot('boca', i, 9))
for i, n in enumerate(seu_row1): A[('seu', n)].at(0, *slot('seu', i, 10))
six = A[('seu', 6)]; p6 = slot('seu', 4, 10); six.at(7.15, *p6).at(7.6, p6[0], p6[1] + 36).at(8.6, ROWC + 600, p6[1] + 36); six.akeys = [(0, 1), (8.0, 1), (8.6, 0)]
for j, n in enumerate([m for m in seu_row1 if m != 6]):
    a = A[('seu', n)]; i0 = seu_row1.index(n); a.at(7.65, *slot('seu', i0, 10)).at(8.4, *slot('seu', j, 9))

# parte 2 (depois do corte): 10 contra 10 com os goleiros na fila, empurra-empurra e as expulsões em sequência
rows2 = {'boca': [n for n in BOCA_OUT if n != 9] + [1], 'seu': [n for n in SEU_OUT if n != 6] + [1]}
for team, lst in rows2.items():
    for i, n in enumerate(lst):
        a = A[(team, n)]; a.keys = [k for k in a.keys if k[0] < CUT]; hx, hy, _ = a.pos(CUT - .02); a.at(CUT - .01, hx, hy); a.at(CUT, *slot(team, i, 10))
        if a.akeys[-1][1] == 0: a.akeys = [(0, 1)]
for a in (nine, six): a.akeys = a.akeys + [(CUT, 0)]
REF.at(CUT, ROWC + 230, 575); REF.at(9.5, ROWC + 230, 575)
# empurra-empurra entre as duas fileiras
BRIGA = {('boca', 5): (-22, -6), ('boca', 7): (8, -10), ('boca', 11): (30, -4), ('seu', 3): (-30, 12), ('seu', 8): (-4, 14), ('seu', 10): (22, 10)}
BC = (ROWC - 10, 575)
for key, (dx, dy) in BRIGA.items():
    a = A[key]; team, n = key; base = slot(team, rows2[team].index(n), 10)
    a.at(10.3, *base).at(11.0, BC[0] + dx, BC[1] + dy)
    for q in range(8):   # empurrões
        tq = 11.0 + q * .26; r = np.random.default_rng(q + n * 3 + len(team)).uniform(-6, 6, 2)
        a.at(tq + .13, BC[0] + dx + r[0], BC[1] + dy + r[1] * .6)
    a.at(13.0, BC[0] + dx, BC[1] + dy).at(13.55, *base)
REF.at(10.6, ROWC + 230, 575).at(11.3, BC[0] + 4, BC[1] - 32).at(12.9, BC[0] + 4, BC[1] - 32).at(13.6, ROWC + 230, 575)
# expulsões: (instante, saem do Boca, saem do seu time)
OUTS = [(14.36, [2, 3], [2, 4]), (15.62, [4, 5, 6], [3, 5, 7]), (16.94, [7, 8, 11, 1], [8, 9, 10, 11])]
alive = {t: lst[:] for t, lst in rows2.items()}
for te, ob, os_ in OUTS:
    for team, gone in (('boca', ob), ('seu', os_)):
        n0 = len(alive[team])
        for n in gone:
            a = A[(team, n)]; p = slot(team, alive[team].index(n), n0)
            dy = -34 if team == 'boca' else 34
            a.at(te + .25, *p).at(te + .7, p[0], p[1] + dy).at(te + 1.9, ROWC + (-620 if team == 'boca' else 620), p[1] + dy)
            a.akeys = a.akeys + [(te + 1.4, 1), (te + 1.9, 0)]; a.cards.append(te - .05)
        rest = [n for n in alive[team] if n not in gone]
        for j, n in enumerate(rest):
            a = A[(team, n)]; a.at(te + .6, *slot(team, alive[team].index(n), n0)).at(te + 1.15, *slot(team, j, len(rest)))
        alive[team] = rest
# um contra um: o goleiro do seu time vai para o gol e o 10 do Boca para a marca
last_b = A[('boca', 10)]; last_s = A[('seu', 1)]
last_b.at(18.15, *slot('boca', 0, 1)).at(19.5, *KICK_STAND)
last_s.at(18.15, *slot('seu', 0, 1)).at(19.4, *GK_LINE)

# ---------- quadro de dado (B.mini quadrado) ----------
def mini(g, t):
    t0, t1 = 13.28, 19.45
    if t < t0 or t > t1 + .35: return
    a = min(clamp((t - t0) / .35), clamp((t1 + .35 - t) / .35)); tt = t - t0
    w = h = 440; x = W - 90 - w; y = H - 50 - h
    g.save(); g.globalAlpha = a
    k = E.out5(prog(tt, 0, .45))
    g.save(); g.beginPath(); g.rect(x - 22, y - 22, (w + 44) * k, h + 44); g.clip()
    g.fillStyle = g.createPattern(cards.woodB); g.fillRect(x - 22, y - 22, w + 44, h + 44)
    g.fillStyle = C['black']; g.fillRect(x, y, w, h); _dots(x, y, w, h, 12)
    steps = [(13.28, 10), (14.36, 8), (15.62, 5), (16.94, 1)]
    cur = max(i for i, (ts, _) in enumerate(steps) if t >= ts); n = steps[cur][1]
    lab = 'JOGADOR' if n == 1 else 'JOGADORES'
    oH = fit('CADA TIME COM', w - 60, {'size': 50, 'font': 'Bebas Neue', 'ls': 8}); ns = 190
    oL = fit('JOGADORES', w - 60, {'size': 96})
    hH = asc('A', oH); hN = asc('0', {'size': ns}); hL = asc('A', oL); gg = 34
    blk = hH + gg + hN + gg + hL; cy = jround(y + h / 2 - blk / 2)
    cy += hH; txtArrow('CADA TIME COM', x + w / 2, cy, {**oH, 'color': C['offwhite'], 'alpha': E.out(prog(tt, .2, .5)), 'shadow': 'rgba(255,240,220,.4)', 'blur': 12, 'sy': 0}); cy += gg
    cy += hN
    # número: o antigo sobe e sai, o novo entra por baixo (como o odômetro do canal)
    ob = {'size': ns, 'align': 'center', 'shadow': 'rgba(255,240,220,.55)', 'blur': 18, 'sy': 0}
    g.save(); g.beginPath(); g.rect(x, cy - hN - 26, w, hN + 52); g.clip()
    kk = E.out(prog(t, steps[cur][0], steps[cur][0] + .45)) if cur > 0 else 1
    if cur == 0: txt(str(n), x + w / 2, cy, {**ob, 'alpha': E.out(prog(tt, .3, .7))})
    else:
        txt(str(steps[cur - 1][1]), x + w / 2, cy - jround(kk * (hN + 60)), ob); txt(str(n), x + w / 2, cy + jround((1 - kk) * (hN + 60)), ob)
    g.restore()
    cy += gg + hL; txt(lab, x + w / 2, cy, {**oL, 'align': 'center', 'alpha': E.out(prog(tt, .9, 1.3)), 'shadow': 'rgba(255,240,220,.45)', 'blur': 14, 'sy': 0})
    g.restore(); g.restore()

def frame(t):
    g = cards.ctx; ag.MAIN.clear(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1
    cx, cy, z = camera(t)
    g.save(); g.translate(960, 540); g.scale(z, z); g.translate(-cx, -cy)
    g.save(); g.scale(1 / ag.SS, 1 / ag.SS); g.drawImage(ag.BG, 0, 0); g.restore()
    sh = .5 + .5 * math.sin(t * 1.9) + (.35 * math.exp(-(t - TG) * 1.5) * math.sin((t - TG) * 6) if t > TG else 0)
    g.save(); g.globalAlpha = clamp(sh); g.scale(1 / ag.SS, 1 / ag.SS); g.drawImage(ag.CROWD, 0, 0); g.restore()
    # gol, bola
    target = (CX - 48, GL - NET_D * .55)
    bulge = (target[0], target[1], math.exp(-(t - TG) * 3.2) * abs(math.cos((t - TG) * 9))) if TG <= t < CUT else None
    ag.draw_net(g, bulge)
    if t < CUT:
        if t < TK: ag.draw_ball(g, SPOT[0], SPOT[1])
        elif t < TG: kf = prog(t, TK, TG); ag.draw_ball(g, lerp(SPOT[0], target[0], E.out(kf)), lerp(SPOT[1], target[1], E.out(kf)), math.sin(math.pi * kf) * .6)
        else: ag.draw_ball(g, target[0], target[1] - 6 * clamp((t - TG) / .2))
    elif t > 18.4: ag.draw_ball(g, SPOT[0], SPOT[1], 0, prog(t, 18.4, 18.9))
    # atores (os de baixo por último)
    acts = list(A.values()) + [REF]
    items = []
    for a in acts:
        x, y, _ = a.pos(t); hd, dist = a.moving(t)
        if a.kind == 'gk' and a.team == 'seu' and t < CUT and t < 2.75: hd = None   # goleiro no gol olha para a marca
        ang = hd if hd is not None else (math.pi / 2 if (a.kind == 'gk' and y < GL + 40) else -math.pi / 2)
        sway = math.sin(dist / 6 + a.ph) * .14 if hd is not None else math.sin(t * 2.3 + a.ph) * .05
        items.append((y, a, x, ang, sway))
    for y, a, x, ang, sway in sorted(items, key=lambda q: q[0]):
        dive, dside, card = 0, 1, None
        if a is gk and t < CUT:
            dive = prog(t, TK + .05, TK + .4) * (1 - prog(t, 2.0, 2.4)); dside = 1
            if t < TK + .05: x += math.sin(t * 5.1) * 4
        if a is nine and t < CUT and 2.85 <= t < 3.6: x += math.sin(t * 22) * 2.2; y += math.sin(t * 17) * 1.2   # cara a cara com o goleiro
        if a is gk and t < CUT and 2.85 <= t < 3.6: y -= abs(math.sin(t * 17)) * 1.5
        for tc in a.cards:
            if t >= tc: card = clamp((t - tc) / .35)
        draw_char(g, x, y, a, t, ang, sway, dive, dside, card)
    # cartão do juiz: levanta junto com "expulso" e em cada leva de expulsões
    rc = [(4.85, 6.3)] + [(te - .1, te + .9) for te, _, _ in OUTS]
    for t0, t1 in rc:
        if t0 <= t < t1:
            rx, ry, _ = REF.pos(t); k = E.out(prog(t, t0, t0 + .25)) * (1 - prog(t, t1 - .25, t1))
            g.save(); g.translate(rx + 10, ry - 12 - 14 * k); g.rotate(-.2); g.globalAlpha = k
            g.fillStyle = RED; g.fillRect(-6, -9, 12, 18); g.strokeStyle = C['white']; g.lineWidth = 1.4; g.strokeRect(-6, -9, 12, 18); g.restore()
    g.restore()
    ag.label(g)
    score = {'seu': 16, 'boca': 17 if t >= TG else 16}; change = {'seu': -9, 'boca': TG if t >= TG else -9}
    ag.score_panel(g, t, score, change)
    mini(g, t)
    out = ag.MAIN.rgba()[..., :3]
    f = 1 if NOFADE else min(clamp(t / .4), clamp((DUR - t) / .5))
    if f < 1: out = (out.astype(np.float32) * f).astype(np.uint8)
    return out

def _work(t): return np.ascontiguousarray(frame(t)).tobytes()

if __name__ == '__main__':
    out = sys.argv[1]; ag.setup()
    if len(sys.argv) > 2:
        from PIL import Image as PImg
        for t in [float(x) for x in sys.argv[2].split(',')]: PImg.fromarray(frame(t)).save(out.replace('.png', '') + f'_{t:.2f}.png')
        sys.exit()
    n = jround(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'medium', out], stdin=subprocess.PIPE)
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as pool:
        for b in pool.imap(_work, [i / FPS for i in range(n)], chunksize=2): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print('done', out, n)
