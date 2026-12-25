# Cenas animadas novas da prévia 4 (correções da revisão da prévia 3), nos tempos da narração 1,14x ANTES do corte das 2:35.
#   python3 anim_cenas2.py NOME saida.mp4         (renderiza)
#   python3 anim_cenas2.py NOME q.png t1,t2,...   (quadros soltos)
import sys, math
import numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim_lib import *
import anim_gramado as ag
from anim_gramado import TOUCH_L, TOUCH_R
from anim_cenas import BOCA_ORD, SEU_ORD, WIDE, spot_ball

FRANCA = {'title': 'COPA DA FRANÇA • PÊNALTIS', 'h': 'OBERNAI', 'a': 'WITTELSHEIM'}
GAME_CAM = (CX, 585, 1.2)


# ---------- painel do canal no topo (moldura de madeira, faixa branca, painel preto) ----------
def hud(title, states, t_in, t_out, big=84, y=44):
    """states: [(t, texto)] — o texto grande muda junto com a fala; a largura não muda; o painel preto abre com o 1º texto"""
    oT = {'size': 40, 'font': 'Bebas Neue', 'ls': 6}; oB = {'size': big}
    def f(g, t):
        if not (t_in <= t < t_out): return
        k = E.inOut(prog(t, t_in, t_in + .4)) * (1 - E.inOut(prog(t, t_out - .35, t_out)))
        if k <= 0: return
        txts = [s_ for _, s_ in states if s_]
        ob = oB
        for s_ in txts: ob = fit(s_, 1240, ob)
        w = jround(max([measure(title, oT) + 90] + [measure(s_, ob) + 130 for s_ in txts] + [560]))
        th, bh = 58, (jround(ob['size'] * 1.45) if txts else 0)
        x = jround(960 - w / 2)
        t1st = min([ts for ts, s_ in states if s_] or [1e9])
        ok = E.out(prog(t, t1st, t1st + .3)) if bh else 0
        g.save(); g.beginPath(); g.rect(960 - (w / 2 + 20) * k, y - 20, (w + 40) * k, th + 24 + (bh + 4) * ok); g.clip()
        g.fillStyle = g.createPattern(cards.woodB); g.fillRect(x - 14, y - 14, w + 28, th + (bh + 4 if bh else 0) + 28)
        if ok < 1: g.fillStyle = g.createPattern(cards.woodB); g.fillRect(x - 14, y - 14, w + 28, th + 28)
        g.fillStyle = C['white']; g.fillRect(x, y, w, th)
        txtMid(title, 960, y + th / 2, {**oT, 'color': C['black']})
        if ok > 0:
            by = y + th + 4; g.fillStyle = C['black']; g.fillRect(x, by, w, bh); cards._dots(x, by, w, bh, 10)
            cur = None; prev = None; tc = -9
            for (ts, s_) in states:
                if ts <= t: prev, cur, tc = cur, s_, ts
            kk = clamp((t - tc) / .22)
            if prev and kk < 1: txtMid(prev, 960, by + bh / 2, {**ob, 'color': C['white'], 'alpha': 1 - kk})
            if cur: txtMid(cur, 960, by + bh / 2, {**ob, 'color': C['white'], 'alpha': kk if prev is not None else 1})
        g.restore()
    return f


def dark(t0, t1, a0, a1):
    """escurece o estádio (no mundo, por baixo dos painéis), sem piscar"""
    def f(g, t):
        a = lerp(a0, a1, E.inOut(prog(t, t0, t1))) if t >= t0 else a0
        if a <= 0: return
        g.save(); g.fillStyle = f'rgba(6,5,4,{a:.3f})'; g.fillRect(-2000, -2000, 6000, 6000); g.restore()
    return f


# ---------- jogo rolando (vista do meio-campo de ataque) ----------
B_BASE = {2: (820, 330), 3: (990, 315), 4: (1190, 315), 6: (1360, 330), 5: (760, 520), 8: (960, 500), 10: (1220, 500), 11: (1430, 520), 7: (990, 740), 9: (1200, 740)}
S_BASE = {9: (1010, 380), 7: (1190, 380), 11: (700, 560), 10: (940, 590), 8: (1250, 590), 5: (1490, 560), 2: (820, 820), 3: (1000, 840), 4: (1180, 840), 6: (1370, 820)}


def game(s, t0, t1, seed, passes=None):
    r = np.random.default_rng(seed)
    P = {}
    for tm, base in (('boca', B_BASE), ('seu', S_BASE)):
        for n, p in base.items(): P[(tm, n)] = (s.actor(tm, n), p)
    # passes: quem está com a bola e quando
    seq = passes or [('seu', 3), ('seu', 10), ('seu', 11), ('boca', 5), ('boca', 8), ('seu', 8), ('seu', 9), ('seu', 7), ('boca', 4), ('seu', 10), ('seu', 5), ('seu', 9)]
    dt = (t1 - t0) / len(seq)
    way = []
    for i, key in enumerate(seq):
        a, p = P[key]; ts = t0 + i * dt
        w = (p[0] + r.normal(0, 22) - (60 if key[0] == 'seu' else -60) * .3, p[1] + r.normal(0, 18) - (40 if key[0] == 'seu' else -30))
        way.append((ts, key, w))
    def ball(t):
        if t <= way[0][0]: return way[0][2][0], way[0][2][1], 0
        for (ta, ka, wa), (tb, kb, wb) in zip(way, way[1:]):
            if ta <= t < tb:
                hold = ta + .35 * (tb - ta)
                if t < hold: return wa[0], wa[1], 0
                k = E.out(prog(t, hold, tb)); return lerp(wa[0], wb[0], k), lerp(wa[1], wb[1], k), math.sin(math.pi * k) * .25
        return way[-1][2][0], way[-1][2][1], 0
    for (tm, n), (a, p) in P.items():
        ph = r.uniform(0, 6)
        hk = [(ts, w) for ts, key, w in way if key == (tm, n)]
        tt = t0 - .6
        while tt <= t1 + .01:
            bx, by, _ = ball(tt)
            x = p[0] + (bx - CX) * .3 + 26 * math.sin(tt * .9 + ph); y = p[1] + (by - 560) * .22 + 18 * math.cos(tt * .7 + ph)
            near = [w for ts, w in hk if abs(ts - tt) < .45 * dt]
            if not near: a.at(tt, x, y)
            tt += .6
        for ts, w in hk: a.at(ts - .05, w[0] + 6, w[1] + 10).at(ts + .35 * dt, w[0] + 4, w[1] + 8)
    s.game_ball = ball; s.game_P = P
    return P


def ball_hook(s, t0, t1, ball, extra=None):
    def f(g, t):
        if t0 <= t < t1:
            x, y, h = ball(t); ag.draw_ball(g, x, y, h, 1)
        elif extra: extra(g, t)
    return f


# ================= cenas =================
def cena_abertura_jogo():
    # 0,0 a 11,0: final da Libertadores, jogo único, 90 minutos, empate, prorrogação, empate, pênaltis
    s = Scene(0.0, 11.0, (0, 0)); s.cam = [(0.0, *GAME_CAM)]
    P = game(s, 0.0, 9.7, 11)
    bk = s.actor('boca', 1, 'gk'); bk.at(-1, *GK_LINE).at(9.95, *GK_LINE).at(10.85, *CORNER['boca'])
    sk = s.actor('seu', 1, 'gk'); sk.at(-1, *GK_LINE); sk.akeys = [(0, 0), (10.5, 0), (10.85, 1)]
    s.keepers = {'seu': sk, 'boca': bk}
    ref = s.add_ref(CX + 180, 640)
    for i, tt in enumerate(np.arange(0, 9.7, .8)):
        bx, by, _ = s.game_ball(tt); ref.at(tt, bx + 130, by + 110)
    ref.at(9.75, *[s.game_ball(9.7)[0] + 130, s.game_ball(9.7)[1] + 110]).at(10.85, CX + 160, 410)
    # depois do apito, todo mundo sai pras fileiras do meio-campo (fora do quadro no fim)
    for (tm, n), (a, p) in P.items():
        i = (BOCA_ORD if tm == 'boca' else SEU_ORD).index(n)
        a.at(9.85, *a.pos(9.85)[:2]).at(10.85, *slot(tm, i, 10))
    for (tm, n), (a, p) in P.items():
        if tm == 'seu': s.rings.append((2.42, 4.0, a))
        else: s.rings.append((4.46, 5.95, a))
    bx, by, _ = s.game_ball(9.7)
    def b2(g, t):
        if 9.7 <= t:
            k = E.inOut(prog(t, 9.95, 10.55))
            ag.draw_ball(g, lerp(bx, SPOT[0], k), lerp(by, SPOT[1], k), 0, 1)
    s.pre.append(ball_hook(s, 0.0, 9.7, s.game_ball, b2))
    s.cam = [(0.0, CX, 520, 1.6)]
    for tt in np.arange(0.0, 9.0, 1.5):
        bx_, by_, _ = s.game_ball(tt + 1.5); s.cam_to(tt, tt + 1.5, clamp(bx_, 900, 1280), clamp(by_ + 40, 420, 640), 1.65)
    s.cam_to(9.9, 11.0, CX - 88, 268, 2.5)
    s.score_alpha = lambda t: prog(t, 9.95, 10.45)
    s.top = [hud('FINAL DA LIBERTADORES', [(0, None), (1.2, 'JOGO ÚNICO'), (2.42, 'SEU TIME'), (4.08, 'BOCA JUNIORS'), (6.0, '90 MINUTOS'),
                                            (7.18, 'EMPATE'), (8.02, 'PRORROGAÇÃO'), (8.98, 'EMPATE'), (9.9, 'PÊNALTIS')], 0.1, 10.95)]
    s.sfx = [(7.1, 'whistle'), (9.75, 'whistle')]
    return s


def cena_franca_teaser():
    # 49,56 a 57,52: a disputa de verdade na França: ninguém errou o último pênalti; o que acabou foi outra coisa
    s = Scene(49.56, 57.52, (0, 0)); s.show_label = False; s.panel = FRANCA
    s.add_keepers('seu'); ref = s.add_ref(CX + 160, 410)
    sides = [1, -1, -1, 1, 1, -1, 1, -1]
    for i in range(8):
        tm = 'boca' if i % 2 == 0 else 'seu'
        s.kick(tm, [9, 10, 7, 11][i // 2], 50.0 + .44 * i, sides[i], appear=.3)
    tt = 53.6; n = 4
    for i in range(11):
        s.kick('boca' if i % 2 == 0 else 'seu', [8, 9, 4, 5, 2, 3, 6, 7, 10, 11, 9][i], tt + .155 * i * 1.0, sides[i % 8], appear=.2, score=False)
    for j in range(11):
        n += 1; s.set_score(53.75 + .14 * j, n, n)
    s.auto_keepers()
    s.cam = [(49.56, CX - 85, 250, 2.3)]
    s.score_alpha = lambda t: prog(t, 51.6, 52.1)
    s.cam_to(55.5, 57.4, CX - 40, 330, 2.0)
    s.post.append(dark(55.45, 57.2, 0, .62))
    s.bubbles.append((56.25, 57.52, ref, '?'))
    s.top = [hud('COPA DA FRANÇA', [(0, None), (52.5, 'NUNCA TERMINOU')], 51.6, 57.52, big=78)]
    return s


def cena_placar_sobe():
    # 57,52 a 62,2: enquanto o placar sobe, aparece uma regra nova
    s = Scene(57.52, 62.2, (0, 0)); s.add_keepers('seu'); s.add_ref(CX + 160, 410)
    sides = [-1, 1, 1, -1, -1, 1, 1, -1]
    for i in range(8):
        tm = 'boca' if i % 2 == 0 else 'seu'
        s.kick(tm, (BOCA_ORD if tm == 'boca' else SEU_ORD)[i // 2], 57.85 + .5 * i, sides[i], appear=.32)
    s.auto_keepers()
    s.cam_to(57.52, 62.2, CX - 70, 290, 2.35)
    s.top = [hud('A CADA ETAPA', [(0, None), (61.48, 'UMA REGRA NOVA')], 61.3, 62.2, big=80)]
    return s


def cena_fim_jogo():
    # 78,18 a 84,0: pela regra, os pênaltis acontecem depois que o jogo termina
    s = Scene(78.18, 84.0, (0, 0)); s.cam = [(78.18, CX + 20, 600, 1.22)]; s.show_score = False
    P = game(s, 78.0, 82.7, 23, passes=[('seu', 2), ('seu', 8), ('boca', 10), ('boca', 7), ('seu', 4), ('seu', 11), ('seu', 9)])
    bk = s.actor('boca', 1, 'gk'); bk.at(-1, *GK_LINE)
    ref = s.add_ref(CX + 160, 640)
    for tt in np.arange(78.0, 82.7, .8):
        bx, by, _ = s.game_ball(tt); ref.at(tt, bx + 130, by + 110)
    bx, by, _ = s.game_ball(82.7)
    ref.at(82.75, bx + 130, by + 110)
    s.bubbles.append((82.75, 83.9, ref, '!'))
    # apito final: todos param e vão andando para o meio-campo
    for (tm, n), (a, p) in P.items():
        i = (BOCA_ORD if tm == 'boca' else SEU_ORD).index(n); x, y, _ = a.pos(82.75)
        a.at(82.8, x, y).at(83.3, x, y).at(85.0, *slot(tm, i, 10))
    def b2(g, t):
        if t >= 82.7: ag.draw_ball(g, bx, by, 0, 1)
    s.pre.append(ball_hook(s, 78.0, 82.7, s.game_ball, b2))
    s.cam_to(78.18, 84.0, CX, 560, 1.3)
    s.sfx = [(82.75, 'whistle')]
    return s


def cena_ordem_abba2():
    # 110,24 a 118,2: a mesma cena da ordem A-B-B-A, com a ordem no topo (o card de baixo tapava o batedor)
    s = Scene(110.24, 118.2, (0, 0)); s.add_keepers('seu'); s.add_ref(CX + 160, 410)
    seq = [('boca', 9, 111.0, 1, 'A'), ('seu', 10, 112.15, -1, 'B'), ('seu', 9, 113.3, 1, 'B'),
           ('boca', 10, 114.45, -1, 'A'), ('boca', 7, 115.6, 1, 'A'), ('seu', 7, 116.75, -1, 'B')]
    for tm, n, tc, sd, tg in seq: s.kick(tm, n, tc, sd, tag=tg, appear=.6)
    s.auto_keepers()
    s.cam = [(110.24, CX - 92, 232, 2.3)]
    oT = {'size': 40, 'font': 'Bebas Neue', 'ls': 6}; oL = {'size': 70}; oS = {'size': 38, 'font': 'Bebas Neue', 'ls': 6}
    def abba(g, t):
        t_in, t_out = 110.35, 118.2
        k = E.inOut(prog(t, t_in, t_in + .4))
        if k <= 0: return
        title = 'A ORDEM QUE A IFAB TESTOU'; w = 760; th = 58; bh = 128; sh_ = 58; x = 960 - w // 2; y = 44
        showsub = t >= 114.64; hh = th + 4 + bh + (sh_ + 4 if showsub else 0)
        g.save(); g.beginPath(); g.rect(960 - (w / 2 + 20) * k, 0, (w + 40) * k, 420); g.clip()
        g.fillStyle = g.createPattern(cards.woodB); g.fillRect(x - 14, y - 14, w + 28, hh + 28)
        g.fillStyle = C['white']; g.fillRect(x, y, w, th); txtMid(title, 960, y + th / 2, {**oT, 'color': C['black']})
        by = y + th + 4; g.fillStyle = C['black']; g.fillRect(x, by, w, bh); cards._dots(x, by, w, bh, 10)
        bw, gap = 96, 20; x0 = 960 - (6 * bw + 5 * gap) // 2
        for i, (tm, n, tc, sd, tg) in enumerate(seq):
            bx = x0 + i * (bw + gap); on = clamp((t - (tc - .6)) / .25)
            g.strokeStyle = C['white']; g.lineWidth = 3; g.strokeRect(bx, by + 16, bw, bh - 32)
            if on > 0:
                g.save(); g.globalAlpha = on; g.fillStyle = C['white']; g.fillRect(bx, by + 16, bw, bh - 32); g.restore()
            txtMid(tg, bx + bw / 2, by + bh / 2, {**oL, 'color': C['black'] if on > .5 else C['offwhite']})
        if showsub:
            sy = by + bh + 4; g.fillStyle = C['white']; g.fillRect(x, sy, w, sh_)
            txtMid('COMO NO TIE-BREAK DO TÊNIS', 960, sy + sh_ / 2, {**oS, 'color': C['black']})
        g.restore()
    s.top = [abba]
    return s


def cena_cinco_a_cinco():
    # 135,0 a 138,34: mas na nossa final, ninguém erra (o placar 5 a 5 entra por cima, no card)
    s = Scene(135.0, 138.34, (4, 4)); s.show_score = False; s.add_keepers('boca'); s.add_ref(CX + 160, 410)
    s.kick('boca', 11, 135.55, 1, appear=.5)
    s.kick('seu', 8, 136.75, -1, appear=.5)
    s.auto_keepers()
    s.cam_to(135.0, 138.34, CX - 80, 282, 2.45)
    return s


def cena_banco():
    # 176,9 a 182,06: reserva no banco? Não. Quem não entrou antes do apito, assiste
    s = Scene(176.9, 182.06, (10, 10)); s.show_score = False; s.cam = [(176.9, 1440, 640, 2.15)]
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    BX = TOUCH_R + 30
    def bench(g, t):
        g.save(); g.fillStyle = 'rgba(10,9,8,.85)'; g.fillRect(BX - 14, 610, 30, 170)
        g.strokeStyle = C['brownLight']; g.lineWidth = 2; g.strokeRect(BX - 14, 610, 30, 170); g.restore()
    s.pre.append(bench)
    res = []
    for j, n in enumerate([12, 13, 14, 15, 16]):
        a = s.actor('seu', n); a.at(-1, BX, 625 + 33 * j); a.face = math.pi; res.append(a)
    best = res[2]; p0 = (BX, 625 + 66)
    best.at(177.0, *p0).at(177.45, TOUCH_R - 18, p0[1]).at(178.6, TOUCH_R - 18, p0[1]).at(179.4, *p0)
    ref = s.add_ref(TOUCH_R - 150, 560); ref.at(177.2, TOUCH_R - 150, 560).at(177.75, TOUCH_R - 58, p0[1] - 20).at(179.4, TOUCH_R - 58, p0[1] - 20).at(180.6, TOUCH_R - 170, 575)
    ref.face = 0
    s.bubbles.append((177.62, 178.9, ref, 'X'))
    s.rings.append((178.65, 181.9, best))
    s.tags.append((178.7, 182.06, best, 'MELHOR BATEDOR'))
    s.top = [hud('RESERVA NO BANCO', [(0, None), (177.6, 'NÃO BATE')], 176.95, 182.06, big=80)]
    s.cam_to(176.9, 182.06, 1460, 650, 2.25)
    return s


def cena_sem_regra():
    # 239,74 a 247,78: sem a regra, o Boca (com 10) fecharia a volta antes e o melhor batedor deles voltaria
    s = Scene(239.74, 247.78, (0, 0)); s.show_score = False; s.cam = [(239.74, ROWC + 10, 500, 2.3)]
    bo = [n for n in BOCA_ORD if n != 5]
    R = s.rows({'boca': bo}, n=10); R.update({k: v for k, v in s.rows({'seu': SEU_ORD}, n=11).items()})
    bk = s.actor('boca', 1, 'gk'); bk.at(-1, *slot('boca', 9, 10)); sk = s.actor('seu', 1, 'gk'); sk.at(-1, *slot('seu', 10, 11))
    for n in SEU_ORD: s.check(R[('seu', n)], -1e9)
    for j, n in enumerate(bo): s.check(R[('boca', n)], 241.0 + .08 * j)
    s.check(bk, 241.0 + .08 * 9)
    a9 = R[('boca', 9)]; p = slot('boca', 0, 10)
    s.rings.append((243.06, 245.3, a9)); s.tags.append((243.06, 245.3, a9, 'MELHOR BATEDOR'))
    a9.at(244.0, *p).at(244.4, p[0], p[1] - 40).at(245.4, p[0] - 120, p[1] - 160)
    s.check(a9, 244.6, 0)
    s.rings.append((245.44, 247.78, sk)); s.tags.append((245.5, 247.78, sk, 'AINDA VAI BATER'))
    s.top = [hud('SEM ESSA REGRA', [(0, None), (241.3, 'O BOCA FECHA A VOLTA ANTES')], 239.8, 247.78, big=70)]
    s.cam_to(239.74, 247.78, ROWC + 10, 490, 2.2)
    return s


def cena_cartoes_zerados():
    # 247,78 a 256,28: os cartões do jogo não passam pra disputa; quem levou amarelo começa zerado
    s = Scene(247.78, 256.28, (0, 0)); s.show_score = False; s.cam = [(247.78, ROWC, 585, 2.2)]
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    carded = [('boca', 8), ('boca', 2), ('seu', 7), ('seu', 4), ('boca', 6)]
    for j, key in enumerate(carded):
        s.cardsev.append((247.9 + .12 * j, 252.15 + .08 * j, YEL, R[key]))
    a = R[('seu', 7)]
    s.rings.append((253.28, 256.28, a))
    s.top = [hud('CARTÕES DO JOGO', [(0, None), (251.6, 'NÃO PASSAM PRA DISPUTA')], 250.85, 256.28, big=72)]
    s.cam_to(247.78, 256.28, ROWC, 595, 2.45)
    return s


def cena_dezesseis():
    # 268,2 a 274,2: o seu time contra o Boca, depois de 16 pênaltis
    s = Scene(268.2, 274.2, (5, 5)); s.add_keepers('boca'); s.add_ref(CX + 160, 410)
    sides = [1, -1, -1, 1, 1, -1]
    for i, tc in enumerate([268.65, 269.45, 270.25, 271.05, 271.85, 272.62]):
        tm = 'boca' if i % 2 == 0 else 'seu'
        s.kick(tm, (BOCA_ORD if tm == 'boca' else SEU_ORD)[5 + i // 2], tc, sides[i], appear=.45)
    s.auto_keepers()
    s.cam_to(268.2, 274.2, CX - 88, 268, 2.5)
    return s


def cena_machucado():
    # 286,0 a 288,94: quem se machuca não pode ser substituído, e o adversário tira um
    s = Scene(286.0, 288.94, (8, 8)); s.cam = [(286.0, ROWC, 585, 2.3)]
    bo, so = BOCA_ORD[:9], SEU_ORD[:9]
    R = s.rows({'boca': bo, 'seu': so})
    a = R[('seu', 7)]; p = slot('seu', so.index(7), 9)
    a.shake = 1.6; a.shake_t = (286.0, 287.6)
    s.tags.append((286.0, 287.3, a, 'MACHUCADO'))
    a.at(286.4, *p).at(287.6, p[0] + 60, p[1] + 150); a.akeys = [(0, 1), (287.2, 1), (287.6, 0)]
    b = R[('boca', 6)]; q = slot('boca', bo.index(6), 9)
    s.rings.append((287.6, 288.94, b))
    b.at(288.25, *q).at(288.94, q[0] + 30, q[1] - 90)
    s.top = [hud('SEM SUBSTITUIÇÃO', [(0, None), (287.6, 'O ADVERSÁRIO TIRA UM')], 286.1, 288.94, big=72)]
    return s


def cena_dezesseis_b():
    # 315,12 a 320,74: ninguém foi expulso; 16 a 16
    s = Scene(315.12, 320.74, (15, 15)); s.cam = [(315.12, ROWC, 580, 2.15)]
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD}, n=11)
    bk = s.actor('boca', 1, 'gk'); bk.at(-1, *slot('boca', 10, 11)); sk = s.actor('seu', 1, 'gk'); sk.at(-1, *slot('seu', 10, 11))
    for tm, lst in (('boca', BOCA_ORD), ('seu', SEU_ORD)):
        for i, n in enumerate(lst): s.check(R[(tm, n)], -1e9, 2 if i < 4 else 1)
    s.check(bk, -1e9); s.check(sk, -1e9)
    s.check(R[('boca', BOCA_ORD[4])], 318.6, 2); s.check(R[('seu', SEU_ORD[4])], 318.75, 2)
    s.set_score(318.6, 15, 16); s.set_score(318.8, 16, 16)
    s.top = [hud('NA NOSSA FINAL', [(0, None), (317.46, 'NINGUÉM FOI EXPULSO')], 315.2, 320.74, big=72)]
    s.cam_to(315.12, 320.74, ROWC, 585, 2.3)
    return s


def cena_goleiro_nao_volta():
    # 334,94 a 338,28: o goleiro que saiu não volta mais, nem pra bater
    s = Scene(334.94, 338.28, (16, 16)); ref = s.add_ref(CX + 150, GL + 90)
    ng = s.actor('seu', 6, 'gk'); ng.at(-1, *GK_LINE); s.keepers = {'seu': ng}
    og = s.actor('seu', 1, 'gk'); og.at(-1, CX + 235, GL + 95)
    s.tags.append((335.0, 336.1, og, 'SAIU'))
    og.at(335.5, CX + 235, GL + 95).at(336.2, CX + 190, GL + 60).at(337.2, CX + 190, GL + 60).at(338.1, SPOT[0] + 90, SPOT[1] + 10)
    ref.at(335.6, CX + 150, GL + 90).at(336.1, CX + 150, GL + 60).at(337.3, CX + 150, GL + 70).at(338.0, SPOT[0] + 45, SPOT[1] - 6)
    ref.face = 0
    s.bubbles += [(336.16, 337.2, ref, 'X'), (337.95, 338.28, ref, 'X')]
    s.pre.append(spot_ball(-1))
    s.top = [hud('O GOLEIRO QUE SAIU', [(0, None), (336.16, 'NÃO VOLTA MAIS')], 335.6, 338.28, big=72)]
    s.cam_to(334.94, 338.28, CX + 70, 255, 2.5)
    return s


def cena_troca_lugar():
    # 338,28 a 343,12: qualquer jogador pode trocar de lugar com o goleiro, a qualquer momento
    s = Scene(338.28, 343.12, (16, 16)); s.add_ref(CX + 150, GL + 90)
    P1 = GK_LINE; P2 = (CX - 150, GL + 120)
    gk = s.actor('seu', 6, 'gk'); gk_as_p = s.actor('seu', 6)
    pl = s.actor('seu', 9); pl_as_gk = s.actor('seu', 9, 'gk')
    for a in (gk, pl_as_gk): pass
    gk.at(-1, *P1).at(340.4, *P1).at(341.6, *P2); gk_as_p.at(-1, *P1).at(340.4, *P1).at(341.6, *P2)
    pl.at(-1, *P2).at(340.4, *P2).at(341.6, *P1); pl_as_gk.at(-1, *P2).at(340.4, *P2).at(341.6, *P1)
    gk.akeys = [(0, 1), (341.5, 1), (341.85, 0)]; gk_as_p.akeys = [(0, 0), (341.5, 0), (341.85, 1)]
    pl.akeys = [(0, 1), (341.5, 1), (341.85, 0)]; pl_as_gk.akeys = [(0, 0), (341.5, 0), (341.85, 1)]
    pl_as_gk.face = math.pi / 2
    s.tags += [(338.7, 340.3, gk, 'GOLEIRO'), (338.7, 340.3, pl, 'ATACANTE'), (341.9, 343.12, pl_as_gk, 'AGORA É O GOLEIRO')]
    s.pre.append(spot_ball(-1))
    s.top = [hud('QUALQUER JOGADOR', [(0, None), (340.4, 'TROCA COM O GOLEIRO')], 338.7, 343.12, big=72)]
    s.cam_to(338.28, 343.12, CX - 60, 260, 2.45)
    return s


def cena_enrola():
    # 346,2 a 349,88: o goleiro também pode aumentar o tempo da disputa
    s = Scene(346.2, 349.88, (19, 19)); K = s.add_keepers('boca'); ref = s.add_ref(CX + 150, GL + 90)
    bg = K['boca']
    bg.at(346.2, *GK_LINE).at(346.9, *GK_LINE).at(347.8, CX - 52, GL + 4).at(348.5, CX - 52, GL + 4).at(349.6, CX + 30, GL + 6)
    k = s.actor('seu', 9); k.at(-1, *stand(1)); k.shake = 1.2; k.shake_t = (347.6, 349.88)
    s.pre.append(spot_ball(-1))
    s.bubbles.append((348.3, 349.6, ref, '?')); ref.face = math.pi * .75
    s.top = [hud('O GOLEIRO PODE', [(0, None), (348.44, 'AUMENTAR O TEMPO')], 347.0, 349.88, big=72)]
    s.cam_to(346.2, 349.88, CX - 40, 262, 2.6)
    return s


def cena_infinito():
    # 414,76 a 421,66: no papel, pode durar pra sempre; na vida real, parece videogame
    s = Scene(414.76, 421.66, (0, 0)); s.show_score = False; s.add_keepers('seu'); s.add_ref(CX + 160, 410)
    tcs = list(np.arange(415.0, 419.4, .34)) + list(np.arange(419.4, 421.5, .2))
    sides = [1, -1, -1, 1]
    for i, tc in enumerate(tcs):
        tm = 'boca' if i % 2 == 0 else 'seu'
        s.kick(tm, (BOCA_ORD if tm == 'boca' else SEU_ORD)[(i // 2) % 10], tc, sides[i % 4], appear=.22, score=False)
    s.auto_keepers()
    s.sfx_every = 3
    cnt = [(0, None)] + [(tc + .33, f'{60 + i}') for i, tc in enumerate(tcs)]
    s.top = [hud('COBRANÇAS', cnt, 414.9, 421.66, big=96)]
    s.cam = [(414.76, CX - 80, 236, 2.3)]
    s.cam_to(417.4, 419.6, CX - 20, 330, 1.8)
    return s


def cena_quarenta():
    # 448,3 a 457,38: Argentina, divisão de acesso: os 40 primeiros pênaltis entraram
    s = Scene(448.3, 457.38, (0, 0)); s.show_score = False; s.show_label = False
    s.add_keepers('seu'); ref = s.add_ref(CX + 160, 410)
    tcs = list(np.arange(448.7, 450.6, .34)) + list(np.arange(450.85, 452.8, .2))
    sides = [-1, 1, 1, -1]
    for i, tc in enumerate(tcs):
        tm = 'boca' if i % 2 == 0 else 'seu'
        s.kick(tm, (BOCA_ORD if tm == 'boca' else SEU_ORD)[(i // 2) % 10], tc, sides[i % 4], appear=.22, score=False)
    s.auto_keepers()
    s.sfx_every = 3
    n0 = 40 - len(tcs)
    cnt = [(0, None)] + [(tc + .33, f'{n0 + i + 1} GOLS SEGUIDOS') for i, tc in enumerate(tcs)]
    s.top = [hud('ARGENTINA • DIVISÃO DE ACESSO', cnt, 450.6, 457.38, big=84)]
    s.bubbles.append((455.95, 457.38, ref, '?')); ref.face = math.pi * .75
    s.cam = [(448.3, CX - 70, 236, 2.3)]
    s.cam_to(453.4, 457.38, CX - 30, 270, 2.1)
    return s


def cena_cansaco():
    # 489,74 a 492,4: o goleiro que passou a noite inteira se jogando
    s = Scene(489.74, 492.4, (22, 22)); K = s.add_keepers('boca'); s.add_ref(CX + 160, 410)
    s.kick('seu', 2, 490.15, 1, appear=.4, slow=1.35)
    bg = K['boca']; bg.shake = 1.2; bg.shake_t = (491.3, 492.4)
    s.tags.append((490.95, 492.4, bg, 'A NOITE INTEIRA'))
    s.cam_to(489.74, 492.4, CX - 40, 245, 2.95)
    return s


def cena_luz():
    # 492,4 a 497,54: e segundo, a luz; a disputa que eu te prometi lá no começo
    s = Scene(492.4, 497.54, (23, 23)); s.cam = [(492.4, CX - 20, 470, 1.45)]
    s.add_keepers('seu'); s.add_ref(CX + 160, 410)
    s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    s.pre.append(spot_ball(-1))
    s.post.append(dark(492.7, 494.4, 0, .5))
    s.top = [hud('SEGUNDO: A LUZ', [(0, None), (495.4, 'A DISPUTA DO COMEÇO')], 493.6, 497.54, big=70)]
    s.cam_to(492.4, 497.54, CX - 20, 430, 1.6)
    return s


def cena_escureceu():
    # 505,54 a 509,8: o juiz para tudo; não porque alguém errou, porque escureceu
    s = Scene(505.54, 509.8, (15, 15)); s.show_label = False; s.panel = FRANCA
    K = s.add_keepers('boca'); ref = s.add_ref(CX + 150, GL + 90)
    k = s.actor('seu', 9); k.at(-1, *stand(-1))
    ref.at(505.6, CX + 150, GL + 90).at(506.2, SPOT[0] + 34, SPOT[1] - 8); ref.face = math.pi / 2
    s.bubbles.append((505.86, 507.2, ref, 'X'))
    s.pre.append(spot_ball(-1))
    s.post.append(dark(505.54, 509.0, .3, .72))
    s.top = [hud('COPA DA FRANÇA', [(0, None), (508.84, 'ESCURECEU')], 508.6, 509.8, big=84)]
    s.cam_to(505.54, 509.8, CX - 50, 300, 2.3)
    return s


def cena_como_termina():
    # 559,2 a 562,6: e como termina? do único jeito que todas terminam
    s = Scene(559.2, 562.6, (50, 50)); s.cam = [(559.2, *WIDE)]
    s.add_keepers('seu'); s.add_ref(CX + 160, 410)
    R = s.rows({'boca': [n for n in BOCA_ORD if n != 6], 'seu': [n for n in SEU_ORD if n != 9]}, n=10)
    a = R[('boca', 7)]; p = a.keys[0][1:]
    a.at(559.3, *p).at(559.7, p[0], p[1] - 40).at(562.05, *stand(1))
    s.rings.append((559.4, 561.6, a))
    s.pre.append(spot_ball(561.75))
    s.cam_to(559.5, 562.5, CX - 88, 268, 2.5)
    return s


SCENES = dict(abertura_jogo=cena_abertura_jogo, franca_teaser=cena_franca_teaser, placar_sobe=cena_placar_sobe, fim_jogo=cena_fim_jogo,
              ordem_abba2=cena_ordem_abba2, cinco_a_cinco=cena_cinco_a_cinco, banco=cena_banco, sem_regra=cena_sem_regra,
              cartoes_zerados=cena_cartoes_zerados, dezesseis=cena_dezesseis, machucado=cena_machucado, dezesseis_b=cena_dezesseis_b,
              goleiro_nao_volta=cena_goleiro_nao_volta, troca_lugar=cena_troca_lugar, enrola=cena_enrola, infinito=cena_infinito,
              quarenta=cena_quarenta, cansaco=cena_cansaco, luz=cena_luz, escureceu=cena_escureceu, como_termina=cena_como_termina)

if __name__ == '__main__':
    sc = SCENES[sys.argv[1]](); out = sys.argv[2]
    if len(sys.argv) > 3: sc.render(out, [float(x) for x in sys.argv[3].split(',')])
    else: sc.render(out)
