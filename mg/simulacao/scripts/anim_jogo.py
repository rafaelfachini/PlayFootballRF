# Simulações de jogo com bola rolando (vista de cima, gramado, câmera perto), no estilo das animações dos pênaltis.
# Feito no vídeo Grêmio x Mirassol e deixado genérico: os times, as cores e os tempos vêm de quem usa.
# ⚠️ O motor de desenho em Python (motor/) só deve ser usado se o Rafa pedir. Regras: REGRAS_SIMULACAO.md.
#
# O que tem aqui:
#   - Sim: atores (jogadores, goleiro, juiz) com posições por tempo, câmera com chaves suaves, passes (a bola fica no pé
#     de quem recebe), chute com a rede balançando e o goleiro caindo, anéis e rótulos presos a um jogador, "congelar"
#     (tudo para e só o relógio anda), riscos dos passes, rótulo "E SE…" no canto e placar do canal com o relógio do jogo.
#   - card_no_campo: põe um card do motor (B.mini, B.checklist…) por cima da simulação, alinhado ao placar.
#   - Campos: vários jogos lado a lado com o relógio sincronizado ("todos os jogos no mesmo horário").
#
#   python3 anim_jogo.py exemplo saida.mp4           (1920x1080, 30 fps)
#   python3 anim_jogo.py exemplo quadro.png 2,6      (só os quadros nesses tempos)
#   python3 anim_jogo.py campos saida.mp4
import sys, os, math, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_gramado as ag
from anim_gramado import CX, GL, SPOT, NET_D, W, H, FPS
from anim_etapa4 import Actor
import cards
from cards import C, E, prog, clamp, lerp, jround, txtMid, fit, measure

# cores dos dois times: camisa, número e camisa do goleiro. Trocar com times(...) antes de montar as cenas.
TIMES = {'casa': dict(shirt='#1c63c4', num='#f6f2ea', gk='#2b2b2b'),
         'fora': dict(shirt='#f2c214', num='#16612e', gk='#1d5a33')}
def times(casa=None, fora=None):
    if casa: TIMES['casa'].update(casa)
    if fora: TIMES['fora'].update(fora)

def draw_player(g, x, y, a, t, ang, sway=0, dive=0, dside=1):
    al = a.alpha(t)
    if al <= 0: return
    kind = a.kind; tm = TIMES[a.side]
    if kind == 'ref': shirt, numc = C['black'], C['white']
    elif kind == 'gk': shirt, numc = tm['gk'], C['white']
    else: shirt, numc = tm['shirt'], tm['num']
    g.save(); g.globalAlpha = al
    g.save(); g.translate(x, y); rot = ang + math.pi / 2 + sway
    if dive: rot = dside * (math.pi / 2) * E.out(dive) * .85
    g.translate(dside * 26 * E.out(dive), -3 * dive); g.rotate(rot); st = 1 + .5 * E.out(dive)
    g.fillStyle = 'rgba(0,0,0,.33)'; g.beginPath(); g.ellipse(3, 6, 16, 11 * st, 0, 0, 2 * math.pi); g.fill()
    for sd in (-1, 1):
        ax, ay = sd * (15 - 9 * dive), 4 - 18 * dive
        g.fillStyle = shirt; g.beginPath(); g.arc(sd * 13, 3, 4.6, 0, 2 * math.pi); g.fill()
        g.strokeStyle = 'rgba(10,9,8,.35)' if shirt != C['black'] else 'rgba(246,242,234,.3)'; g.lineWidth = .8; g.stroke()
        g.fillStyle = C['offwhite'] if kind == 'gk' else a.skin
        g.beginPath(); g.arc(ax, ay + 3, 3 if kind == 'gk' else 2.4, 0, 2 * math.pi); g.fill()
    g.fillStyle = shirt; g.beginPath(); g.ellipse(0, 3, 15, 9.5 * st, 0, 0, 2 * math.pi); g.fill()
    g.strokeStyle = 'rgba(10,9,8,.45)' if shirt != C['black'] else 'rgba(246,242,234,.35)'; g.lineWidth = 1; g.stroke()
    g.fillStyle = a.skin; g.beginPath(); g.arc(0, -3, 6.2, 0, 2 * math.pi); g.fill()
    g.fillStyle = a.hair; g.beginPath(); g.ellipse(0, -1.8, 5.6, 4.6, 0, 0, 2 * math.pi); g.fill()
    g.restore()
    if kind != 'ref' and not dive and a.num: txtMid(str(a.num), x, y + 8, {'size': 9, 'color': numc, 'align': 'center'})
    g.restore()

def tagbox(g, lab, sx, sy, k, size=34, anchor='c'):
    """caixinha preta com borda branca e texto (rótulo de jogador, fonte, contagem)"""
    o = {'size': size, 'font': 'Bebas Neue', 'ls': 4}; w = jround(measure(lab, o) + 30); hh = jround(size * 1.42)
    bx = jround(sx - w / 2) if anchor == 'c' else jround(sx); by = jround(sy)
    g.save(); g.globalAlpha = k; g.fillStyle = 'rgba(10,9,8,.82)'; g.fillRect(bx, by, w, hh)
    g.strokeStyle = C['white']; g.lineWidth = 2; g.strokeRect(bx, by, w, hh)
    txtMid(lab, bx + w / 2, by + hh / 2, {**o, 'color': C['white']}); g.restore(); return w, hh

def label_tl(g, s_, k=1, y=70):
    """rótulo no canto de cima à esquerda ("E SE…", contadores)"""
    o = {'size': 34, 'font': 'Bebas Neue', 'ls': 4}; w = jround(measure(s_, o) + 44); x, h = 90, 56
    g.save(); g.globalAlpha = k; g.fillStyle = 'rgba(10,9,8,.72)'; g.fillRect(x, y, w, h)
    g.strokeStyle = C['white']; g.lineWidth = 2.5; g.strokeRect(x, y, w, h)
    txtMid(s_, x + w / 2, y + h / 2, {**o, 'color': C['white']}); g.restore()

def clock_str(sec): sec = int(sec); return f'{sec // 60:02d}:{sec % 60:02d}'

class Sim:
    """uma cena de T0 a T1 (segundos da narração). Campo de anim_gramado: gol em cima (GL), meio-campo por volta de y=1005."""
    def __init__(s, T0, T1):
        s.T0, s.T1 = T0, T1; s.actors = []; s.cam = []; s.passes = []; s.holder0 = None
        s.pre = []; s.post = []; s.hud = []; s.tags = []; s.rings = []; s.score = None; s.esse = None; s.counter = None
        s.freeze = None; s.shots = []; s.dives = []
    def actor(s, side, num, x, y, kind='p'):
        """side 'casa' ou 'fora'; kind 'p' (jogador), 'gk' (goleiro) ou 'ref' (juiz)"""
        a = Actor('seu' if side == 'casa' else 'boca', num if isinstance(num, int) else 0, kind); a.side = side; a.num = num; a.kind = kind
        a.at(s.T0 - 5, x, y); s.actors.append(a); return a
    # câmera: chaves (t, cx, cy, zoom) com transição suave. Sem zoom exagerado: 1,4 a 2,5.
    def cam_key(s, t, cx, cy, z): s.cam.append((t, cx, cy, z)); return s
    def camera(s, t):
        ks = sorted(s.cam)
        if t <= ks[0][0]: return ks[0][1:]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t < b[0]:
                k = E.inOut(prog(t, a[0], b[0])); return tuple(lerp(a[i], b[i], k) for i in (1, 2, 3))
        return ks[-1][1:]
    # bola: passe de a para b (ator ou ponto) entre t0 e t0+dt; lob > 0 levanta a bola. Devolve o tempo em que chega.
    def pas(s, t0, dt, a, b, lob=0.0): s.passes.append((t0, t0 + dt, a, b, lob)); return t0 + dt
    def foot(s, a, t): x, y, _ = a.pos(t); return x, y + 13
    def ball(s, t):
        if s.freeze and s.freeze[0] <= t < s.freeze[1]: t = s.freeze[0]
        hold = s.holder0
        for (t0, t1, a, b, lob) in sorted(s.passes, key=lambda p: p[0]):
            if t < t0: break
            if t < t1:
                ax, ay = s.foot(a, t0) if isinstance(a, Actor) else a
                bx, by = s.foot(b, t1) if isinstance(b, Actor) else b
                k = prog(t, t0, t1); kk = E.out(k) if not lob else k
                return lerp(ax, bx, kk), lerp(ay, by, kk), (math.sin(math.pi * k) * lob)
            hold = b
        if hold is None: return None
        if isinstance(hold, Actor): x, y = s.foot(hold, t); return x, y, 0
        return hold[0], hold[1], 0
    def chute(s, t0, dt, a, lado=1, gk=None):
        """chute no gol de cima (lado 1 = direita, -1 = esquerda): a rede balança e o goleiro cai para o outro lado"""
        tg = s.pas(t0, dt, a, (CX + lado * 48, GL - NET_D * .55)); s.shots.append((tg, lado))
        if gk: s.dives.append((t0 + .05, tg, gk, -lado))
        return tg
    def apos(s, a, t):
        if s.freeze and s.freeze[0] <= t < s.freeze[1]: t = s.freeze[0]
        return a.pos(t)
    def frame(s, t):
        g = cards.ctx; ag.MAIN.clear(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1
        cx, cy, z = s.camera(t)
        g.save(); g.translate(960, 540); g.scale(z, z); g.translate(-cx, -cy)
        g.save(); g.scale(1 / ag.SS, 1 / ag.SS); g.drawImage(ag.BG, 0, 0); g.restore()
        g.save(); g.globalAlpha = clamp(.5 + .5 * math.sin(t * 1.9)); g.scale(1 / ag.SS, 1 / ag.SS); g.drawImage(ag.CROWD, 0, 0); g.restore()
        bulge = None
        for (tg, side) in s.shots:
            if tg <= t < tg + 1.4: bulge = (CX + side * 48, GL - NET_D * .55, math.exp(-(t - tg) * 3.2) * abs(math.cos((t - tg) * 9)))
        ag.draw_net(g, bulge)
        for f in s.pre: f(g, t)
        b = s.ball(t)
        if b and b[2] <= .3: ag.draw_ball(g, b[0], b[1], b[2])
        items = []
        for a in s.actors:
            if a.alpha(t) <= 0: continue
            tt = s.freeze[0] if (s.freeze and s.freeze[0] <= t < s.freeze[1]) else t
            x, y, _ = a.pos(tt); hd, dist = a.moving(tt)
            if hd is not None: ang = hd
            elif getattr(a, 'face', None) is not None: ang = a.face
            elif b: ang = math.atan2(b[1] - y, b[0] - x)
            else: ang = -math.pi / 2
            sway = math.sin(dist / 6 + a.ph) * .14 if hd is not None else math.sin(tt * 2.3 + a.ph) * .05
            items.append((y, a, x, ang, sway))
        for y, a, x, ang, sway in sorted(items, key=lambda q: q[0]):
            dv, ds = 0, 1
            for (t0, t1, who, side) in s.dives:
                if who is a and t0 <= t < t1 + 1.2: dv = prog(t, t0, t1) * (1 - prog(t, t1 + .6, t1 + 1.2)); ds = side
            draw_player(g, x, y, a, t, ang, sway, dv, ds)
        if b and b[2] > .3: ag.draw_ball(g, b[0], b[1], b[2])
        for f in s.post: f(g, t)
        for (t0, t1, a) in s.rings:
            if t0 <= t < t1:
                x, y, _ = s.apos(a, t); k = E.out(prog(t, t0, t0 + .3)) * (1 - prog(t, t1 - .3, t1))
                g.save(); g.globalAlpha = k * (.65 + .35 * math.sin((t - t0) * 6)); g.strokeStyle = C['white']; g.lineWidth = 2.2
                g.beginPath(); g.arc(x, y + 2, 20 + 2 * math.sin((t - t0) * 6), 0, 2 * math.pi); g.stroke(); g.restore()
        g.restore()
        for (t0, t1, a, lab, dy) in s.tags:      # rótulos presos a um jogador ou a um ponto (em tela, não escalam)
            if t0 <= t < t1:
                x, y, _ = s.apos(a, t) if isinstance(a, Actor) else (a[0], a[1], 0)
                sx, sy = 960 + (x - cx) * z, 540 + (y - cy) * z
                k = E.out(prog(t, t0, t0 + .25)) * (1 - prog(t, t1 - .2, t1)); tagbox(g, lab, sx, sy + 34 + dy, k)
        for f in s.hud: f(g, t)
        if s.esse and s.esse[0] <= t: label_tl(g, 'E SE…', E.out(prog(t, s.esse[0], s.esse[0] + .3)))
        if s.counter: s.counter(g, t)
        if s.score: score_hud(g, t, s.score)
        return ag.MAIN.rgba()[..., :3]
    def finalize(s):
        for a in s.actors: a.keys.sort(key=lambda k: k[0]); a.akeys.sort(key=lambda k: k[0])

# ---------------------------------------------------------------------------------------------------------------
def score_hud(g, t, S):
    """placar do canal (o mesmo das animações dos pênaltis) com o relógio do jogo no título.
    S = dict(h='CASA', a='FORA', h0=0, a0=0, goals=[(t, 'h'|'a')], clock=f(t)->segundos, pre='BRASILEIRÃO • 2ºT ',
             alpha=f(t), center=False). center=True põe o placar no meio da tela (quando um card ocupa o canto)."""
    al = S.get('alpha', lambda t: 1)(t)
    if al <= 0: return
    hs = sum(1 for (tg, w) in S['goals'] if w == 'h' and tg <= t) + S.get('h0', 0)
    as_ = sum(1 for (tg, w) in S['goals'] if w == 'a' and tg <= t) + S.get('a0', 0)
    ch = {'seu': max([tg for (tg, w) in S['goals'] if w == 'h' and tg <= t] or [-9]), 'boca': max([tg for (tg, w) in S['goals'] if w == 'a' and tg <= t] or [-9])}
    sec = S['clock'](t); pre = S.get('pre', 'BRASILEIRÃO • 2ºT ')
    ag.PANEL = {'title': pre + '00:00', 'h': S['h'], 'a': S['a']}
    g.save(); g.globalAlpha = al
    if S.get('center'):
        from anim_gramado import _ink
        oN = {'size': min(fit(S['h'], 285, {'size': 62})['size'], fit(S['a'], 285, {'size': 62})['size'])}
        nh = _ink(S['h'], oN); na = _ink(S['a'], oN); dh = _ink(str(hs), {'size': 96}); da = _ink(str(as_), {'size': 96})
        cH = nh['r'] + 56 + dh['W'] / 2 - dh['l']; cA = cH + 190
        xA = cA - da['W'] / 2 + da['r'] + 56 - na['l']
        pw = max(xA + na['r'] - nh['l'] + 88, min(measure(pre + '00:00', {'size': 46, 'font': 'Bebas Neue', 'ls': 8}) + 60, 1000))
        g.translate(jround((W - pw) / 2 - 90), 0)
    # desenha o placar com o título-modelo (largura fixa) e troca só os dígitos do relógio, cada um numa casa fixa (não treme)
    ag.score_panel(g, t, {'seu': hs, 'boca': as_}, ch)
    oT = {'size': 46, 'font': 'Bebas Neue', 'ls': 8}; full = pre + '00:00'
    ph = 150; x = 90; y = H - 90 - ph; th = 70
    tw = jround(min(measure(full, oT) + 60, 1000))
    x0 = x + tw / 2 - measure(full, oT) / 2; xc = jround(x0 + measure(pre, oT))
    g.fillStyle = C['white']; g.fillRect(xc - 2, y - th - 4 + 6, jround(measure('00:00', oT)) + 8, th - 12)
    cw = measure('0', oT); xx = xc
    for ch_ in clock_str(sec):
        wch = cw if ch_ != ':' else measure(':', oT)
        txtMid(ch_, jround(xx + (wch - 8) / 2), y - th - 4 + th / 2, {**oT, 'ls': 0, 'color': C['black'], 'align': 'center'}); xx += wch
    g.restore()

def relogio(c0, ancoras):
    """relógio do jogo: c0 = segundos no início; ancoras = [(t, segundos_do_jogo, 'linear'|'para'|'acelera'), ...].
    'para' segura o relógio até a próxima âncora; 'acelera' faz o relógio correr até o valor da próxima âncora."""
    def f(t):
        if t < ancoras[0][0]: return c0 - (ancoras[0][0] - t) if ancoras[0][2] != 'para' else c0
        for (ta, ca, modo), (tb, cb, _) in zip(ancoras, ancoras[1:]):
            if ta <= t < tb:
                if modo == 'para': return ca
                if modo == 'acelera': return lerp(ca, cb, E.inOut(prog(t, ta, tb)))
                return ca + (t - ta)
        ta, ca, modo = ancoras[-1]; return ca if modo == 'para' else ca + (t - ta)
    return f

def riscos_dos_passes(s, t_ini, cor='rgba(242,194,20,.55)', largura=2.2):
    """cada passe depois de t_ini deixa um risco na cor do time: muitos passes viram um emaranhado (posse sem fim)"""
    def f(g, t):
        if t < t_ini - .2: return
        g.save(); g.lineCap = 'round'; g.strokeStyle = cor; g.lineWidth = largura
        for (t0, t1, a, b, lob) in s.passes:
            if t0 < t_ini - .2 or t0 > t: continue
            ax, ay = s.foot(a, t0) if isinstance(a, Actor) else a; bx, by = s.foot(b, t1) if isinstance(b, Actor) else b
            k = clamp(prog(t, t0, t1)); g.beginPath(); g.moveTo(ax, ay); g.lineTo(lerp(ax, bx, k), lerp(ay, by, k)); g.stroke()
        g.restore()
    s.pre.append(f)

def contador_de_passes(s, texto, t_ini, side, alvo=None, t_alvo=None, fonte=None):
    """rótulo no canto: "<texto>: N", contando os passes do time desde t_ini; com alvo, acelera até o número real em t_alvo
    (a simulação não precisa ter centenas de passes desenhados); fonte aparece embaixo quando o número chega."""
    def f(g, t):
        if t < t_ini - .3: return
        n = sum(1 for p in s.passes if isinstance(p[2], Actor) and p[2].side == side and p[1] <= t and p[0] >= t_ini - .1)
        if alvo and t_alvo: n = min(alvo, jround(lerp(n, alvo, E.inOut(prog(t, t_ini, t_alvo)))))
        label_tl(g, f'{texto}: {n}', E.out(prog(t, t_ini - .3, t_ini)))
        if fonte and t_alvo and t >= t_alvo: tagbox(g, fonte, 92, 136, E.out(prog(t, t_alvo, t_alvo + .3)), 30, 'l')
    s.counter = f

def toque_de_lado(s, t0, t1, seq, gap=1.15, dur=.6):
    """posse sem objetivo: a bola roda entre os jogadores de seq (em ordem, repetindo) de t0 a t1"""
    holder = s.holder0 or seq[0]; s.holder0 = s.holder0 or holder; t = t0; i = 0
    while t < t1 and i < len(seq) * 40:
        nxt = seq[i % len(seq)]
        if nxt is not holder: s.pas(t, dur, holder, nxt); holder = nxt; t += gap
        i += 1
    return holder

def card_no_campo(s, t0, params, dur=9, dx=0, dy=0):
    """card do motor por cima da simulação a partir de t0 (narração). Mini: alinhado à base do placar e menor
    (ex.: dict(type='B.mini', w=600, h=250, scale=.76, y=740)); checklist: suba com dy=-270 para ficar acima do placar."""
    def f(g, t):
        if t < t0: return
        cards.P = dict(params, overlay=True); cards.OV = True
        g.save(); g.translate(dx, dy); getattr(cards, params['type'].replace('.', '_'))(t - t0, dur); g.restore()
    s.hud.append(f)

# ---------- vários campos com o relógio sincronizado ----------
class Campos:
    """jogos no mesmo horário: começa com `inicio` campos grandes e, em t_abre, abre o quadro com todos (`total`, em 2 linhas).
    nomes = {índice: 'TIME X TIME'}; destaque = índice do jogo principal (camisas nas cores de TIMES, borda branca).
    min_por_seg: quantos segundos a narração leva para 1 minuto de jogo."""
    def __init__(s, T0, T1, t_abre, total=10, inicio=2, nomes=None, destaque=0, min_por_seg=.25):
        s.T0, s.T1, s.t_abre, s.total, s.inicio = T0, T1, t_abre, total, inicio
        s.nomes = nomes or {}; s.destaque = destaque; s.mps = min_por_seg; s.hud = []
    def finalize(s): pass
    def frame(s, t):
        g = cards.ctx; ag.MAIN.clear(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1
        g.save(); g.scale(1 / ag.SS, 1 / ag.SS); g.drawImage(ag.BG, 0, 0); g.restore()
        g.fillStyle = 'rgba(20,12,7,.82)'; g.fillRect(0, 0, W, H)
        k = E.inOut(prog(t, s.t_abre, s.t_abre + 1.4)); mins = int(clamp((t - s.T0) / s.mps, 0, 90))
        bw, bh = 760, 430; big = [(W / 2 + (i - (s.inicio - 1) / 2) * 880, 470) for i in range(s.inicio)]
        cols = math.ceil(s.total / 2); sw, sh = 320, 180
        small = [(W / 2 + ((i % cols) - (cols - 1) / 2) * 355, 330 + 400 * (i // cols)) for i in range(s.total)]
        for i in range(s.total):
            x0, y0 = big[i] if i < s.inicio else (W / 2 + (i - 5.5) * 900, 470)
            x1, y1 = small[i]; x = lerp(x0, x1, k); y = lerp(y0, y1, k); w = lerp(bw, sw, k); h = lerp(bh, sh, k)
            if i >= s.inicio and k <= 0: continue
            lab = s.nomes.get(i, '') if k >= .5 else (f'JOGO {i + 1}' if i < s.inicio else '')
            a = 1 if i < s.inicio else E.out(prog(t, s.t_abre + .4 + i * .08, s.t_abre + .9 + i * .08))
            campinho(g, x, y, w, h, t, i, i == s.destaque and k > .5, lab, mins, a)
        s.small, s.sw, s.sh = small, sw, sh
        for f in s.hud: f(g, t)
        return ag.MAIN.rgba()[..., :3]
    def ao_vivo(s, t_ini, de=(2, 4, 7, 9), texto='NO BANCO: AO VIVO'):
        """linhas tracejadas dos outros jogos até o jogo principal: o resultado chega ao banco na hora"""
        def f(g, t):
            if t < t_ini - .2: return
            gx, gy = s.small[s.destaque][0] + s.sw / 2 + 6, s.small[s.destaque][1]
            for j in de:
                ox, oy = s.small[j]; kk = E.inOut(prog(t, t_ini - .2 + j * .06, t_ini + .8 + j * .06))
                g.save(); g.strokeStyle = 'rgba(246,242,234,.9)'; g.lineWidth = 4; g.setLineDash([12, 10]); g.lineDashOffset = -t * 60
                g.beginPath(); g.moveTo(ox, oy); g.lineTo(lerp(ox, gx, kk), lerp(oy, gy, kk)); g.stroke(); g.setLineDash([]); g.restore()
            tagbox(g, texto, s.small[s.destaque][0] - s.sw / 2, s.small[s.destaque][1] + s.sh / 2 + 16, E.out(prog(t, t_ini + .6, t_ini + .9)), 34, 'l')
        s.hud.append(f)

def campinho(g, cx, cy, w, h, t, seed, hl, lab, mins, a=1):
    """campo pequeno visto de cima, com bolinhas se mexendo e o relógio do jogo; hl = jogo principal (cores dos times)"""
    if a <= 0: return
    g.save(); g.globalAlpha = a; x, y = cx - w / 2, cy - h / 2
    g.fillStyle = g.createPattern(cards.woodB); g.fillRect(x - 10, y - 10, w + 20, h + 20)
    for i in range(10):
        g.fillStyle = '#2e5c2c' if i % 2 else '#366832'; g.fillRect(x + i * w / 10, y, w / 10 + 1, h)
    g.strokeStyle = 'rgba(246,242,234,.9)'; g.lineWidth = max(1.5, w / 260)
    g.strokeRect(x + w * .03, y + h * .05, w * .94, h * .9); g.beginPath(); g.moveTo(cx, y + h * .05); g.lineTo(cx, y + h * .95); g.stroke()
    g.beginPath(); g.arc(cx, cy, h * .16, 0, 2 * math.pi); g.stroke()
    for sd in (-1, 1): g.strokeRect(cx + sd * w * .47 - (w * .14 if sd > 0 else 0), cy - h * .25, w * .14, h * .5)
    r = np.random.default_rng(seed)
    cols = (TIMES['casa']['shirt'], TIMES['fora']['shirt']) if hl else (C['white'], C['brownMid'])
    for j in range(22):
        px = x + w * (.1 + .8 * r.random()) + math.sin(t * 1.3 + j) * w * .01; py = y + h * (.15 + .7 * r.random()) + math.cos(t * 1.1 + j) * h * .01
        g.fillStyle = cols[j % 2]; g.beginPath(); g.arc(px, py, max(3, w / 110), 0, 2 * math.pi); g.fill()
    if hl: g.strokeStyle = C['white']; g.lineWidth = 5; g.strokeRect(x - 10, y - 10, w + 20, h + 20)
    g.restore()
    o = {'size': max(30, min(46, w / 16)), 'font': 'Bebas Neue', 'ls': 4}
    clk = f"{mins:02d}'"; cw = jround(measure("00'", o) + 30); ch = jround(o['size'] * 1.4)
    g.save(); g.globalAlpha = a
    if lab:
        lw = jround(measure(lab, o) + 30); g.fillStyle = C['white']; g.fillRect(jround(cx - (lw + cw) / 2), jround(y - 10 - ch), lw, ch)
        txtMid(lab, jround(cx - (lw + cw) / 2 + lw / 2), jround(y - 10 - ch / 2), {**o, 'color': C['black']}); bx = jround(cx - (lw + cw) / 2 + lw)
    else: bx = jround(cx - cw / 2)
    g.fillStyle = C['black']; g.fillRect(bx, jround(y - 10 - ch), cw, ch); txtMid(clk, bx + cw / 2, jround(y - 10 - ch / 2), {**o, 'color': C['white']})
    g.restore()

# ---------- exemplos (times genéricos) ----------
MID = 1005
SC = {}
def scene(f): SC[f.__name__] = f; return f

@scene
def exemplo():
    """posse sem fim: o time de fora toca na defesa, o de casa recua; riscos, contador, último toque marcado, congela no fim"""
    s = Sim(0, 9)
    gk = s.actor('fora', 1, CX, GL + 60, 'gk')
    M = {n: s.actor('fora', n, x, y) for n, x, y in ((2, CX - 430, GL + 470), (3, CX - 170, GL + 330), (4, CX + 160, GL + 335), (6, CX + 440, GL + 480), (5, CX - 60, GL + 560))}
    G = [s.actor('casa', n, CX + dx, MID - 70 - (i % 3) * 45) for i, (n, dx) in enumerate(((9, -60), (11, 300), (10, -330), (7, 120)))]
    s.holder0 = M[4]
    toque_de_lado(s, .4, 7, [M[3], M[2], M[3], gk, M[4], M[6], M[4], M[5]], gap=.9)
    riscos_dos_passes(s, .4)
    contador_de_passes(s, 'PASSES', .4, 'fora', alvo=419, t_alvo=6.5, fonte='SEGUNDO A FONTE')
    s.tags.append((1, 4, G[0], 'SEM PRESSÃO', 0)); s.rings.append((1, 4, G[0]))
    s.freeze = (7.2, 99)      # "não fazer nada": tudo para, só o relógio anda
    s.score = dict(h='CASA', a='FORA', h0=1, goals=[], clock=relogio(22 * 60 + 16, [(0, 22 * 60 + 16, 'linear'), (1, 23 * 60, 'acelera'), (6.5, 50 * 60, 'linear')]))
    s.cam_key(0, CX, GL + 520, 1.6).cam_key(9, CX, GL + 500, 1.8)
    return s

@scene
def campos():
    """todos os jogos no mesmo horário: 2 campos grandes que viram 10, e os resultados chegando ao banco"""
    c = Campos(0, 8, t_abre=2.5, nomes={0: 'CASA X FORA', 2: 'TIME C X TIME D', 4: 'TIME E X TIME F'})
    c.ao_vivo(5)
    return c

# ---------- render ----------
CUR = None
def _work(t): return np.ascontiguousarray(CUR.frame(t)).tobytes()
def render(s, out, stills=None):
    global CUR
    s.finalize(); ag.setup(); CUR = s
    if stills:
        from PIL import Image as PImg
        for t in stills: PImg.fromarray(s.frame(t)).save(out.replace('.png', '') + f'_{t:.2f}.png')
        return
    n = jround((s.T1 - s.T0) * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium', out], stdin=subprocess.PIPE)
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as pool:
        for b in pool.imap(_work, [s.T0 + i / FPS for i in range(n)], chunksize=2): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print('pronto', out, n, flush=True)

if __name__ == '__main__':
    s = SC[sys.argv[1]](); stills = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    render(s, sys.argv[2], stills)
