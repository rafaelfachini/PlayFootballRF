# Animação da disputa de pênaltis (final imaginária) vista de cima, com gramado.
#   python3 anim_gramado.py saida.mp4 [quadros.png t1,t2,...]
import sys, math, subprocess
import numpy as np
import os
# motor de desenho (canvas.py + cards.py, a cópia em Python do mg/cards.html): pasta indicada em MOTOR_CARDS ou ./motor
sys.path.insert(0, os.environ.get('MOTOR_CARDS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'motor')))
import canvas
from canvas import Image
import cards
from cards import C, E, prog, clamp, lerp, jround, txtMid, fit, measure, _ink, asc, odo, _dots

W, H, FPS = 1920, 1080, 30
S = canvas.S
# ---------- geometria (px por metro na área: 18,9) ----------
PM = 18.9
CX = 1090; GL = 150                      # meio do gol e linha de fundo
SPOT = (CX, GL + 11 * PM)
BOX_W, BOX_D = 40.32 * PM, 16.5 * PM
SIX_W, SIX_D = 18.32 * PM, 5.5 * PM
GOAL_W, NET_D = 7.32 * PM, 2.0 * PM
TOUCH_L, TOUCH_R = CX - 34 * PM, CX + 34 * PM
CC = (CX, 1005); CR = 9.15 * PM         # círculo central (distância encurtada, como num desenho tático)
ROW_Y = {'boca': 562, 'seu': 590}
ROW_X0, ROW_DX = CX - 100, 25
# câmera fechada na área (bem perto); fundo desenhado em 2x para não borrar
SS = 3; CAM = (CX - 88, 268); Z0 = 2.5
def to_screen(x, y, z): return (960 + (x - CAM[0]) * z, 540 + (y - CAM[1]) * z)

def put_np(img, rgb, a=None):
    h, w = rgb.shape[:2]; arr = img.array()
    al = np.full((h, w), 255, np.float32) if a is None else a.astype(np.float32)
    pm = rgb.astype(np.float32) * al[..., None] / 255
    arr[..., 0] = pm[..., 2]; arr[..., 1] = pm[..., 1]; arr[..., 2] = pm[..., 0]; arr[..., 3] = al
    S['surface_mark_dirty'](img.surf)

def hexrgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

def build_background(seed):
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32) / SS
    # arquibancadas: madeira escura do canal, fileiras e torcida em marrom, preto e branco
    rgb = np.zeros((H * SS, W * SS, 3), np.float32) + hexrgb(C["brownDeep"])
    row = ((yy // 9) % 2 == 0) | ((xx // 9) % 2 == 0)
    rgb[row] = rgb[row] * .82 + hexrgb(C['brown']) * .18
    gx0, gx1, gy0 = TOUCH_L - 46, TOUCH_R + 46, GL - 62
    grass = (xx >= gx0) & (xx < gx1) & (yy >= gy0)
    board = (((xx >= gx0 - 12) & (xx < gx1 + 12) & (yy >= gy0 - 12)) & ~grass)
    aisle = ((xx // 11) % 14 == 0) | ((yy // 11) % 9 == 0)
    rgb[aisle & ~grass & ~board] = hexrgb(C['black'])
    # gramado com faixas de corte (5 m) e textura
    g1, g2 = np.array([46, 92, 44], np.float32), np.array([54, 104, 50], np.float32)
    band = (((yy - gy0) // (5 * PM)) % 2).astype(np.float32)[..., None]
    gcol = g1 * (1 - band) + g2 * band
    noise = r.normal(0, 1, (H * SS, W * SS)).astype(np.float32)
    noise = canvas.gauss_blur(noise, 1.2 * SS) * 6 + canvas.gauss_blur(r.normal(0, 2.2, (H * SS, W * SS)).astype(np.float32), .6 * SS) * 1.6
    gcol = gcol + noise[..., None] * np.array([.5, 1, .45])
    light = np.exp(-(((xx - CX) / 900) ** 2 + ((yy - 520) / 700) ** 2))[..., None]
    gcol = gcol * (.78 + .3 * light)
    rgb = np.where(grass[..., None], gcol, rgb)
    rgb[board] = hexrgb(C['black'])
    edge = board & (((np.abs(yy - (gy0 - 12)) < 2)) | (np.abs(xx - (gx0 - 12)) < 2) | (np.abs(xx - (gx1 + 11)) < 2))
    rgb[edge] = hexrgb(C['brownLight'])
    # sombra da arquibancada sobre o gramado e vinheta
    vig = np.clip(1 - .55 * (((xx - CX) / 1250) ** 2 + ((yy - 560) / 900) ** 2), .35, 1)[..., None]
    rgb = rgb * vig
    img = Image(W * SS, H * SS); put_np(img, np.clip(rgb, 0, 255)); g = img.ctx; g.scale(SS, SS)
    heads(g, seed, gx0, gx1, gy0)
    # linhas do campo
    g.strokeStyle = 'rgba(246,242,234,.92)'; g.lineWidth = 3
    g.beginPath(); g.moveTo(TOUCH_L, GL); g.lineTo(TOUCH_R, GL); g.stroke()
    g.beginPath(); g.moveTo(TOUCH_L, GL); g.lineTo(TOUCH_L, H + 10); g.stroke()
    g.beginPath(); g.moveTo(TOUCH_R, GL); g.lineTo(TOUCH_R, H + 10); g.stroke()
    g.strokeRect(CX - BOX_W / 2, GL, BOX_W, BOX_D); g.strokeRect(CX - SIX_W / 2, GL, SIX_W, SIX_D)
    a = math.acos((GL + BOX_D - SPOT[1]) / (9.15 * PM))
    g.beginPath(); g.arc(SPOT[0], SPOT[1], 9.15 * PM, math.pi / 2 - a, math.pi / 2 + a); g.stroke()
    g.beginPath(); g.moveTo(TOUCH_L, CC[1]); g.lineTo(TOUCH_R, CC[1]); g.stroke()
    g.beginPath(); g.arc(CC[0], CC[1], CR, 0, 2 * math.pi); g.stroke()
    g.fillStyle = 'rgba(246,242,234,.95)'
    for (x, y, rr) in ((SPOT[0], SPOT[1], 4), (CC[0], CC[1], 4)): g.beginPath(); g.arc(x, y, rr, 0, 2 * math.pi); g.fill()
    for sx in (TOUCH_L, TOUCH_R):   # arcos de escanteio
        g.beginPath(); g.arc(sx, GL, 1 * PM, 0 if sx == TOUCH_L else math.pi / 2, math.pi / 2 if sx == TOUCH_L else math.pi); g.stroke()
    return img

HEAD_COLS = [C['brownLight'], C['brownMid'], C['offwhite'], C['white'], C['black'], C['brownLight'], C['brownMid'], C['brownLight'], C['brown'], C['black']]
def heads(g, seed, gx0, gx1, gy0, alpha=1):
    r = np.random.default_rng(seed)
    g.save(); g.globalAlpha = alpha
    for y in range(5, H, 11):
        for x in range(5, W, 11):
            if gx0 - 24 <= x < gx1 + 24 and y >= gy0 - 24: continue
            if (x // 11) % 14 == 0 or (y // 11) % 9 == 0: continue
            if r.random() < .3: continue
            g.fillStyle = HEAD_COLS[int(r.integers(0, len(HEAD_COLS)))]
            g.beginPath(); g.arc(x + r.uniform(-1.2, 1.2), y + r.uniform(-1.2, 1.2), r.uniform(3, 4.2), 0, 2 * math.pi); g.fill()
    g.restore()

def crowd_layer(seed):
    img = Image(W * SS, H * SS); img.ctx.scale(SS, SS); heads(img.ctx, seed, TOUCH_L - 46, TOUCH_R + 46, GL - 62); return img

# ---------- roteiro da prévia (16 a 16) ----------
# cada cobrança: time que bate, índice do batedor, início da caminhada, lado do chute (-1/1), lado do mergulho
KICKS = [('boca', 4, .6, -1, 1), ('seu', 4, 4.6, 1, -1)]
WALK, SETUP, RUN, FLY, BACK = 1.6, .55, .28, .32, 1.5
SCORE0 = {'seu': 15, 'boca': 15}
DUR = 10.2

def row_pos(team, i): return (ROW_X0 + i * ROW_DX, ROW_Y[team])

def kick_times(k):
    t0 = k[2]; ta = t0 + WALK; tk = ta + SETUP + RUN; tg = tk + FLY
    return t0, ta, tk, tg

def state(t):
    score = dict(SCORE0); change = {'seu': -9, 'boca': -9}; kicked = {'boca': set(range(4)), 'seu': set(range(4))}
    for k in KICKS:
        team = k[0]; t0, ta, tk, tg = kick_times(k)
        if t >= tg: score[team] += 1; change[team] = tg
        if t >= tg + .3: kicked[team].add(k[1])
    return score, change, kicked

def ease_path(p0, p1, k): k = E.inOut(clamp(k)); return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k))

BOCA = '#5b2d8c'   # Boca de roxo
def dot(g, x, y, r, team, alpha=1, keeper=False):
    g.save(); g.globalAlpha = alpha
    g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.arc(x + 4, y + 5, r + 1, 0, 2 * math.pi); g.fill()
    g.fillStyle = C['white'] if team == 'seu' else BOCA; g.beginPath(); g.arc(x, y, r, 0, 2 * math.pi); g.fill()
    g.strokeStyle = C['brownLight'] if keeper else (C['black'] if team == 'seu' else C['white'])
    g.lineWidth = 4 if keeper else 2.5; g.stroke(); g.restore()

def draw_keeper(g, x, y, team, dive, side):
    # dive 0..1: corpo se estica e gira para o lado do mergulho
    g.save(); g.translate(x + side * 70 * E.out(dive), y - 4 * dive)
    g.rotate(side * (math.pi / 2) * E.out(dive) * .9)
    stretch = 1 + .9 * E.out(dive)
    g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.ellipse(4, 5, 12, 12 * stretch, 0, 0, 2 * math.pi); g.fill()
    g.fillStyle = C['white'] if team == 'seu' else BOCA; g.beginPath(); g.ellipse(0, 0, 11, 11 * stretch, 0, 0, 2 * math.pi); g.fill()
    g.strokeStyle = C['brownLight']; g.lineWidth = 4; g.stroke()
    g.strokeStyle = C['white'] if team == 'seu' else BOCA; g.lineWidth = 5; g.lineCap = 'round'
    for s in (-1, 1):   # braços e luvas
        ax, ay = s * 15 * (1 - .75 * dive), -(10 + 16 * dive) * stretch * (dive > 0) + (0 if dive else 0)
        g.beginPath(); g.moveTo(s * 7 * (1 - dive), -4 * dive); g.lineTo(ax, ay); g.stroke()
        g.fillStyle = C['brownLight']; g.beginPath(); g.arc(ax, ay, 5, 0, 2 * math.pi); g.fill()
    g.restore()

def draw_net(g, bulge):
    bx, by, k = bulge if bulge else (0, 0, 0)
    x0, x1, y0, y1 = CX - GOAL_W / 2, CX + GOAL_W / 2, GL - NET_D, GL
    def P(x, y):
        if not k: return x, y
        d = math.exp(-(((x - bx) / 26) ** 2 + ((y - by) / 22) ** 2)) * k
        return x + (x - bx) * .15 * d, y - 12 * d
    g.save(); g.fillStyle = 'rgba(10,9,8,.35)'; g.fillRect(x0, y0, x1 - x0, y1 - y0)
    g.strokeStyle = 'rgba(246,242,234,.55)'; g.lineWidth = 1.2
    xs = np.linspace(x0, x1, 18); ys = np.linspace(y0, y1, 6)
    for x in xs:
        g.beginPath(); px, py = P(x, ys[0]); g.moveTo(px, py)
        for y in np.linspace(y0, y1, 12)[1:]: px, py = P(x, y); g.lineTo(px, py)
        g.stroke()
    for y in ys:
        g.beginPath(); px, py = P(xs[0], y); g.moveTo(px, py)
        for x in np.linspace(x0, x1, 30)[1:]: px, py = P(x, y); g.lineTo(px, py)
        g.stroke()
    g.strokeStyle = C['white']; g.lineWidth = 6; g.lineCap = 'round'
    g.beginPath(); g.moveTo(x0, y1); g.lineTo(x0, y0); g.lineTo(x1, y0); g.lineTo(x1, y1); g.stroke()
    g.fillStyle = C['white']
    for x in (x0, x1): g.beginPath(); g.arc(x, y1, 5, 0, 2 * math.pi); g.fill()
    g.restore()

def draw_ball(g, x, y, h=0, alpha=1):
    g.save(); g.globalAlpha = alpha
    g.fillStyle = 'rgba(0,0,0,.4)'; g.beginPath(); g.arc(x + 3 + h * 10, y + 4 + h * 12, 7, 0, 2 * math.pi); g.fill()
    r = 7 + 2.5 * h
    g.fillStyle = C['white']; g.beginPath(); g.arc(x, y, r, 0, 2 * math.pi); g.fill()
    g.strokeStyle = C['black']; g.lineWidth = 1.5; g.stroke()
    g.fillStyle = C['black']; g.beginPath(); g.arc(x, y, r * .35, 0, 2 * math.pi); g.fill()
    g.restore()

PANEL = {}
def score_panel(g, t, score, change):
    # placar compacto do canal (B.scores sobreposto), com o número que mudou rolando
    title = PANEL.get('title', 'FINAL DA LIBERTADORES • PÊNALTIS'); h, a = PANEL.get('h', 'SEU TIME'), PANEL.get('a', 'BOCA'); hs, as_ = score['seu'], score['boca']
    ph = 150; x = 90; y = H - 90 - ph
    on = min(fit(h, 285, {'size': 62})['size'], fit(a, 285, {'size': 62})['size']); oN = {'size': on}; ds = 96
    dw = measure('0', {'size': ds}) + 6
    def dig(v):
        s = str(v)
        if len(s) == 1: return _ink(s, {'size': ds})
        Wd = len(s) * dw - 6; return {'W': Wd, 'l': 0, 'r': Wd}
    nh = _ink(h, oN); na = _ink(a, oN); dh = dig(hs); da = dig(as_)
    PAD, G, D = 44, 56, 95
    cH = nh['r'] + G + dh['W'] / 2 - dh['l']; cX = cH + D; cA = cX + D
    xA = cA - da['W'] / 2 + da['r'] + G - na['l']; inner0 = nh['l']; inner1 = xA + na['r']
    oT0 = {'size': 46, 'font': 'Bebas Neue', 'ls': 8}; twNat = measure(title, oT0) + 60
    w = jround(max(inner1 - inner0 + 2 * PAD, min(twNat, 1000))); pad = (w - (inner1 - inner0)) / 2
    ox = x + pad - inner0
    oT = fit(title, w - 60, oT0); th = 70; tw = jround(min(w, measure(title, oT) + 60))
    g.save()
    g.fillStyle = g.createPattern(cards.woodB); g.fillRect(x - 14, y - th - 14, tw + 28, th + 14); g.fillRect(x - 14, y - 14, w + 28, ph + 28)
    g.fillStyle = C['white']; g.fillRect(x, y - th - 4, tw, th)
    txtMid(title, x + tw / 2, y - th - 4 + th / 2, {**oT, 'color': C['black']})
    g.fillStyle = C['black']; g.fillRect(x, y, w, ph)
    _dots(x, y, w, ph, 10)
    cy = y + ph / 2
    txtMid(h, jround(ox), cy, {**oN, 'align': 'left'}); txtMid(a, jround(ox + xA), cy, {**oN, 'align': 'left'})
    base = jround(cy + asc('0', {'size': ds}) / 2)
    roll(hs, jround(ox + cH) + 5, base, ds, prog(t, change['seu'], change['seu'] + .6))
    roll(as_, jround(ox + cA) + 5, base, ds, prog(t, change['boca'], change['boca'] + .6))
    txtMid('X', jround(ox + cX), cy, {'size': 54, 'font': 'Bebas Neue', 'color': C['offwhite']})
    g.restore()

def roll(n, x, y, size, k):
    # como o odo do canal, mas só o dígito que mudou rola, um número para cima
    from cards import txt
    g = cards.ctx; s = str(n); prev = str(n - 1).rjust(len(s)) if k < 1 else s
    dw = measure('0', {'size': size}) + 6; cx = x - len(s) * dw / 2
    for i, ch in enumerate(s):
        p = prev[i]; kk = E.out(k) if p != ch else 1
        g.save(); g.beginPath(); g.rect(cx - 4, y - size * 1.02, dw, size * 1.2); g.clip()
        g.fillStyle = 'rgba(0,0,0,.6)'; g.fillRect(cx - 4, y - size * 1.02, dw - 4, size * 1.2)
        if kk < 1 and p.strip():
            txt(p, cx + dw / 2 - 5, y - kk * size * 1.15, {'size': size, 'align': 'center'})
        txt(ch, cx + dw / 2 - 5, y + (1 - kk) * size * 1.15, {'size': size, 'align': 'center'})
        g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(cx - 4, y - size * .42, dw - 4, 3); g.restore(); cx += dw

def label(g):
    s = 'FINAL IMAGINÁRIA'; o = {'size': 34, 'font': 'Bebas Neue', 'ls': 4}
    w = jround(measure(s, o) + 44); x, y, h = 90, 70, 56
    g.save(); g.fillStyle = 'rgba(10,9,8,.72)'; g.fillRect(x, y, w, h)
    g.strokeStyle = C['white']; g.lineWidth = 2.5; g.strokeRect(x, y, w, h)
    txtMid(s, x + w / 2, y + h / 2, {**o, 'color': C['white']}); g.restore()

BG = CROWD = None; MAIN = None
def setup():
    global BG, CROWD, MAIN
    cards.setup({'type': 'B.scores', 'overlay': True})
    MAIN = cards.MAIN; BG = build_background(3); CROWD = crowd_layer(9)

def frame(t):
    g = cards.ctx; MAIN.clear(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1
    score, change, kicked = state(t)
    z = Z0 + .08 * (t / DUR)   # câmera fechada, aproximando devagar
    g.save(); g.translate(960, 540); g.scale(z, z); g.translate(-CAM[0], -CAM[1])
    g.save(); g.scale(1 / SS, 1 / SS); g.drawImage(BG, 0, 0); g.restore()
    last_goal = max(change.values())
    shimmer = .5 + .5 * math.sin(t * 1.9) * (1 - clamp(1 - (t - last_goal) / 1.4) * (last_goal > 0)) + .5 * clamp(1 - (t - last_goal) / 1.4) * (last_goal > 0) * math.sin((t - last_goal) * 6)
    g.save(); g.globalAlpha = clamp(shimmer); g.scale(1 / SS, 1 / SS); g.drawImage(CROWD, 0, 0); g.restore()
    # cobrança atual
    cur = None
    for k in KICKS:
        t0, ta, tk, tg = kick_times(k)
        if t >= t0 - .2: cur = k
    bulge = None; ball = (SPOT[0], SPOT[1], 0); kicker = None; dive = 0; dside = 1
    keeper_team = 'seu'
    if cur:
        team, i, _, side, dside = cur; t0, ta, tk, tg = kick_times(cur)
        keeper_team = 'seu' if team == 'boca' else 'boca'
        target = (CX + side * 48, GL - NET_D * .55)
        start = row_pos(team, i); stand = (SPOT[0] - side * 22 - 18, SPOT[1] + 58)
        if t < ta: kicker = ease_path(start, stand, prog(t, t0, ta))
        elif t < tk - RUN: kicker = stand
        elif t < tk: kicker = ease_path(stand, (SPOT[0] - side * 8, SPOT[1] + 14), prog(t, tk - RUN, tk))
        elif t < tg + .45: kicker = (SPOT[0] - side * 8, SPOT[1] + 14)
        else: kicker = ease_path((SPOT[0] - side * 8, SPOT[1] + 14), start, prog(t, tg + .45, tg + .45 + BACK))
        if t >= tk:
            kf = prog(t, tk, tg); bx, by = lerp(SPOT[0], target[0], E.out(kf)), lerp(SPOT[1], target[1], E.out(kf))
            ball = (bx, by, math.sin(math.pi * kf) * .6)
            if t > tg: ball = (target[0], target[1] - 6 * clamp((t - tg) / .2), 0)
            dive = prog(t, tk + .05, tk + .4)
        if t >= tg:
            amp = math.exp(-(t - tg) * 3.2) * abs(math.cos((t - tg) * 9)) * 1.0
            bulge = (target[0], target[1], amp)
        if t > tg + .45 + BACK - .2: ball = None if t < tg + .45 + BACK + 9 else ball
    draw_net(g, bulge)
    # goleiros: o do time que defende fica na linha; o outro espera na quina da área e eles trocam entre as cobranças
    goal_pos = (CX, GL + 6); corner = (CX - BOX_W / 2 - 26, GL + 18)
    ci = KICKS.index(cur) if cur else 0
    sw = 1 if ci == 0 else prog(t, cur[2] - .2, cur[2] + 1.1)
    bob = math.sin(t * 5.1) * 10 * (1 - dive) * E.inOut(sw)
    other = 'boca' if keeper_team == 'seu' else 'seu'
    kpos = ease_path(corner, goal_pos, sw); opos = ease_path(goal_pos, corner, sw)
    if sw < 1:   # goleiro que saiu ainda deitado no começo, depois vai para a quina
        dot(g, opos[0], opos[1], 11, other, keeper=True)
    else:
        dot(g, corner[0], corner[1], 11, other, keeper=True)
    draw_keeper(g, kpos[0] + bob, kpos[1], keeper_team, dive, dside)
    # bola da cobrança anterior sai da rede; a nova aparece na marca
    if ci > 0:
        pk = KICKS[ci - 1]; ptg = kick_times(pk)[3]; pa = 1 - prog(t, ptg + .9, ptg + 1.3)
        if pa > 0: draw_ball(g, CX + pk[3] * 48, GL - NET_D * .55 - 6, 0, pa)
    if ball:
        ba = 1 if ci == 0 or t >= kick_times(cur)[3] else prog(t, cur[2] + .3, cur[2] + .7)
        draw_ball(g, *ball, ba)
    # filas no círculo central
    for team in ('boca', 'seu'):
        for i in range(11):
            if kicker and cur and cur[0] == team and cur[1] == i: continue
            x, y = row_pos(team, i); dot(g, x, y, 10, team, alpha=.5 if i in kicked[team] else 1)
    if kicker: dot(g, kicker[0], kicker[1], 10.5, cur[0])
    g.restore()
    for team, lab in (('boca', 'BOCA'), ('seu', 'SEU TIME')):
        lx, ly = to_screen(ROW_X0 + 10 * ROW_DX + 22, ROW_Y[team], z)
        txtMid(lab, jround(lx), jround(ly), {'size': 34, 'font': 'Bebas Neue', 'ls': 6, 'align': 'left', 'color': C['white']})
    label(g); score_panel(g, t, score, change)
    out = MAIN.rgba()[..., :3]
    f = min(clamp(t / .4), clamp((DUR - t) / .5))
    if f < 1: out = (out.astype(np.float32) * f).astype(np.uint8)
    return out

def _work(t): return np.ascontiguousarray(frame(t)).tobytes()

if __name__ == '__main__':
    out = sys.argv[1]; setup()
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
