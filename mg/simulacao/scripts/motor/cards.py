# ⚠️ AVISO: usar este motor em Python somente se o Rafa pedir.
#    O padrão do canal continua sendo o mg/cards.html renderizado pelo scripts/render_mg.js.
#
# Cópia em Python do mg/cards.html + mg/common.js do playfootballrf (Modelo A "Quadra" e Modelo B "Placar"),
# linha por linha, desenhada pelo canvas.py (cairo). Mesmos parâmetros JSON do cards.html.
#   python3 cards.py '<json>' saida.mov            (overlay:true -> .mov PNG com transparência, como o render_mg.js --alpha)
#   python3 cards.py '<json>' saida.mp4            (tela cheia -> H.264 crf 16)
#   python3 cards.py '<json>' quadro.png 0.5,3.0   (só quadros, PNG com transparência)
import json, math, os, subprocess, sys
import numpy as np
from canvas import Image, Ctx, FONT

W, H = 1920, 1080
C = dict(brown='#3a2215', brownDeep='#24140b', brownMid='#5a3622', brownLight='#8a5a3a', black='#0a0908', white='#f6f2ea', offwhite='#d9cfc2')
PI = math.pi

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
class E:
    out = staticmethod(lambda x: 1 - (1 - x) ** 3)
    out5 = staticmethod(lambda x: 1 - (1 - x) ** 5)
    inn = staticmethod(lambda x: x * x * x)
    inOut = staticmethod(lambda x: 4 * x * x * x if x < .5 else 1 - (-2 * x + 2) ** 3 / 2)
    back = staticmethod(lambda x: 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2)
def jround(x): return math.floor(x + .5)       # Math.round do JS
def nz(v, dflt): return dflt if v is None else v  # operador ?? do JS
def rng(seed):
    s = [seed % 2147483647]
    if s[0] <= 0: s[0] += 2147483646
    def r():
        s[0] = s[0] * 16807 % 2147483647; return (s[0] - 1) / 2147483646
    return r
def fmt(n):
    v = jround(n); s = f'{abs(v):,}'.replace(',', '.'); return ('-' if v < 0 else '') + s

ctx = None; P = {}; OV = False; woodA = woodB = None; GRAIN = []; dotC = None

# ---------- parquet marrom ----------
def makeWood(w=W + 200, h=H + 200, seed=7):
    img = Image(w, h); g = img.ctx; r = rng(seed); ph = 64
    tones = ['#3d2416', '#36200f', '#432817', '#2f1b0e', '#3a2314', '#46291a']
    y = 0
    while y < h:
        x = -r() * 600
        while x < w:
            ln = 380 + r() * 520
            g.fillStyle = tones[math.floor(r() * len(tones))]; g.fillRect(x, y, ln, ph)
            n = 14 + math.floor(r() * 10)
            for i in range(n):
                yy = y + r() * ph; amp = 1 + r() * 3; fr = .004 + r() * .01; ph0 = r() * 6
                g.strokeStyle = 'rgba(0,0,0,.18)' if r() < .5 else 'rgba(120,70,40,.14)'
                g.lineWidth = .6 + r() * 1.4
                g.beginPath(); xx = x
                while xx <= x + ln: g.lineTo(xx, yy + math.sin(xx * fr + ph0) * amp); xx += 12
                g.stroke()
            if r() < .12:
                kx = x + r() * ln; ky = y + ph / 2
                grd = g.createRadialGradient(kx, ky, 1, kx, ky, 14)
                grd.addColorStop(0, 'rgba(15,8,3,.55)'); grd.addColorStop(1, 'rgba(15,8,3,0)')
                g.fillStyle = grd; g.beginPath(); g.ellipse(kx, ky, 26, 9, 0, 0, 7); g.fill()
            g.fillStyle = 'rgba(0,0,0,.55)'; g.fillRect(x + ln - 1.5, y, 2, ph)
            x += ln
        g.fillStyle = 'rgba(0,0,0,.6)'; g.fillRect(0, y + ph - 1.5, w, 2)
        g.fillStyle = 'rgba(255,220,180,.05)'; g.fillRect(0, y, w, 1.5)
        y += ph
    sh = g.createLinearGradient(0, 0, w, h)
    sh.addColorStop(0, 'rgba(255,200,150,.05)'); sh.addColorStop(.5, 'rgba(255,200,150,0)'); sh.addColorStop(1, 'rgba(0,0,0,.15)')
    g.fillStyle = sh; g.fillRect(0, 0, w, h)
    return img

def makeGrain():
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grain_tiles.npy')
    if os.path.exists(cache): vals = np.load(cache)
    else:
        vals = np.zeros((6, 512 * 512), np.uint8)
        for k in range(6):
            r = rng(101 + k); v = vals[k]
            for i in range(512 * 512):
                x = r() * 255; f = math.floor(x); fr = x - f   # Uint8ClampedArray: arredonda, empate para o par
                v[i] = f + 1 if fr > .5 or (fr == .5 and f % 2 == 1) else f
        np.save(cache, vals)
    tiles = []
    for k in range(6):
        im = Image(512, 512); a = im.array()
        pv = np.round(vals[k].reshape(512, 512).astype(np.float32) * 20 / 255).astype(np.uint8)
        a[..., 0] = pv; a[..., 1] = pv; a[..., 2] = pv; a[..., 3] = 20
        from canvas import S; S['surface_mark_dirty'](im.surf); tiles.append(im)
    return tiles

def grain(t, a=1):
    tile = GRAIN[math.floor(t * 24) % len(GRAIN)]
    ctx.save(); ctx.globalAlpha = a; ctx.globalCompositeOperation = 'overlay'
    ctx.fillStyle = ctx.createPattern(tile); ctx.fillRect(0, 0, W, H); ctx.restore()
def vignette(a=.65):
    g = ctx.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * .95)
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, f'rgba(0,0,0,{a})')
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H)

# ---------- texto ----------
def _font(c, o): c.setFont(o.get('size') or 80, o.get('font') or 'Anton'); c.letterSpacing = o.get('ls') or 0
def txt(s, x, y, o={}):
    s = str(s); ctx.save(); _font(ctx, o)
    ctx.textAlign = o.get('align') or 'left'
    ctx.globalAlpha = nz(o.get('alpha'), 1)
    if o.get('shadow'):
        ctx.shadowColor = o['shadow']; ctx.shadowBlur = nz(o.get('blur'), 30); ctx.shadowOffsetY = nz(o.get('sy'), 8)
    if o.get('stroke'):
        ctx.lineWidth = o.get('lw') or 3; ctx.strokeStyle = o['stroke']; ctx.lineJoin = 'round'; ctx.strokeText(s, x, y)
    if not ('color' in o and o['color'] is None):
        ctx.fillStyle = o.get('color') or C['white']; ctx.fillText(s, x, y)
    ctx.restore()
def measure(s, o={}):
    ctx.save(); _font(ctx, o); w = ctx.measureText(str(s)); ctx.restore(); return w
def maskUp(s, x, y, k, o={}):
    sz = o.get('size') or 80
    ctx.save(); ctx.beginPath()
    w = measure(s, o) + 40
    left = x - w / 2 if o.get('align') == 'center' else x - w if o.get('align') == 'right' else x - 20
    ctx.rect(left, y - sz * 1.15, w, sz * 1.35); ctx.clip()
    txt(s, x, y + (1 - E.out5(k)) * sz * 1.3, o); ctx.restore()
def asc(s, o={}):
    ctx.save(); _font(ctx, o); a = ctx.inkBox(str(s))[2]; ctx.restore(); return a
def txtMid(s, x, cy, o={}):   # versão do cards.html: centra pela altura das maiúsculas
    base = cy + asc('H', o) / 2
    xx = x + (o.get('ls') or 0) / 2 if (o.get('align') or 'center') == 'center' else x
    txt(s, xx, base, {'align': 'center', **o})
def txtArrow(s, cx, y, o={}):
    parts = str(s).split('→')
    if len(parts) < 2: return txt(s, cx + (o.get('ls') or 0) / 2, y, {**o, 'align': 'center'})
    ctx.save(); _font(ctx, o); _, _, a, dsc = ctx.inkBox('→'); ctx.restore()
    dy = jround(asc('H', o) / 2 - (a - dsc) / 2)
    ws = [measure(q, o) for q in parts]; wa = measure('→', o)
    xx = cx - (sum(ws) + wa * (len(parts) - 1) - (o.get('ls') or 0)) / 2
    for i, q in enumerate(parts):
        txt(q, xx, y, {**o, 'align': 'left'}); xx += ws[i]
        if i < len(parts) - 1: txt('→', xx, y - dy, {**o, 'align': 'left'}); xx += wa
def fit(s, maxW, o={}):
    size = o.get('size') or 80
    while size > 10 and measure(s, {**o, 'size': size}) > maxW: size -= 2
    return {**o, 'size': size}
def rrect(x, y, w, h, r): ctx.beginPath(); ctx.roundRect(x, y, w, h, r)
def mark(typ, x, y, s, k, color=None, lw=14):
    color = color or C['white']
    ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'
    if typ == 'ok':
        p = [[-.5, .02], [-.15, .38], [.55, -.4]]
        L1 = math.hypot(.35, .36); L2 = math.hypot(.7, .78); tot = L1 + L2; dd = k * tot
        ctx.beginPath(); ctx.moveTo(x + p[0][0] * s, y + p[0][1] * s)
        if dd <= L1:
            q = dd / L1; ctx.lineTo(x + lerp(p[0][0], p[1][0], q) * s, y + lerp(p[0][1], p[1][1], q) * s)
        else:
            ctx.lineTo(x + p[1][0] * s, y + p[1][1] * s); q = (dd - L1) / L2
            ctx.lineTo(x + lerp(p[1][0], p[2][0], q) * s, y + lerp(p[1][1], p[2][1], q) * s)
        ctx.stroke()
    else:
        a = clamp(k * 2); b = clamp(k * 2 - 1)
        ctx.beginPath(); ctx.moveTo(x - .42 * s, y - .42 * s); ctx.lineTo(x + lerp(-.42, .42, a) * s, y + lerp(-.42, .42, a) * s); ctx.stroke()
        if b > 0:
            ctx.beginPath(); ctx.moveTo(x + .42 * s, y - .42 * s); ctx.lineTo(x + lerp(.42, -.42, b) * s, y + lerp(-.42, .42, b) * s); ctx.stroke()
    ctx.restore()

# ============================ MODELO A — QUADRA ============================
def bgA(t, dur, dark=0):
    if OV: ctx.fillStyle = 'rgba(0,0,0,.5)'; ctx.fillRect(0, 0, W, H); return
    z = 1 + t / dur * .05
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.drawImage(woodA, -W / 2 - 150 - t * 6, -H / 2 - 150); ctx.restore()
    if dark: ctx.fillStyle = f'rgba(0,0,0,{dark})'; ctx.fillRect(0, 0, W, H)
    grain(t)
def courtLines(k, cx=1500, a=1):
    ctx.save(); ctx.globalAlpha = .85 * a; ctx.strokeStyle = C['white']; ctx.lineWidth = 10
    L = 2600; ctx.setLineDash([L * k, L])
    ctx.beginPath(); ctx.arc(cx, 540, 330, -PI / 2, PI * 1.5); ctx.stroke()
    ctx.beginPath(); ctx.moveTo(cx, -20); ctx.lineTo(cx, 1100); ctx.stroke()
    ctx.setLineDash([]); ctx.globalAlpha = a * E.out(prog(k, .6, 1))
    ctx.fillStyle = C['white']; ctx.beginPath(); ctx.arc(cx, 540, 16, 0, 7); ctx.fill(); ctx.restore()
def wipeOutA(t, dur):
    if OV: return
    k = E.inOut(prog(t, dur - .45, dur))
    if k <= 0: return
    ctx.fillStyle = C['black']
    ctx.beginPath(); ctx.moveTo(-200, H); ctx.lineTo(-200 + k * 2600, H); ctx.lineTo(-200 + k * 2600 + 400, 0); ctx.lineTo(-200, 0); ctx.fill()
def wipeInA(t):
    if OV: return
    k = E.inOut(prog(t, 0, .45))
    if k >= 1: return
    ctx.fillStyle = C['black']
    ctx.beginPath(); ctx.moveTo(-200 + k * 2600, H); ctx.lineTo(2400, H); ctx.lineTo(2400, 0); ctx.lineTo(-200 + k * 2600 + 400, 0); ctx.fill()
def stampA(s, x, y, k, kMark, typ='x', rot=-.08, w=520):
    if k <= 0: return
    sc = lerp(2.4, 1, E.out5(k))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc); ctx.globalAlpha = clamp(k * 3)
    ctx.fillStyle = 'rgba(10,9,8,.88)'; ctx.fillRect(-w / 2, -70, w, 140); ctx.strokeStyle = C['white']; ctx.lineWidth = 8; ctx.strokeRect(-w / 2, -70, w, 140)
    mark(typ, -w / 2 + 85, 0, 90, kMark, C['white'], 14)
    txtMid(s, 50, 0, fit(s, w - 210, {'size': 88})); ctx.restore()

def A_stamps(t, dur):
    # carimbos grandes e tortos no meio da tela, um de cada vez (cada um entra na sua fala)
    # color: carimbo só de contorno duplo, texto nessa cor e sem caixa escura; noDim: não escurece o vídeo por baixo
    tm = P.get('times') or [.2 + i * 1.0 for i in range(len(P['words']))]
    rots = P.get('rots') or [-.07, .05, -.04]
    cur = -1
    for i, x in enumerate(tm):
        if t >= x: cur = i
    if cur < 0: return
    if OV and not P.get('noDim'):
        ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.fillRect(0, 0, W, H)
    if cur > 0:   # o carimbo anterior some rápido quando o próximo bate
        kp = 1 - clamp((t - tm[cur]) / .12)
        if kp > 0: _stamp(P['words'][cur - 1], rots[(cur - 1) % len(rots)], 1, kp)
    k = prog(t, tm[cur], tm[cur] + .22)
    _stamp(P['words'][cur], rots[cur % len(rots)], k, 1)
def _stamp(s, rot, k, a):
    o = fit(s, 1240, {'size': 250, 'ls': 4}); tw = jround(measure(s, o)); hc = asc('H', o)
    bw = tw + 160; bh = hc + 150
    sc = lerp(1.9, 1, E.out5(k))
    ctx.save(); ctx.translate(W // 2, H // 2); ctx.rotate(rot); ctx.scale(sc, sc); ctx.globalAlpha = clamp(k * 3) * a
    col = P.get('color')
    if col:
        ctx.strokeStyle = col; ctx.lineWidth = 16; ctx.strokeRect(-bw // 2, -bh // 2, bw, bh)
        ctx.lineWidth = 6; ctx.strokeRect(-bw // 2 + 26, -bh // 2 + 26, bw - 52, bh - 52)
        txtMid(s, 0, 0, {**o, 'align': 'center', 'color': col, 'shadow': 'rgba(0,0,0,.55)', 'blur': 18, 'sy': 0}); ctx.restore(); return
    ctx.fillStyle = 'rgba(10,9,8,.9)'; ctx.fillRect(-bw // 2, -bh // 2, bw, bh)
    ctx.strokeStyle = C['white']; ctx.lineWidth = 12; ctx.strokeRect(-bw // 2 + 18, -bh // 2 + 18, bw - 36, bh - 36)
    txtMid(s, 0, 0, {**o, 'align': 'center', 'color': C['white']}); ctx.restore()
def A_bg(t, dur): bgA(t, dur, .45); vignette(.8)
def A_title(t, dur):
    bgA(t, dur, .15); courtLines(E.inOut(prog(t, .2, 1.6))); vignette(.7)
    kn = E.back(prog(t, .3, .9))
    ctx.save(); ctx.translate(250, 640); ctx.scale(kn, kn)
    txt(P['num'], 0, 0, {'size': 360 if len(P['num']) > 2 else 440, 'color': None, 'stroke': C['white'], 'lw': 6, 'align': 'center', 'alpha': .9}); ctx.restore()
    ns = P.get('nameSize') or 240
    maskUp(P['name'], 520, 560, prog(t, .5, 1.1), {'size': ns, 'ls': 6, 'shadow': 'rgba(0,0,0,.6)'})
    if P.get('count') or P.get('line'):
        ks = E.out5(prog(t, .9, 1.5))
        ctx.fillStyle = C['black']; ctx.fillRect(490, 610, ks * 900, 120)
        ctx.fillStyle = C['brownLight']; ctx.fillRect(490, 610, 14, 120 * ks)
        ctx.save(); ctx.beginPath(); ctx.rect(490, 610, ks * 900, 120); ctx.clip()
        if P.get('count'):
            txt(fmt(P['count'] * E.out(prog(t, 1.1, 2.4))), 520, 700, {'size': 92})
            txt(P.get('unit') or '', 520 + measure(fmt(P['count']), {'size': 92}) + 24, 698, {'size': 70, 'font': 'Bebas Neue', 'ls': 4, 'color': C['offwhite']})
        else: txt(P['line'], 520, 700, {'size': 80, 'font': 'Bebas Neue', 'ls': 6})
        ctx.restore()
    if P.get('sub'): maskUp(P['sub'], 524, 800, prog(t, 1.4, 1.9), {'size': 64, 'font': 'Bebas Neue', 'ls': 10})
    if P.get('status'): stampA(P['status'], 1500, 860, prog(t, 2, 2.4), E.out(prog(t, 2.2, 2.6)), 'ok', -.06, 440)
    if not P.get('noOut'): wipeOutA(t, dur)
def A_lower(t, dur):
    kin = E.out5(prog(t, 0, .5)); kout = E.inn(prog(t, dur - .4, dur))
    x = 90 - kout * 1500; y = 960
    nw = 230 if P.get('num') else 0
    w = max(measure(P['name'], {'size': 110, 'ls': 4}), measure(P.get('sub') or '', {'size': 46, 'font': 'Bebas Neue', 'ls': 8})) + 80
    ctx.save(); ctx.translate(jround(x), 0)
    if P.get('num'):
        ctx.save(); ctx.beginPath(); ctx.rect(0, y - 150, nw * kin, 220); ctx.clip()
        ctx.drawImage(woodA, -200, -200 + 300); ctx.fillStyle = 'rgba(0,0,0,.15)'; ctx.fillRect(0, y - 150, nw, 220)
        o = fit(P['num'], nw - 50, {'size': 120}); txtMid(P['num'], nw / 2, y - 40, {**o, 'color': C['white']})
        ctx.restore()
    kb = E.out5(prog(t, .25, .8))
    ctx.fillStyle = C['black']; ctx.fillRect(nw, y - 150, w * kb, 150)
    ctx.fillStyle = C['white']; ctx.fillRect(nw, y, w * kb, 70)
    ctx.save(); ctx.beginPath(); ctx.rect(nw, y - 150, w * kb, 220); ctx.clip()
    maskUp(P['name'], nw + 40, y - 30, prog(t, .45, .95), {'size': 110, 'ls': 4})
    if P.get('sub'): txtMid(P['sub'], nw + w / 2, y + 35, {'size': 46, 'font': 'Bebas Neue', 'ls': 8, 'color': C['black'], 'align': 'center', 'alpha': E.out(prog(t, .7, 1))})
    ctx.restore(); ctx.restore()
def A_money(t, dur):
    bgA(t, dur, .35); vignette(.85); wipeInA(t)
    tn = nz(P.get('tNum'), 2.2); k = E.out(prog(t, max(.3, tn - 1.6), tn + .2))
    txt('US$', 262, 420, {'size': 100, 'font': 'Bebas Neue', 'ls': 6, 'alpha': E.out(prog(t, .4, .8)), 'color': C['offwhite']})
    txt(str(jround(P['usd'] * k)), 250, 760, {'size': 380, 'ls': 4, 'shadow': 'rgba(0,0,0,.6)'})
    maskUp('BILHÕES', 262, 860, prog(t, .9, 1.4), {'size': 110, 'font': 'Bebas Neue', 'ls': 14})
    txt('(ESTIMATIVA)', 266, 920, {'size': 40, 'font': 'Bebas Neue', 'ls': 8, 'color': C['offwhite'], 'alpha': E.out(prog(t, 1.3, 1.8))})
    bx, by1, by2, unit, t2 = 1060, 470, 680, 48, nz(P.get('t2'), 5.4)
    kb1 = E.out(prog(t, t2 - .5, t2)); kb2 = E.out5(prog(t, t2, t2 + 1.4))
    txt('BRASIL • COPA 2014', bx, by1 - 20, {'size': 46, 'font': 'Bebas Neue', 'ls': 6, 'alpha': kb1, 'color': C['offwhite']})
    ctx.fillStyle = C['white']; ctx.globalAlpha = kb1; ctx.fillRect(bx, by1, unit * kb1, 90); ctx.globalAlpha = 1
    txt('CATAR • COPA 2022', bx, by2 - 20, {'size': 46, 'font': 'Bebas Neue', 'ls': 6, 'alpha': kb1, 'color': C['offwhite']})
    ctx.fillStyle = C['black']; ctx.fillRect(bx, by2, unit * 15 * kb2, 90)
    ctx.strokeStyle = C['white']; ctx.lineWidth = 3
    if kb2 > 0: ctx.strokeRect(bx, by2, unit * 15 * kb2, 90)
    i = 1
    while i < 15 * kb2: ctx.fillStyle = 'rgba(246,242,234,.25)'; ctx.fillRect(bx + i * unit, by2 + 10, 2, 70); i += 1
    kx = E.back(prog(t, t2 + 1.3, t2 + 1.8))
    ctx.save(); ctx.translate(bx + unit * 15 - 160, by2 + 230); ctx.scale(kx, kx); ctx.rotate(-.06)
    ctx.fillStyle = C['white']; ctx.fillRect(-150, -80, 300, 120); txt('~15x', 0, 22, {'size': 100, 'align': 'center', 'color': C['black']}); ctx.restore()
    wipeOutA(t, dur)
def A_vs(t, dur):
    bgA(t, dur, .1)
    ks = E.inOut(prog(t, 0, .6)); tr = nz(P.get('tR'), 1.5)
    ctx.fillStyle = C['black']; ctx.fillRect(0, 0, W / 2 * ks, H)
    ctx.fillStyle = C['white']; ctx.fillRect(W / 2 * ks - 6, 0, 12, H); vignette(.5)
    tT = nz(P.get('tTitle'), .3); tl = nz(P.get('tL'), .5); ka = E.out(prog(t, tT, tT + .4))
    if P.get('title'):
        tw = measure(P['title'], {'size': 70, 'font': 'Bebas Neue', 'ls': 18}) + 80
        ctx.globalAlpha = ka; ctx.fillStyle = C['white']; ctx.fillRect(W / 2 - tw / 2, 60, tw, 90); ctx.globalAlpha = 1
        txtMid(P['title'], W / 2, 105, {'size': 70, 'font': 'Bebas Neue', 'ls': 18, 'color': C['black'], 'alpha': ka})
    lt = P.get('ltop') or 'PROMESSA'; rt = P.get('rtop') or 'REALIDADE'
    oTop = {'size': min(fit(lt, W / 2 - 160, {'size': 100})['size'], fit(rt, W / 2 - 160, {'size': 100})['size'])}
    oBig = {'size': min(fit(P['lbig'], W / 2 - 240, {'size': 190})['size'], fit(P.get('rbig') or '0000', W / 2 - 240, {'size': 190})['size'])}
    oSub = {'size': min(fit(P.get('lsub') or '', W / 2 - 160, {'size': 54, 'font': 'Bebas Neue', 'ls': 6})['size'], fit(P.get('rsub') or '', W / 2 - 160, {'size': 54, 'font': 'Bebas Neue', 'ls': 6})['size']), 'font': 'Bebas Neue', 'ls': 6}
    hT = asc('A', oTop); hB = asc('A', oBig); hS = asc('A', oSub); g = 44
    top0 = 170 if P.get('title') else 90; bot0 = H - 90 if P.get('stamp') == '' else 760; blk = hT + g + hB + g + hS
    yT = jround((top0 + bot0) / 2 - blk / 2 + hT); yB = jround(yT + g + hB); yS = jround(yB + g + hS)
    def side(x, top, bigS, sub, t0, col):
        maskUp(top, x, yT, prog(t, t0, t0 + .5), {**oTop, 'align': 'center', 'color': col})
        if bigS is not None: maskUp(bigS, x, yB, prog(t, t0 + .3, t0 + .8), {**oBig, 'align': 'center', 'shadow': 'rgba(0,0,0,.7)'})
        if sub: maskUp(sub, x, yS, prog(t, t0 + .5, t0 + 1), {**oSub, 'align': 'center', 'color': col})
    side(W / 4, lt, P['lbig'], P.get('lsub'), tl, C['offwhite'])
    if P.get('rbig'): side(W * 3 / 4, rt, P['rbig'], P.get('rsub'), tr, C['white'])
    else:
        side(W * 3 / 4, rt, None, P.get('rsub'), tr, C['white'])
        txt(fmt(P['rnum'] * E.out(prog(t, tr + .3, tr + 1.7))), W * 3 / 4, yB, {**oBig, 'align': 'center', 'alpha': E.out(prog(t, tr + .3, tr + .6)), 'shadow': 'rgba(0,0,0,.7)'})
    ts = nz(P.get('tStamp'), 3.2); sx = W * 3 / 4 if P.get('stampSide') == 'r' else W / 2 if P.get('stampSide') == 'c' else W / 4
    if P.get('stamp') != '': stampA(P.get('stamp') or 'NO PAPEL', sx, 850, prog(t, ts, ts + .4), E.out(prog(t, ts + .2, ts + .6)), P.get('stampMark') or 'x', -.08, P.get('stampW') or 520)
    wipeOutA(t, dur)
def A_status(t, dur):
    rows = P['rows']
    if OV:
        sep = nz(P.get('sep'), ': '); oS = {'font': 'Bebas Neue', 'ls': 5}
        sz = min(fit(f'{a}{sep}{b}', 820, {**oS, 'size': 58})['size'] for a, b, *_ in rows)
        need = max(measure(f'{a}{sep}{b}', {**oS, 'size': sz}) for a, b, *_ in rows)
        x = 90; rw = max(760, min(1000, math.ceil(need + 180))); rh = 96; gap = 16; y0 = H - 90 - len(rows) * (rh + gap) + gap
        for i, row in enumerate(rows):
            a, b = row[0], row[1]; m = row[2] if len(row) > 2 else None
            t0 = P['rowT'][i] if P.get('rowT') else .2 + i * .5; k = E.out5(prog(t, t0, t0 + .45)); y = y0 + i * (rh + gap)
            ctx.fillStyle = 'rgba(10,9,8,.9)'; ctx.fillRect(x, y, rw * k, rh)
            ctx.fillStyle = C['white'] if m == 'ok' else C['brownLight']; ctx.fillRect(x, y, 12, rh * k)
            ctx.save(); ctx.beginPath(); ctx.rect(x, y, rw * k, rh); ctx.clip()
            oa = {**oS, 'size': sz}; la = f'{a}{sep}'
            txtMid(la, x + 40, y + rh / 2, {**oa, 'align': 'left', 'color': C['offwhite']})
            txtMid(str(b), x + 40 + measure(la, oa), y + rh / 2, {**oa, 'align': 'left', 'color': C['white']})
            ctx.restore()
            if m: mark(m, x + rw - 60, y + rh / 2, 54, E.out(prog(t, t0 + .35, t0 + .75)), C['white'], 10)
        return
    bgA(t, dur, .2); courtLines(E.inOut(prog(t, .1, 1.4)), 1560); vignette(.75); wipeInA(t)
    maskUp(P['head'], 160, 330, prog(t, .3, .8), {**fit(P['head'], 1600, {'size': 230, 'ls': 4}), 'shadow': 'rgba(0,0,0,.6)'})
    for i, row in enumerate(rows):
        a, b = row[0], row[1]; m = row[2] if len(row) > 2 else None
        t0 = P['rowT'][i] if P.get('rowT') else .9 + i * .55; k = E.out5(prog(t, t0, t0 + .5)); y = 470 + i * 150
        ctx.fillStyle = C['black']; ctx.fillRect(150, y, 1180 * k, 120)
        ctx.fillStyle = C['white'] if m == 'ok' else C['brownLight']; ctx.fillRect(150, y, 14, 120 * k)
        ctx.save(); ctx.beginPath(); ctx.rect(150, y, 1180 * k, 120); ctx.clip()
        sep = nz(P.get('sep'), ': '); oa = {'size': min(fit(f'{r[0]}{sep}{r[1]}', 960, {'size': 76, 'font': 'Bebas Neue', 'ls': 6})['size'] for r in rows), 'font': 'Bebas Neue', 'ls': 6}; la = f'{a}{sep}'
        txtMid(la, 200, y + 60, {**oa, 'align': 'left', 'color': C['offwhite']})
        txtMid(str(b), 200 + measure(la, oa), y + 60, {**oa, 'align': 'left', 'color': C['white']})
        ctx.restore()
        if m: mark(m, 1260, y + 60, 70, E.out(prog(t, t0 + .4, t0 + .8)), C['white'], 12)
    wipeOutA(t, dur)
def A_quote(t, dur):
    bgA(t, dur, .3); courtLines(E.inOut(prog(t, 0, 1.6)), W / 2, .35); vignette(.85); wipeInA(t)
    dl = P.get('delays') or [.4, 1.2]
    for i, s in enumerate(P['lines']):
        maskUp(s, W / 2, 470 + i * 230, prog(t, dl[i], dl[i] + .5), {**fit(s, W - 240, {'size': 240 if i else 150, 'ls': 4}), 'align': 'center', 'color': C['white'] if i else C['offwhite'], 'shadow': 'rgba(0,0,0,.6)'})
    k = E.out5(prog(t, dl[1] + .6, dl[1] + 1.2)); ctx.fillStyle = C['white']; ctx.fillRect(W / 2 - 400 * k, 800, 800 * k, 10)
    wipeOutA(t, dur)
def A_sentence(t, dur):
    bgA(t, dur, .3); courtLines(E.inOut(prog(t, 0, 1.6)), W / 2, .3); vignette(.85); wipeInA(t)
    tT = nz(P.get('tTitle'), .3); ka = E.out(prog(t, tT, tT + .4))
    if P.get('title'):
        ot = {'size': 62, 'font': 'Bebas Neue', 'ls': 16}; tw = jround(measure(P['title'], ot) + 80)
        ctx.globalAlpha = ka; ctx.fillStyle = C['white']; ctx.fillRect(W / 2 - tw / 2, 70, tw, 86); ctx.globalAlpha = 1
        txtMid(P['title'], W / 2, 113, {**ot, 'color': C['black'], 'alpha': ka})
    L = P['lines']; o = {'size': min(fit(l, W - 300, {'size': 128, 'ls': 2})['size'] for l in L), 'ls': 2}
    hc = asc('H', o); g = jround(hc * .52); padY = jround(hc * .3); blk = len(L) * hc + (len(L) - 1) * g
    y = jround((190 + H - 60) / 2 - blk / 2 + hc)
    lineT = P.get('lineT') or []
    for i, l in enumerate(L):
        t0 = nz(lineT[i] if i < len(lineT) else None, .5 + i * .6); k = prog(t, t0, t0 + .5)
        if i == P.get('box'):
            bw = jround(measure(l, o) + 70); kb = E.out5(prog(t, t0, t0 + .35))
            if kb > 0:
                ctx.fillStyle = C['white']; ctx.fillRect(W / 2 - bw / 2, y - hc - padY, bw * kb, hc + padY * 2)
                ctx.save(); ctx.beginPath(); ctx.rect(W / 2 - bw / 2, y - hc - padY, bw * kb, hc + padY * 2); ctx.clip()
                txt(l, W / 2 + 1, y, {**o, 'align': 'center', 'color': C['black']}); ctx.restore()
        else: maskUp(l, W / 2 + 1, y, k, {**o, 'align': 'center', 'color': C['offwhite'] if i < nz(P.get('split'), 99) else C['white'], 'shadow': 'rgba(0,0,0,.6)'})
        y += hc + g
    wipeOutA(t, dur)
def A_frase(t, dur):
    g = ctx.createLinearGradient(0, H * .5, 0, H); g.addColorStop(0, 'rgba(10,9,8,0)'); g.addColorStop(1, 'rgba(10,9,8,.85)')
    ctx.fillStyle = g; ctx.fillRect(0, H * .5, W, H * .5)
    t1 = nz(P.get('t1'), .1); t2 = nz(P.get('t2'), .5)
    kb = E.out5(prog(t, t1, t1 + .5))
    # ly: desce o rótulo e encurta a barra; twExtra: mais largura para o texto; ty/tSize: posição e tamanho do texto
    ly = P.get('ly') or 0; TW = W - 300 + (P.get('twExtra') or 0)
    if not P.get('noBar'): ctx.fillStyle = C['brownLight']; ctx.fillRect(110, 760 + ly, 14, (230 - ly) * kb)
    if P.get('label'):
        o = fit(P['label'], W - 300, {'size': 58, 'font': 'Bebas Neue', 'ls': 8})
        lw = measure(P['label'], o) + 50; ctx.fillStyle = C['black']; ctx.fillRect(150, 770 + ly, lw * kb, 76)
        ctx.save(); ctx.beginPath(); ctx.rect(150, 770 + ly, lw * kb, 76); ctx.clip(); txtMid(P['label'], 175, 808 + ly, {**o, 'align': 'left', 'color': C['offwhite']}); ctx.restore()
    maskUp(P['text'], 150, 960 + (P.get('ty') or 0), prog(t, t2, t2 + .55), {**fit(P['text'], TW, {'size': P.get('tSize') or 120, 'ls': 2}), 'shadow': 'rgba(0,0,0,.8)'})
    kr = E.out5(prog(t, t2 + .4, t2 + 1)); ctx.fillStyle = C['white']
    ctx.fillRect(150, 1002 + (P.get('ty') or 0), min(measure(P['text'], fit(P['text'], TW, {'size': P.get('tSize') or 120, 'ls': 2})), TW) * kr, 7)
def A_age(t, dur):
    n = str(P['n']); oN = {'size': 190}; oA = {'size': 110, 'font': 'Bebas Neue', 'ls': 8}
    wN = measure(n, oN); wA = measure('ANOS', oA); pad = 56; bw = jround(wN + 30 + wA + pad * 2); bh = 230
    x = 90; y = H - 90 - 84 - bh if P.get('sub') else H - 90 - bh; k = E.out5(prog(t, 0, .45))
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, bw * k, bh); ctx.clip()
    ctx.drawImage(woodA, x - 300, y - 200); ctx.fillStyle = 'rgba(0,0,0,.12)'; ctx.fillRect(x, y, bw, bh)
    ctx.strokeStyle = C['white']; ctx.lineWidth = 6; ctx.strokeRect(x + 14, y + 14, bw - 28, bh - 28)
    base = jround(y + bh / 2 + asc(n, oN) / 2)
    maskUp(n, x + pad, base, prog(t, .15, .6), {**oN, 'shadow': 'rgba(0,0,0,.5)'})
    maskUp('ANOS', x + pad + wN + 30, base, prog(t, .3, .75), oA)
    ctx.restore()
    if P.get('sub'):
        oS = fit(P['sub'], W - 400, {'size': 52, 'font': 'Bebas Neue', 'ls': 8}); sw = max(bw, jround(measure(P['sub'], oS) + 80)); ks = E.out5(prog(t, .45, .9))
        ctx.fillStyle = C['black']; ctx.fillRect(x, y + bh, sw * ks, 84)
        ctx.save(); ctx.beginPath(); ctx.rect(x, y + bh, sw * ks, 84); ctx.clip()
        txtMid(P['sub'], x + sw / 2, y + bh + 42, {**oS, 'align': 'center', 'color': C['white']}); ctx.restore()
def _cursor(cx, cy):
    ctx.fillStyle = C['white']; ctx.strokeStyle = C['black']; ctx.lineWidth = 3
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx, cy + 56); ctx.lineTo(cx + 14, cy + 43); ctx.lineTo(cx + 26, cy + 68); ctx.lineTo(cx + 35, cy + 63)
    ctx.lineTo(cx + 23, cy + 39); ctx.lineTo(cx + 42, cy + 39); ctx.closePath(); ctx.fill(); ctx.stroke()
def A_hype(t, dur):
    k = E.back(prog(t, .1, .6)); kout = E.inn(prog(t, dur - .4, dur))
    ctx.save(); ctx.translate(W / 2, jround(900 + kout * 400)); ctx.scale(k, k)
    tP = nz(P.get('tPress'), 1.2); on = t > tP; label = P.get('text') or 'DEIXA SEU HYPE'; o = {'size': 76}; bw = measure(label, o) + 140
    ctx.strokeStyle = C['white']; ctx.lineWidth = 4; ctx.fillStyle = C['white'] if on else C['black']; rrect(-bw / 2, -70, bw, 140, 70); ctx.fill(); ctx.stroke()
    txtMid(label, 0, 0, {**o, 'color': C['black'] if on else C['white']})
    if tP - 1 < t < tP + .7:
        f = E.inOut(prog(t, tP - .8, tP)); _cursor(lerp(-200, 40, f), lerp(220, 20, f))
    ctx.restore()
def A_subscribe(t, dur):
    k = E.back(prog(t, .1, .6)); kout = E.inn(prog(t, dur - .4, dur))
    x = W / 2; y = 900 + kout * 400
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    tL = nz(P.get('tLike'), 1.6); tS = nz(P.get('tSub'), 2.6); tB = nz(P.get('tBell'), 3.5)
    pressed = t > tL; sub = t > tS; bell = t > tB
    ctx.strokeStyle = C['white']; ctx.lineWidth = 4
    ctx.fillStyle = C['white'] if pressed else C['black']; rrect(-610, -65, 200, 130, 65); ctx.fill(); ctx.stroke()
    txtMid('LIKE', -510, 0, {'size': 64, 'color': C['black'] if pressed else C['white']})
    ctx.fillStyle = C['brownMid'] if sub else C['black']; rrect(-370, -65, 560, 130, 65); ctx.fill(); ctx.stroke()
    txtMid('INSCRITO' if sub else 'INSCREVA-SE', -90, 0, {'size': 72})
    sw = math.sin((t - tB) * 22) * math.exp(-(t - tB) * 3) * .5 if bell else 0
    ctx.save(); ctx.translate(320, 0); ctx.rotate(sw)
    ctx.fillStyle = C['white'] if bell else C['black']; ctx.beginPath(); ctx.arc(0, 0, 65, 0, 7); ctx.fill(); ctx.stroke()
    ctx.fillStyle = C['black'] if bell else C['white']
    ctx.beginPath(); ctx.moveTo(-30, 22); ctx.quadraticCurveTo(-28, -38, 0, -38); ctx.quadraticCurveTo(28, -38, 30, 22); ctx.closePath(); ctx.fill()
    ctx.fillRect(-38, 18, 76, 10); ctx.beginPath(); ctx.arc(0, 36, 9, 0, 7); ctx.fill(); ctx.restore()
    ev = sorted([[tL, -510], [tS, -90], [tB, 320]], key=lambda e: e[0])
    pts = [[-200, 220, max(.8, ev[0][0] - .9)]] + [[e[1], 20, e[0]] for e in ev]
    cx, cy = pts[0][0], pts[0][1]
    for i in range(1, len(pts)):
        a = max(pts[i - 1][2], pts[i][2] - .7); f = E.inOut(prog(t, a, pts[i][2]))
        if t >= a: cx = lerp(pts[i - 1][0], pts[i][0], f); cy = lerp(pts[i - 1][1], pts[i][1], f)
    if pts[0][2] - .3 < t < tB + .8: _cursor(cx, cy)
    ctx.restore()

# ============================ MODELO B — PLACAR ============================
def led(s, x, y, o={}):
    cell = o.get('cell') or 10; size = o.get('size') or 200; k = nz(o.get('k'), 1)
    if cell <= 8:
        txt(s, x, y, {'size': size * .92, 'font': o.get('font') or 'Anton', 'ls': min(o.get('ls') or 0, 10), 'align': o.get('align'), 'color': o.get('color') or C['white'],
                      'alpha': clamp(k * 1.5), 'shadow': 'rgba(255,240,220,.55)', 'blur': 16, 'sy': 0})
        return measure(s, {'size': size * .92, 'font': o.get('font') or 'Anton'})
    dg = dotC.ctx; dotC.clear(); dg.setTransform(1, 0, 0, 1, 0, 0)
    dg.setFont(size / cell, o.get('font') or 'Anton'); dg.letterSpacing = (o.get('ls') or 0) / cell
    import re as _re
    m = math.ceil(size / cell * .4) if _re.search(r'[^\x00-\x7f]', s) else 0
    w = min(600, math.ceil(dg.measureText(s)) + 2); h = math.ceil(size / cell * 1.25) + m; base = jround(size / cell) + m
    dg.fillStyle = '#fff'; dg.fillText(s, 1, base)
    idd = dotC.array()[..., 3].copy()
    ox = x - w * cell / 2 if o.get('align') == 'center' else x - w * cell if o.get('align') == 'right' else x
    oy = y - size - m * cell
    r = rng(99)
    capTop = base - dg.inkBox('H')[2]; accent = m > 0
    ctx.save(); ctx.fillStyle = o.get('color') or C['white']
    ctx.beginPath()
    for j in range(h):
        for i in range(w):
            if accent and j + .5 < capTop - .6: continue
            if idd[j, i] > 110 and (k >= 1 or r() < k * 1.15):
                cxx = ox + i * cell + cell / 2; cyy = oy + j * cell + cell / 2; ctx.moveTo(cxx + cell * .38, cyy); ctx.arc(cxx, cyy, cell * .38, 0, 7)
    if accent:
        w2 = min(1200, w * 2); h2 = math.ceil(capTop * 2)
        dotC.clear(); dg.save(); dg.scale(2, 2); dg.fillText(s, 1, base); dg.restore()
        id2 = dotC.array()[..., 3].copy(); c2 = cell / 2
        for j in range(min(480, h2)):
            if not (j + .5 < (capTop - .6) * 2): break
            for i in range(w2):
                if id2[j, i] > 110 and (k >= 1 or r() < k * 1.15):
                    cxx = ox + i * c2 + c2 / 2; cyy = oy + j * c2 + c2 / 2; ctx.moveTo(cxx + c2 * .42, cyy); ctx.arc(cxx, cyy, c2 * .42, 0, 7)
    # no canvas cada ponto tem a sua sombra; aqui a sombra sai de uma vez, somada como se fossem uma por cima da outra
    ctx.shadowColor = 'rgba(255,240,220,.55)'; ctx.shadowBlur = 14; ctx.shadowAccum = True
    ctx.fill(); ctx.restore()
    return w * cell
def frameB(t=0):
    if OV: ctx.fillStyle = 'rgba(10,9,8,.62)'; ctx.fillRect(70, 70, W - 140, H - 140)
    else:
        ctx.fillStyle = C['black']; ctx.fillRect(0, 0, W, H)
        ctx.fillStyle = 'rgba(90,54,34,.28)'; ctx.beginPath()
        for y in range(95, H - 95, 14):
            for x in range(95, W - 95, 14): ctx.rect(x, y, 3, 3)
        ctx.fill(); ctx.beginPath()
        gx = W * (.2 + .6 * (.5 + .5 * math.sin(t * .35))); gl = ctx.createRadialGradient(gx, H * .45, 40, gx, H * .45, 900)
        gl.addColorStop(0, 'rgba(138,90,58,.16)'); gl.addColorStop(1, 'rgba(138,90,58,0)'); ctx.fillStyle = gl; ctx.fillRect(70, 70, W - 140, H - 140)
        grain(t, .6)
    ctx.fillStyle = ctx.createPattern(woodB)
    ctx.fillRect(0, 0, W, 70); ctx.fillRect(0, H - 70, W, 70); ctx.fillRect(0, 0, 70, H); ctx.fillRect(W - 70, 0, 70, H)
    ctx.strokeStyle = 'rgba(0,0,0,.7)'; ctx.lineWidth = 6; ctx.strokeRect(70, 70, W - 140, H - 140)
    ctx.strokeStyle = 'rgba(246,242,234,.12)'; ctx.lineWidth = 2; ctx.strokeRect(78, 78, W - 156, H - 156)
def panel(x, y, w, h, k):
    ctx.save(); ctx.globalAlpha = E.out(k); ctx.fillStyle = 'rgba(36,20,11,.9)'; rrect(x, y, w, h * E.out5(k), 14); ctx.fill()
    ctx.strokeStyle = C['brownLight']; ctx.lineWidth = 3; ctx.stroke(); ctx.restore()
def odo(n, x, y, size, k, o={}):
    s = n if isinstance(n, str) else fmt(n); dw = measure('0', {'size': size}) + 6
    isd = lambda ch: ch.isdigit()
    cx = x - (sum(dw if isd(ch) else dw * .45 for ch in s) / 2 if o.get('align') == 'center' else 0)
    for i, ch in enumerate(s):
        if not isd(ch): txt(ch, cx, y, {'size': size}); cx += dw * .45; continue
        kk = E.out5(clamp(k * 1.4 - i * .06)); roll = int(ch) + (1 - kk) * (10 + i * 3)
        ctx.save(); ctx.beginPath(); ctx.rect(cx - 4, y - size * 1.02, dw, size * 1.2); ctx.clip()
        ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect(cx - 4, y - size * 1.02, dw - 4, size * 1.2)
        for q in range(math.floor(roll) - 1, math.floor(roll) + 2): txt(str(((q % 10) + 10) % 10), cx + dw / 2 - 5, y + (q - roll) * size * 1.15, {'size': size, 'align': 'center'})
        ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.fillRect(cx - 4, y - size * .42, dw - 4, 3); ctx.restore(); cx += dw
def flashOut(t, dur):
    if OV: return
    k = prog(t, dur - .3, dur)
    if k > 0: ctx.fillStyle = f'rgba(0,0,0,{k})'; ctx.fillRect(0, 0, W, H)
def ticker(msg, t, t0, y=905, bg=None, fg=None):
    bg = bg or C['white']; fg = fg or C['black']
    tk = prog(t, t0, t0 + .3)
    if tk <= 0: return
    ctx.save(); ctx.globalAlpha = tk; ctx.fillStyle = bg; ctx.fillRect(70, y, W - 140, 74)
    ctx.beginPath(); ctx.rect(70, y, W - 140, 74); ctx.clip()
    mw = measure(msg, {'size': 58, 'font': 'Bebas Neue', 'ls': 6}); off = -math.fmod((t - t0) * 260, mw)
    for i in range(4): txt(msg, 70 + off + i * mw, y + 57, {'size': 58, 'font': 'Bebas Neue', 'ls': 6, 'color': fg})
    ctx.restore()
def bannerB(s, t, t0, y=790, blinkUntil=.8):
    if t < t0: return
    blink = math.floor(t * 8) % 2 if t < t0 + blinkUntil else 1
    o = fit(s, W - 360, {'size': 100}); w = measure(s, o) + 120
    ctx.fillStyle = C['white'] if blink else C['black']; ctx.fillRect(W / 2 - w / 2, y, w, 150)
    txtMid(s, W / 2, y + 75, {**o, 'color': C['black'] if blink else C['white']})
def headerB(s, y, t, t0=0):
    fo = fit(s, W - 420, {'size': 62, 'font': 'Bebas Neue', 'ls': 12}); w = measure(s, fo) + 140
    panel(W / 2 - w / 2, y, w, 100, prog(t, t0, t0 + .3))
    if t > t0 + .2: txtMid(s, W / 2 + 0, y + 50, {'size': fo['size'], 'font': 'Bebas Neue', 'ls': 12, 'alpha': E.out(prog(t, t0 + .2, t0 + .5)), 'shadow': 'rgba(255,240,220,.5)', 'blur': 14, 'sy': 0})

def B_title(t, dur):
    frameB(t)
    oL = fit(P['num'], W - 520, {'size': 74, 'font': 'Bebas Neue', 'ls': 14}); pw = jround(measure(P['num'], oL) + 140); ph = 116
    lines = P['name'].split('\n'); g3 = 70
    nS = min([(P.get('nameSize') or 300) if len(lines) == 1 else min(P.get('nameSize') or 300, 220)] + [fit(l, W - 300, {'size': P.get('nameSize') or 300})['size'] for l in lines]); hN1 = asc('H', {'size': nS}) * 1.04; hN = hN1 * len(lines) + g3 * (len(lines) - 1)
    oS = fit(P['sub'], W - 300, {'size': 70, 'font': 'Bebas Neue', 'ls': 14}) if P.get('sub') else None; hS = asc(P['sub'], oS) if P.get('sub') else 0
    g1, g2 = 84, 56; blk = ph + g1 + hN + (g2 + hS if P.get('sub') else 0); y0 = jround(H / 2 - blk / 2 - (50 if P.get('ticker') else 0))
    panel(W / 2 - pw / 2, y0, pw, ph, prog(t, .1, .5))
    if t > .3: txtMid(P['num'], W / 2, y0 + ph / 2, {**oL, 'alpha': E.out(prog(t, .3, .6)), 'shadow': 'rgba(255,240,220,.55)', 'blur': 16, 'sy': 0})
    yN = jround(y0 + ph + g1 + hN)
    for i, l in enumerate(lines): led(l, W / 2, jround(yN - (len(lines) - 1 - i) * (hN1 + g3)), {'size': nS, 'cell': P.get('cell') or 12, 'align': 'center', 'k': prog(t, .5 + .15 * i, 1.1 + .15 * i)})
    if P.get('sub'): txt(P['sub'], W / 2 + 7, jround(yN + g2 + hS), {**oS, 'align': 'center', 'color': C['offwhite'], 'alpha': E.out(prog(t, 1.1, 1.5))})
    if P.get('ticker'): ticker(P['ticker'], t, 1.4)
    flashOut(t, dur)
def B_alert(t, dur):
    frameB(t); headerB(P['head'], 150, t, .1)
    led(P['big'], W / 2, 560, {'size': min(260, math.floor(260 * 7 / max(7, len(P['big'])))), 'cell': 11, 'align': 'center', 'k': prog(t, .5, 1.1)})
    if P.get('sub'): txt(P['sub'], W / 2, 680, {**fit(P['sub'], W - 300, {'size': 80}), 'align': 'center', 'alpha': E.out(prog(t, nz(P.get('tSub'), 1), nz(P.get('tSub'), 1) + .4))})
    if P.get('banner'): bannerB(P['banner'], t, P.get('tBanner') or 2)
    if P.get('ticker'): ticker(P['ticker'], t, 1.2, 905, C['black'], C['white'])
    flashOut(t, dur)
def B_counter(t, dur):
    frameB(t)
    if P.get('head'): headerB(P['head'], 150, t, .1)
    panel(360, 340, 1200, 300, prog(t, .3, .7))
    tn = nz(P.get('tNum'), .4)
    if t > tn: odo(P['n'], W / 2, 570, 210, prog(t, tn, tn + 1.4), {'align': 'center'})
    led(P['label'], W / 2, 800, {'size': 140, 'cell': 7, 'align': 'center', 'k': prog(t, tn + .6, tn + 1.1)})
    if P.get('sub') and not (P.get('banner') and t > (P.get('tBanner') or 3)):
        ts = nz(P.get('tSub'), 1.7)
        txt(P['sub'], W / 2, 880, {**fit(P['sub'], W - 300, {'size': 60, 'font': 'Bebas Neue', 'ls': 12}), 'font': 'Bebas Neue', 'ls': 12, 'align': 'center', 'color': C['offwhite'], 'alpha': E.out(prog(t, ts, ts + .4))})
    if P.get('banner'): bannerB(P['banner'], t, P.get('tBanner') or 3, 838)
    flashOut(t, dur)
def B_vs(t, dur):
    frameB(t); headerB(P['title'], 130, t)
    txt(P.get('l') or 'PROMESSA', 480, 370, {'size': 70, 'font': 'Bebas Neue', 'ls': 10, 'align': 'center', 'color': C['offwhite'], 'alpha': E.out(prog(t, .4, .7))})
    txt(P.get('r') or 'REALIDADE', 1440, 370, {'size': 70, 'font': 'Bebas Neue', 'ls': 10, 'align': 'center', 'color': C['offwhite'], 'alpha': E.out(prog(t, .6, .9))})
    panel(200, 400, 560, 230, prog(t, .5, .9)); panel(1160, 400, 560, 230, prog(t, .7, 1.1))
    if t > .7: odo(P['ln'], 480, 580, 150, prog(t, .7, 1.8), {'align': 'center'})
    if t > 1.2: odo(P['rn'], 1440, 580, 150, prog(t, 1.2, 2.6), {'align': 'center'})
    led('X', W / 2, 590, {'size': 150, 'cell': 10, 'align': 'center', 'k': prog(t, 1, 1.3)})
    txt(P['ls'], 480, 690, {**fit(P['ls'], 540, {'size': 46, 'font': 'Bebas Neue', 'ls': 6}), 'align': 'center', 'alpha': E.out(prog(t, 1.4, 1.8))})
    txt(P['rs'], 1440, 690, {**fit(P['rs'], 540, {'size': 46, 'font': 'Bebas Neue', 'ls': 6}), 'align': 'center', 'alpha': E.out(prog(t, 2.4, 2.8))})
    if P.get('banner'): bannerB(P['banner'], t, P.get('tBanner') or 3.2)
    flashOut(t, dur)
def _ink(s, o):
    ctx.save(); _font(ctx, o); l, r, _, _ = ctx.inkBox(str(s)); w = ctx.measureText(str(s)); ctx.restore(); return {'W': w, 'l': l, 'r': r}
def B_scores(t, dur):
    if OV:
        h, hs, as_, a = P['rows'][0][:4]; ph = 150; x = 90; y = H - 90 - ph
        t0 = P['rowT'][0] if P.get('rowT') else .1; k = prog(t, t0, t0 + .4)
        on = min(fit(h, 285, {'size': 62})['size'], fit(a, 285, {'size': 62})['size']); oN = {'size': on}; ds = 96
        dw = measure('0', {'size': ds}) + 6
        def dig(v):
            s = str(v)
            if len(s) == 1: return _ink(s, {'size': ds})
            Wd = len(s) * dw - 6; return {'W': Wd, 'l': 0, 'r': Wd}
        nh = _ink(h, oN); na = _ink(a, oN); dh = dig(hs); da = dig(as_)
        PAD = P.get('pad') or 44; G = P.get('gap') or 56; D = 95
        cH = nh['r'] + G + dh['W'] / 2 - dh['l']; cX = cH + D; cA = cX + D
        xA = cA - da['W'] / 2 + da['r'] + G - na['l']; inner0 = nh['l']; inner1 = xA + na['r']
        oT0 = {'size': 46, 'font': 'Bebas Neue', 'ls': 8}; twNat = measure(P['title'], oT0) + 60
        w = jround(max(inner1 - inner0 + 2 * PAD, min(twNat, P.get('w') or 1000))); pad = (w - (inner1 - inner0)) / 2
        ox = x + pad - inner0
        oT = fit(P['title'], w - 60, oT0); th = 70; tw = jround(min(w, measure(P['title'], oT) + 60))
        ctx.save(); ctx.globalAlpha = E.out(k)
        ctx.fillStyle = ctx.createPattern(woodB); ctx.fillRect(x - 14, y - th - 14, tw + 28, th + 14); ctx.fillRect(x - 14, y - 14, w + 28, ph + 28)
        ctx.fillStyle = C['white']; ctx.fillRect(x, y - th - 4, tw, th)
        txtMid(P['title'], x + tw / 2, y - th - 4 + th / 2, {**oT, 'color': C['black']})
        ctx.fillStyle = C['black']; ctx.fillRect(x, y, w, ph)
        _dots(x, y, w, ph, 10)
        cy = y + ph / 2
        txtMid(h, jround(ox), cy, {**oN, 'align': 'left'}); txtMid(a, jround(ox + xA), cy, {**oN, 'align': 'left'})
        base = jround(cy + asc('0', {'size': ds}) / 2)
        if t > t0 + .1:
            odo(hs, jround(ox + cH) + 5, base, ds, prog(t, t0 + .1, t0 + .9), {'align': 'center'}); odo(as_, jround(ox + cA) + 5, base, ds, prog(t, t0 + .1, t0 + .9), {'align': 'center'})
        txtMid('X', jround(ox + cX), cy, {'size': 54, 'font': 'Bebas Neue', 'color': C['offwhite']})
        ctx.restore(); return
    frameB(t); headerB(P['title'], 110, t)
    for i, row in enumerate(P['rows']):
        h, hs, as_, a = row[:4]; note = row[4] if len(row) > 4 else None
        t0 = P['rowT'][i] if P.get('rowT') else .5 + i * (P.get('step') or .9); y = 280 + i * 210; k = prog(t, t0, t0 + .4)
        panel(180, y, W - 360, 170, k)
        if k <= 0: continue
        txt(h, 640, y + 115, {'size': 84, 'align': 'right', 'alpha': E.out(k)}); txt(a, 1280, y + 115, {'size': 84, 'alpha': E.out(k)})
        odo(hs, 790, y + 125, 110, prog(t, t0 + .2, t0 + 1), {'align': 'center'}); odo(as_, 1130, y + 125, 110, prog(t, t0 + .2, t0 + 1), {'align': 'center'})
        led('X', 960, y + 120, {'size': 80, 'cell': 7, 'align': 'center', 'k': 1})
        if note: txt(note, 960, y + 158, {'size': fit(note, W - 460, {'size': 34, 'font': 'Bebas Neue', 'ls': 8})['size'], 'font': 'Bebas Neue', 'ls': 8, 'align': 'center', 'color': C['offwhite'], 'alpha': E.out(prog(t, t0 + .6, t0 + 1))})
    flashOut(t, dur)
def _dots(x, y, w, h, m0):  # pontinhos marrons do painel de LED (fillRect 3x3 a cada 14 px)
    ctx.fillStyle = 'rgba(90,54,34,.3)'; ctx.beginPath()
    yy = y + m0
    while yy < y + h - 6:
        xx = x + m0
        while xx < x + w - 6: ctx.rect(xx, yy, 3, 3); xx += 14
        yy += 14
    ctx.fill(); ctx.beginPath()
def B_fill(t, dur):
    frameB(t); headerB(P['title'], 120, t)
    cols, rows, cw, ch, x0, y0 = 20, 8, 52, 46, 170, 300; tot = cols * rows; lit = jround(tot * P['n'] / P['cap'])
    for j in range(rows):
        for i in range(cols):
            idx = j * cols + i; on = idx < lit * E.out(prog(t, .8, 2)); seen = prog(t, .3 + idx * .004, .5 + idx * .004)
            if seen <= 0: continue
            ctx.globalAlpha = seen; ctx.fillStyle = C['white'] if on else 'rgba(90,54,34,.6)'
            if on: ctx.shadowColor = 'rgba(255,240,220,.6)'; ctx.shadowBlur = 12
            rrect(x0 + i * cw, y0 + j * ch, cw - 10, ch - 12, 6); ctx.fill(); ctx.shadowBlur = 0; ctx.globalAlpha = 1
    rx = 1270; panel(rx, 300, 500, 360, prog(t, .6, 1))
    if t > .8:
        txt(P['nLabel'], rx + 250, 370, {'size': 46, 'font': 'Bebas Neue', 'ls': 8, 'align': 'center', 'color': C['offwhite']})
        odo(P['n'], rx + 250, 480, 100, prog(t, .9, 2), {'align': 'center'})
        txt(P['capLabel'], rx + 250, 560, {'size': 46, 'font': 'Bebas Neue', 'ls': 8, 'align': 'center', 'color': C['offwhite']})
        odo(P['cap'], rx + 250, 640, 70, prog(t, 1.2, 2.2), {'align': 'center'})
    if P.get('banner'): bannerB(P['banner'], t, P.get('tBanner') or 3, 720)
    flashOut(t, dur)
def B_timeline(t, dur):
    pts = P['points']; n = len(pts); w = W - 180; h = 250; x = 90; y = H - 60 - h; pad = 190
    pos = P.get('pos') or [i / (n - 1) for i in range(n)]
    px = lambda i: jround(x + pad + pos[i] * (w - 2 * pad))
    ptT = P.get('ptT') or []
    T = lambda i: nz(ptT[i] if i < len(ptT) else None, .4 + i * 1.2)
    k = E.out5(prog(t, 0, .45)); ly = y + 140
    ctx.save(); ctx.beginPath(); ctx.rect(x - 14, y - 14, (w + 28) * k, h + 28); ctx.clip()
    ctx.fillStyle = ctx.createPattern(woodB); ctx.fillRect(x - 14, y - 14, w + 28, h + 28)
    ctx.fillStyle = 'rgba(10,9,8,.93)'; ctx.fillRect(x, y, w, h)
    _dots(x, y, w, h, 10)
    ctx.restore()
    if P.get('title'):
        oT = {'size': 46, 'font': 'Bebas Neue', 'ls': 8}; tw = jround(measure(P['title'], oT) + 60); th = 70
        ctx.save(); ctx.beginPath(); ctx.rect(x - 14, y - th - 18, (tw + 28) * k, th + 18); ctx.clip()
        ctx.fillStyle = ctx.createPattern(woodB); ctx.fillRect(x - 14, y - th - 18, tw + 28, th + 18)
        ctx.fillStyle = C['white']; ctx.fillRect(x, y - th - 4, tw, th); txtMid(P['title'], x + tw / 2, y - th - 4 + th / 2, {**oT, 'color': C['black']}); ctx.restore()
    ctx.save(); ctx.beginPath(); ctx.rect(x - 14, y - 14, (w + 28) * k, h + 28); ctx.clip()
    ctx.fillStyle = 'rgba(246,242,234,.18)'; ctx.fillRect(px(0), ly - 3, px(n - 1) - px(0), 6)
    for i in range(1, n):
        kl = E.inOut(prog(t, T(i) - .7, T(i)))
        if kl > 0: ctx.fillStyle = C['white']; ctx.fillRect(px(i - 1), ly - 4, (px(i) - px(i - 1)) * kl, 8)
    oN = {'size': min(fit(p[0], 420, {'size': 58})['size'] for p in pts)}
    oD = {'size': 40, 'font': 'Bebas Neue', 'ls': 6}
    for i, p in enumerate(pts):
        name = p[0]; det = p[1] if len(p) > 1 else None
        t0 = T(i); kp = E.back(prog(t, t0, t0 + .35)); ka = E.out(prog(t, t0 + .1, t0 + .5))
        if kp <= 0: continue
        ctx.save(); ctx.translate(px(i), ly); ctx.scale(kp, kp)
        ctx.fillStyle = C['white']; ctx.shadowColor = 'rgba(255,240,220,.7)'; ctx.shadowBlur = 18
        ctx.beginPath(); ctx.arc(0, 0, 17, 0, PI * 2); ctx.fill(); ctx.shadowBlur = 0
        ctx.fillStyle = C['black']; ctx.beginPath(); ctx.arc(0, 0, 7, 0, PI * 2); ctx.fill(); ctx.restore()
        txtMid(name, px(i), y + 62, {**oN, 'alpha': ka, 'shadow': 'rgba(255,240,220,.4)', 'blur': 12, 'sy': 0})
        if det: txtMid(det, px(i), y + 206, {**fit(det, 2 * pad - 40, oD), 'color': C['offwhite'], 'alpha': ka})
    for i, g in enumerate(P.get('gaps') or []):
        kg = E.out(prog(t, T(i + 1) - .45, T(i + 1) - .1))
        if kg <= 0 or not g: continue
        og = {'size': 40, 'font': 'Bebas Neue', 'ls': 5}; gw = jround(measure(g, og) + 36); cx = (px(i) + px(i + 1)) / 2
        ctx.globalAlpha = kg; ctx.fillStyle = C['white']; ctx.fillRect(cx - gw / 2, ly - 25, gw, 50); ctx.globalAlpha = 1
        txtMid(g, cx, ly, {**og, 'color': C['black'], 'alpha': kg})
    ctx.restore()
def B_checklist(t, dur):
    rows = P['rows']
    if OV:
        n = len(rows); gap = 18; x0 = 90; ph = 170; fill = bool(P.get('fill'))
        sw = W / n; ins = 3 + 10; y = H - ph - 8 if fill else H - 70 - ph
        for i, (name, st, ok) in enumerate(rows):
            x = jround(i * sw + (ins if i > 0 else 8)) if fill else x0 + i * (math.floor((W - 180 - gap * (n - 1)) / n) + gap)
            pw = jround((i + 1) * sw - (ins if i < n - 1 else 8)) - x if fill else math.floor((W - 180 - gap * (n - 1)) / n)
            t0 = P['rowT'][i] if P.get('rowT') else .3 + i * .5; k = prog(t, t0, t0 + .35)
            if k <= 0: continue
            ctx.save(); ctx.globalAlpha = E.out(k)
            ctx.fillStyle = ctx.createPattern(woodB); ctx.fillRect(x - 8, y - 8, pw + 16, ph + 16)
            ctx.fillStyle = 'rgba(10,9,8,.92)'; ctx.fillRect(x, y, pw, ph)
            txtMid(name, x + pw / 2, y + 50, fit(name, pw - 40, {'size': 54}))
            ks = prog(t, t0 + .3, t0 + .6)
            if ks > 0:
                ctx.globalAlpha = clamp(ks * 2)
                bw = pw - 50; bx = x + 25; by = y + 92; bh = 58
                okf = ok is True   # True = ✓; False = ✗; None = '?'; 'none' = só o texto centralizado
                ctx.fillStyle = C['white'] if okf else 'transparent'; ctx.strokeStyle = C['white']; ctx.lineWidth = 4; rrect(bx, by, bw, bh, 8)
                ctx.fill() if okf else ctx.stroke()
                os_ = fit(st, bw - 100, {'size': 40, 'font': 'Bebas Neue', 'ls': 3}); tw = measure(st, os_); cx = bx + bw / 2 + 22
                if ok == 'none': cx = bx + bw / 2
                elif ok is None: txtMid('?', cx - tw / 2 - 34, by + bh / 2, {'size': 46, 'color': C['white'], 'alpha': E.out(ks)})
                else: mark('ok' if ok else 'x', cx - tw / 2 - 34, by + bh / 2, 30, E.out(ks), C['black'] if ok else C['white'], 7)
                txtMid(st, cx, by + bh / 2, {**os_, 'color': C['black'] if ok is True else C['white']})
            ctx.restore()
        return
    frameB(t); headerB(P['title'], 110, t)
    for i, (name, st, ok) in enumerate(rows):
        nr = math.ceil(len(rows) / 2); col = i % 2; row = i // 2; lone = len(rows) % 2 and i == len(rows) - 1
        x = (W - 780) / 2 if lone else 160 + col * 820; y = 270 + max(0, 4 - nr) * 85 + row * 170; t0 = P['rowT'][i] if P.get('rowT') else .4 + i * (P.get('step') or .35)
        k = prog(t, t0, t0 + .35); panel(x, y, 780, 140, k)
        if k <= 0: continue
        txt(name, x + 36, y + 90, {**fit(name, 390, {'size': 54}), 'alpha': E.out(k)})
        ks = prog(t, t0 + .3, t0 + .6)
        if ks > 0:
            ctx.save(); ctx.globalAlpha = clamp(ks * 2)
            ctx.fillStyle = C['white'] if ok else 'transparent'; ctx.strokeStyle = C['white']; ctx.lineWidth = 4
            rrect(x + 440, y + 30, 310, 80, 8); ctx.fill() if ok else ctx.stroke()
            mark('ok' if ok else 'x', x + 478, y + 70, 40, E.out(ks), C['black'] if ok else C['white'], 8)
            txtMid(st, x + 628, y + 70, {**fit(st, 230, {'size': 46, 'font': 'Bebas Neue', 'ls': 3}), 'color': C['black'] if ok else C['white']}); ctx.restore()
    flashOut(t, dur)

def txt_ord(s, cx, y, o):
    # ª e º menores e no alto (ordinal: "2ª", "38ª RODADA")
    if 'ª' not in s and 'º' not in s: return txt(s, cx, y, o)
    import re
    parts = [p for p in re.split(r'([ªº])', s) if p]; sz = o.get('size') or 80; ks = .6
    def oo(p): return {**o, 'size': sz * ks, 'align': 'left'} if p in 'ªº' else {**o, 'align': 'left'}
    tot = sum(measure(p, oo(p)) for p in parts); x = cx - tot / 2; ch = asc('H', {**o})
    for p in parts:
        dy = -ch * (1 - ks) if p in 'ªº' else 0
        txt(p, jround(x), jround(y + dy), oo(p)); x += measure(p, oo(p))
def B_mini(t, dur):
    sq = bool(P.get('square')); w = 440 if sq else (P.get('w') or 820); h = 440 if sq else (P.get('h') or 330)
    x = 90 if P.get('side') == 'l' else W - 90 - w
    y = nz(P.get('y'), ((H - 90 - 440 if P.get('sub') else H - 50 - h) if sq else H - 50 - 104 - h + 40))
    sc = P.get('scale') or 1
    k = E.out5(prog(t, 0, .45))
    ctx.save(); ctx.beginPath(); ctx.rect(x - 22, y - 22, (w + 44) * k, h + 44); ctx.clip()
    ctx.fillStyle = ctx.createPattern(woodB); ctx.fillRect(x - 22, y - 22, w + 44, h + 44)
    ctx.fillStyle = C['black']; ctx.fillRect(x, y, w, h)
    _dots(x, y, w, h, 12)
    oH = fit(P['head'], w - 60, {'size': 50 * sc, 'font': 'Bebas Neue', 'ls': 8}) if P.get('head') else None
    hasN = P.get('n') is not None
    ns = (190 if sq else 130) * sc; bigS = 0 if hasN else fit(P['big'], w - 90, {'size': (170 if sq else 124) * sc})['size']
    oL = fit(P['label'], w - 60, {'size': (96 if sq else 62) * sc}) if P.get('label') else None
    hH = asc('A', oH) if oH else 0; hN = asc('0', {'size': ns}) if hasN else asc('H', {'size': bigS}); hL = asc('A', oL) if oL else 0; g = jround((34 if sq else 30) * sc)
    blk = (hH + g if oH else 0) + hN + (g + hL if oL else 0); cy = jround(y + h / 2 - blk / 2)
    if oH:
        cy += hH; txtArrow(P['head'], x + w / 2, cy, {**oH, 'color': C['offwhite'], 'alpha': E.out(prog(t, .2, .5)), 'shadow': 'rgba(255,240,220,.4)', 'blur': 12, 'sy': 0}); cy += g
    cy += hN
    if hasN:
        tN = nz(P.get('tNum'), .3)   # tNum: quando o número começa a girar; numDur: quanto tempo leva para chegar nele
        if t > tN: odo(P['n'], x + w / 2, cy, ns, prog(t, tN, tN + nz(P.get('numDur'), 1.3)), {'align': 'center'})
    elif ' + ' in P['big']:
        ob = {'size': bigS, 'alpha': E.out(prog(t, .3, .7)), 'shadow': 'rgba(255,240,220,.55)', 'blur': 18, 'sy': 0}
        a, b = P['big'].split(' + ', 1); x0 = x + w / 2 - measure(P['big'], ob) / 2
        txt(a, x0, cy, ob); txt(b, x0 + measure(a + ' + ', ob), cy, ob)
        txt('+', x0 + measure(a + ' ', ob), cy - jround(bigS * .12), ob)
    else: txt_ord(P['big'], x + w / 2, cy, {'size': bigS, 'align': 'center', 'alpha': E.out(prog(t, .3, .7)), 'shadow': 'rgba(255,240,220,.55)', 'blur': 18, 'sy': 0})
    if oL:
        cy += g + hL; txt_ord(P['label'], x + w / 2, cy, {**oL, 'align': 'center', 'alpha': E.out(prog(t, .9, 1.3)), 'shadow': 'rgba(255,240,220,.45)', 'blur': 14, 'sy': 0})
    ctx.restore()
    if P.get('sub'):
        o = fit(P['sub'], w, {'size': 46, 'font': 'Bebas Neue', 'ls': 6}); sw = measure(P['sub'], o) + 50; tS = nz(P.get('tSub'), 1.3); ks = E.out5(prog(t, tS, tS + .5))
        gy = 34 if sq else 18; bh = 70 if sq else 62
        sx = x + w / 2 - sw * ks / 2
        ctx.fillStyle = C['white']; ctx.fillRect(sx, y + h + gy, sw * ks, bh)
        ctx.save(); ctx.beginPath(); ctx.rect(sx, y + h + gy, sw * ks, bh); ctx.clip(); txtMid(P['sub'], sx + sw / 2, y + h + gy + bh / 2, {**o, 'color': C['black']}); ctx.restore()

def B_tabela(t, dur):
    # tabela comparando dois times no modelo Placar (feita no vídeo Grêmio x Mirassol): título centralizado no alto,
    # nomes dos times nas colunas e uma linha por critério entrando com a fala (rowT).
    # cada linha: [rótulo, valor esquerda, valor direita, destaque, tamanho do valor]; destaque 'win' = linha branca com ✓;
    # a linha anterior escurece quando a próxima entra (dim: False desliga); tamanho do valor opcional (padrão 70)
    # params: title, l, r, rows, rowT, w (padrão 920), titleCenter (padrão True); usar com overlay: true
    rows = P['rows']; rT = P['rowT']; w = P.get('w') or 920; rh = 84; hh = 70; ch = 64
    hgt = ch + len(rows) * rh + 20; x = 90; y = H - 90 - hgt
    k = E.out5(prog(t, 0, .45))
    ctx.save(); ctx.beginPath(); ctx.rect(x - 14, y - hh - 18, (w + 28) * k, hgt + hh + 32); ctx.clip()
    ctx.fillStyle = ctx.createPattern(woodB); ctx.fillRect(x - 14, y - hh - 18, w + 28, hh + 14); ctx.fillRect(x - 14, y - 14, w + 28, hgt + 28)
    oT = fit(P['title'], w - 60, {'size': 46, 'font': 'Bebas Neue', 'ls': 8}); tw = jround(min(w, measure(P['title'], oT) + 60))
    tx = jround(x + (w - tw) / 2) if P.get('titleCenter', True) else x
    ctx.fillStyle = C['white']; ctx.fillRect(tx, y - hh - 4, tw, hh); txtMid(P['title'], tx + tw / 2, y - hh - 4 + hh / 2, {**oT, 'color': C['black']})
    ctx.fillStyle = C['black']; ctx.fillRect(x, y, w, hgt); _dots(x, y, w, hgt, 10)
    cL, cR, cM = x + 140, x + w - 140, x + w / 2
    oc = {'size': 44, 'font': 'Bebas Neue', 'ls': 6, 'color': C['offwhite']}
    txtMid(P.get('l', ''), cL, y + ch / 2 + 6, {**oc, 'align': 'center'}); txtMid(P.get('r', ''), cR, y + ch / 2 + 6, {**oc, 'align': 'center'})
    ctx.fillStyle = 'rgba(246,242,234,.25)'; ctx.fillRect(x + 30, y + ch, w - 60, 2)
    for i, r in enumerate(rows):
        lab, a, b = r[0], r[1], r[2]; hl = r[3] if len(r) > 3 else None
        t0 = rT[i]; kr = E.out5(prog(t, t0, t0 + .4))
        if kr <= 0: continue
        ry = y + ch + 10 + i * rh; cy = ry + rh / 2
        nxt = rT[i + 1] if i + 1 < len(rT) else 1e9
        dim = .55 if (hl is None and t > nxt + .3 and P.get('dim', True)) else 1
        ctx.save(); ctx.globalAlpha = kr * dim
        if hl == 'win':
            ctx.fillStyle = C['white']; ctx.fillRect(x + 24, ry + 6, w - 48, rh - 12)
            col = C['black']
        else: col = C['white']
        oL = fit(lab, w - 540, {'size': 50, 'font': 'Bebas Neue', 'ls': 5})
        txtMid(lab, cM, cy, {**oL, 'align': 'center', 'color': C['black'] if hl == 'win' else C['offwhite']})
        ov = fit(str(a) if len(str(a)) >= len(str(b)) else str(b), 230, {'size': (r[4] if len(r) > 4 else 70)})
        txtMid(str(a), cL, cy, {**ov, 'align': 'center', 'color': col}); txtMid(str(b), cR, cy, {**ov, 'align': 'center', 'color': col})
        ctx.restore()
        if hl == 'win': mark('ok', x + 52, cy, 40, E.out(prog(t, t0 + .4, t0 + .8)), C['black'], 8)
    ctx.restore()
def A_topo(t, dur):
    # faixa preta com texto centralizado no alto da tela ("NO MESMO HORÁRIO"); size, y; overlay: true
    o = fit(P['text'], W - 400, {'size': P.get('size') or 64, 'font': 'Bebas Neue', 'ls': 8}); tw = measure(P['text'], o) + 80; bh = 96; y = P.get('y') or 70
    k = E.out5(prog(t, .05, .5)) * (1 - E.inOut(prog(t, dur - .35, dur)))
    if k <= 0: return
    x = W / 2 - tw * k / 2
    ctx.fillStyle = C['black']; ctx.fillRect(x, y, tw * k, bh); ctx.fillStyle = C['brownLight']; ctx.fillRect(x, y + bh - 8, tw * k, 8)
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, tw * k, bh); ctx.clip(); txtMid(P['text'], W / 2, y + bh / 2 - 3, {**o, 'align': 'center', 'color': C['white']}); ctx.restore()
def A_interroga(t, dur):
    # ponto de interrogação gigante: entra grande no meio e vai diminuindo até sumir
    ki = E.out5(prog(t, 0, .35)); ks = prog(t, .45, dur)
    sc = lerp(1.25, 1, ki) * (1 - E.inOut(ks)); al = clamp(ki * 2) * (1 - clamp((ks - .85) / .15))
    if sc <= .01 or al <= 0: return
    o = {'size': 820}; hc = asc('?', o)
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(sc, sc); ctx.globalAlpha = al
    txt('?', 0, hc / 2, {**o, 'align': 'center', 'color': C['white'], 'shadow': 'rgba(0,0,0,.75)', 'blur': 40, 'sy': 0}); ctx.restore()
def B_cta(t, dur):
    frameB(t)
    txt(P['q1'], W / 2, 230, {**fit(P['q1'], W - 300, {'size': 70}), 'align': 'center', 'alpha': E.out(prog(t, .2, .6))})
    txt(P['q2'], W / 2, 320, {**fit(P['q2'], W - 300, {'size': 70}), 'align': 'center', 'alpha': E.out(prog(t, .5, .9))})
    pick = P.get('tPulse') or 2.6; opts = P.get('opts') or ['QUEBROU', 'ESPERTO']
    for i, (s, x) in enumerate([[opts[0], 520], [opts[1], 1400]]):
        k = prog(t, .9 + i * .4, 1.3 + i * .4); panel(x - 380, 430, 760, 330, k)
        oo = fit(s, 620, {'size': 190})
        if k > 0: txt(s, x, jround(595 + asc('H', oo) / 2), {**oo, 'align': 'center', 'alpha': E.out(prog(t, 1 + i * .4, 1.4 + i * .4)), 'shadow': 'rgba(255,240,220,.55)', 'blur': 20, 'sy': 0})
        pulse = .5 + .5 * math.sin((t - pick - i * .6) * 9) if t > pick + i * .6 else 0
        if pulse: ctx.strokeStyle = f'rgba(246,242,234,{pulse})'; ctx.lineWidth = 6; rrect(x - 395, 415, 790, 360, 20); ctx.stroke()
    kx = E.out(prog(t, 1.6, 1.9))
    if kx > 0: txtMid('X', W / 2, 595, {'size': 150, 'alpha': kx, 'shadow': 'rgba(255,240,220,.55)', 'blur': 20, 'sy': 0})
    ticker(P.get('ticker') or 'COMENTA AÍ: QUEBROU OU ESPERTO   •   ', t, P.get('tTicker') or 1.8, 870)
    flashOut(t, dur)

TYPES = {k: v for k, v in list(globals().items()) if k.startswith(('A_', 'B_')) and callable(v)}

# ---------- motor ----------
MAIN = None
def setup(params):
    global P, OV, woodA, woodB, ctx, MAIN, GRAIN, dotC
    P = params; OV = bool(P.get('overlay'))
    MAIN = Image(W, H); ctx = MAIN.ctx
    woodA = makeWood(W + 300, H + 300, P.get('seed') or 11); woodB = makeWood(W, 260, 5)
    GRAIN = makeGrain(); dotC = Image(1200, 480)
def frame(t):
    st, fn = P['type'].split('.'); dur = P.get('dur') or 5
    MAIN.clear(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'
    TYPES[f'{st}_{fn}'](t, dur)
    ctx.setTransform(1, 0, 0, 1, 0, 0)
    out = MAIN.rgba()
    if OV:   # boot(): sobrepostos entram e saem com fade de 0,35 s (destination-in)
        a = min(clamp(t / .35), clamp((dur - t) / .35))
        if a < 1: out[..., 3] = np.round(out[..., 3].astype(np.float32) * a).astype(np.uint8)
    return out
def _work(t): return frame(t).tobytes()

def render(params, out, fps=30, stills=None, procs=4):
    setup(params)
    if stills:
        from PIL import Image as PImg
        for t in stills: PImg.fromarray(frame(t), 'RGBA').save(out.replace('.png', '') + f'_{t:.2f}.png')
        return
    dur = P.get('dur') or 5; n = jround(dur * fps); alpha = out.endswith('.mov')
    enc = ['-c:v', 'png', '-pix_fmt', 'rgba'] if alpha else ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'medium']
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-framerate', str(fps), '-i', '-', *enc, '-r', str(fps), out], stdin=subprocess.PIPE)
    import multiprocessing as mp
    with mp.get_context('fork').Pool(procs) as pool:
        for b in pool.imap(_work, [i / fps for i in range(n)], chunksize=2): ff.stdin.write(b)
    ff.stdin.close(); ff.wait()
    print('done', out, n, 'frames')

if __name__ == '__main__':
    params = json.loads(sys.argv[1]); out = sys.argv[2]
    stills = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    render(params, out, stills=stills)
