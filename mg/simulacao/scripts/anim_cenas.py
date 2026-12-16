# Cenas animadas da final imaginária, nos tempos da narração aprovada (1,14x, 10:11).
#   python3 anim_cenas.py NOME saida.mp4         (renderiza)
#   python3 anim_cenas.py NOME q.png t1,t2,...   (quadros soltos, tempos da narração)
import sys, math
import numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim_lib import *
import anim_gramado as ag

BOCA_ORD = [9, 10, 7, 8, 11, 4, 3, 2, 6, 5]
SEU_ORD = [10, 9, 7, 11, 8, 5, 2, 4, 3, 6]
WIDE = (CX + 60, 470, 1.5)


def spot_ball(t0, t1=1e9):
    def f(g, t):
        if t0 <= t < t1: ag.draw_ball(g, SPOT[0], SPOT[1], 0, clamp((t - t0) / .3))
    return f


def cena_abertura():
    # 11,0 a 26,3: do 1º pênalti ao lateral que nunca bateu
    s = Scene(11.0, 28.0, (0, 0)); s.add_keepers('seu'); s.add_ref(CX + 160, 410)
    bn = [9, 10, 7, 8, 11]; sn = [10, 9, 7, 11, 8]; sides = [-1, 1, 1, -1, -1, 1, 1, -1, -1, 1]
    for i in range(10):
        tm = 'boca' if i % 2 == 0 else 'seu'; num = (bn if tm == 'boca' else sn)[i // 2]
        s.kick(tm, num, 11.75 + .705 * i, sides[i], appear=.42)
    s.kick('boca', 4, 21.75, 1, tag='ZAGUEIRO', appear=.7)
    s.kick('seu', 5, 22.95, -1, tag='VOLANTE', appear=.7)
    s.kick('boca', 3, 25.55, 1, tag='LATERAL', appear=2.2, shake=2.2, slow=1.2)
    s.auto_keepers()
    s.cam_to(11.0, 18.6, CX - 90, 272, 2.6)
    s.cam_to(19.6, 20.9, CX - 95, 292, 2.8)
    s.cam_to(23.2, 24.6, CX - 100, 305, 3.0)
    return s


def cena_goleiros():
    # 28,0 a 35,6: os goleiros batem, 11 a 11, 22 em campo, 22 já bateram, continua
    s = Scene(28.0, 35.6, (10, 10)); K = s.add_keepers('boca'); s.add_ref(CX + 160, 410)
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    sg, bg = K['seu'], K['boca']
    sg.at(28.15, *CORNER['seu']).at(29.15, *stand(-1)).at(29.33, *stand(-1)).at(29.6, *kick_at(-1)).at(29.8, *kick_at(-1)).at(30.65, *GK_LINE)
    s.kick('seu', 1, 29.6, -1, kicker=sg, keeper=bg)
    bg.at(29.72, *GK_LINE).at(30.32, *stand(1)).at(30.5, *stand(1)).at(30.75, *kick_at(1)).at(31.1, *kick_at(1)).at(32.3, *CORNER['boca'])
    s.kick('boca', 1, 30.75, 1, kicker=bg, keeper=sg)
    s.cam_to(31.45, 32.5, *WIDE)
    allp = list(R.values()) + [sg, bg]
    for j, a in enumerate(allp): s.check(a, 33.62 + .035 * j)
    s.pre.append(spot_ball(34.7))
    s.cam_to(34.55, 35.6, SPOT[0] - 30, SPOT[1] - 30, 2.1)
    return s


def cena_rodadas():
    # 162,0 a 172,7: 6x6, 7x7, 8x8, depois as fileiras (ninguém bate duas vezes antes de todos)
    s = Scene(162.0, 172.7, (5, 5)); s.add_keepers('seu'); ref = s.add_ref(CX + 160, 410)
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD}, kicked=set())
    for tm, lst in (('boca', BOCA_ORD), ('seu', SEU_ORD)):
        for n in lst[:5]: a = R[(tm, n)]; a.akeys = [(0, .5)]; s.check(a, -1e9)
    seq = [('boca', 4, 162.35, 1), ('seu', 5, 162.75, -1), ('boca', 3, 163.5, -1), ('seu', 2, 163.9, 1), ('boca', 2, 164.6, 1), ('seu', 4, 165.02, -1)]
    for tm, n, tc, sd in seq:
        s.kick(tm, n, tc, sd, appear=.38); a = R[(tm, n)]; s.dim(a, tc + .4); s.check(a, tc + .4)
    s.auto_keepers()
    s.cam_to(165.75, 166.75, *CAM_ROWS)
    ref.at(165.6, CX + 160, 410).at(166.8, ROWC + 250, 575)
    # um que já bateu tenta ir de novo e o juiz segura
    a = R[('seu', 10)]; p = slot('seu', 0, 10)
    a.at(169.45, *p).at(169.95, p[0], p[1] + 40).at(170.5, p[0], p[1] + 40).at(171.1, *p)
    ref.at(169.3, ROWC + 250, 575).at(169.65, ROWC + 250, 668).at(170.2, p[0] + 40, 668).at(171.0, p[0] + 40, 668).at(171.7, ROWC + 250, 668).at(172.2, ROWC + 250, 575)
    s.bubbles.append((169.95, 170.9, ref, 'X'))
    for tm, n in (('boca', 6), ('boca', 5), ('seu', 3), ('seu', 6)): s.rings.append((170.75, 172.7, R[(tm, n)]))
    s.cam_to(166.75, 172.7, CAM_ROWS[0], CAM_ROWS[1], CAM_ROWS[2] + .08)
    return s


def cena_segunda_volta():
    # 199,2 a 213,3: os goleiros fazem 11x11, a ordem muda, o melhor volta pra frente, 12x12, 13x13
    s = Scene(199.2, 213.3, (10, 10)); K = s.add_keepers('seu'); ref = s.add_ref(CX + 160, 410)
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    for a in R.values(): a.akeys = [(0, .5)]; s.check(a, -1e9)
    sg, bg = K['seu'], K['boca']
    bg.at(199.1, *stand(-1)).at(199.47, *stand(-1)).at(199.75, *kick_at(-1)).at(199.95, *kick_at(-1)).at(200.75, *GK_LINE)
    s.kick('boca', 1, 199.75, -1, kicker=bg, keeper=sg)
    sg.at(199.95, *GK_LINE).at(200.55, *stand(1)).at(200.72, *stand(1)).at(201.0, *kick_at(1)).at(201.3, *kick_at(1)).at(202.3, *CORNER['seu'])
    s.kick('seu', 1, 201.0, 1, kicker=sg, keeper=bg)
    s.check(bg, 199.95); s.check(sg, 201.2)
    s.cam_to(201.85, 202.8, *CAM_ROWS)
    ref.at(201.7, CX + 160, 410).at(202.8, ROWC + 260, 575)
    # segunda volta: todo mundo pode bater de novo
    for a in R.values(): s.dim(a, 203.2, 1); s.check(a, 203.2, 0)
    nb = [10, 9, 8, 7, 4, 11, 2, 3, 5, 6]; ns = [9, 7, 10, 11, 5, 8, 4, 2, 6, 3]
    for tm, old, new in (('boca', BOCA_ORD, nb), ('seu', SEU_ORD, ns)):
        for n in old:
            a = R[(tm, n)]; p0 = slot(tm, old.index(n), 10); p1 = slot(tm, new.index(n), 10)
            if p0 == p1: continue
            dy = (-22 if p1[0] > p0[0] else 22) * (1 if tm == 'boca' else -1) * (1 if tm == 'boca' else 1)
            m = ((p0[0] + p1[0]) / 2, p0[1] + dy)
            a.at(204.15, *p0).at(204.75, *m).at(205.4, *p1)
    # o melhor batedor (10) volta lá pra frente
    a10 = R[('seu', 10)]; p = slot('seu', 2, 10); f = slot('seu', 0, 10)
    a10.at(206.25, *p).at(206.65, p[0], p[1] + 36).at(207.25, f[0], f[1] + 36).at(207.65, *f)
    for n, i in ((9, 0), (7, 1)): R[('seu', n)].at(206.8, *slot('seu', i, 10)).at(207.4, *slot('seu', i + 1, 10))
    s.rings.append((206.05, 208.4, a10))
    s.bubbles.append((208.75, 210.5, ref, '?')); ref.face = math.pi / 2
    # 12x12, 13x13: os primeiros da fila batem
    for t_, tm, n in ((210.95, 'boca', 10), (211.26, 'seu', 10), (211.78, 'boca', 9), (212.12, 'seu', 9)):
        s.goal_at(t_, tm); a = R[(tm, n)]; s.dim(a, t_, .5); s.check(a, t_)
    s.cam_to(202.8, 213.3, CAM_ROWS[0], CAM_ROWS[1], CAM_ROWS[2] + .1)
    return s


def cena_adiantado1():
    # 355,3 a 360,0: o goleiro do Boca dança na linha, sai antes e defende
    s = Scene(355.3, 360.0, (19, 19)); K = s.add_keepers('boca'); ref = s.add_ref(CX + 150, GL + 90)
    bg = K['boca']; bg.dance = (355.7, 357.8)
    bg.at(357.8, *GK_LINE).at(358.25, CX + 4, GL + 42)
    s.kick('seu', 7, 358.45, 1, res='early_save', appear=3.4, slow=1.4)
    bg.at(359.9, CX + 30, GL + 42)
    s.bubbles.append((359.4, 360.0, ref, '!'))
    s.cam_to(355.3, 360.0, CX - 40, 262, 2.75)
    return s


def cena_adiantado2():
    # 363,4 a 368,3: sai antes de novo, amarelo; segundo amarelo, vermelho e sai da disputa
    s = Scene(363.4, 368.3, (19, 19)); K = s.add_keepers('boca'); ref = s.add_ref(CX + 150, GL + 90)
    bg = K['boca']; bg.at(363.6, *GK_LINE).at(364.0, CX - 4, GL + 40)
    s.kick('seu', 7, 364.1, -1, res='early_save', appear=1.2)
    ref.at(364.15, CX + 150, GL + 90).at(364.7, CX + 34, GL + 66).at(368.3, CX + 34, GL + 66)
    s.refcards += [(364.75, 365.5, YEL, bg), (365.95, 366.55, YEL, bg), (366.6, 367.5, RED, bg)]
    s.cardsev += [(364.85, 366.7, YEL, bg), (366.65, 368.3, RED, bg)]
    bg.at(364.6, CX - 4, GL + 40).at(367.05, CX - 4, GL + 40).at(368.3, CX - 230, GL + 120)
    bg.akeys = [(0, 1), (367.9, 1), (368.3, .6)]
    s.cam_to(363.4, 368.3, CX - 30, 262, 2.8)
    return s


def cena_trave():
    # 394,9 a 402,8: trave, costas do goleiro, gol; 22 a 22, duas voltas inteiras
    s = Scene(394.9, 402.8, (20, 21)); K = s.add_keepers('boca'); s.add_ref(CX + 160, 410)
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    for a in R.values(): s.check(a, -1e9)
    k = s.kick('seu', 8, 395.5, -1, res='post_back', appear=1.2, score=False, dside=-1, slow=2.4)
    k['tp'], k['tb'], k['tn'] = 396.3, 397.55, 398.4; k['tg'] = 398.4
    s.goal_at(398.4, 'seu')
    s.cam_to(395.0, 396.2, CX - 60, 205, 3.5)
    s.cam_to(398.7, 399.6, *WIDE)
    s.goal_at(399.45, 'boca'); s.goal_at(400.1, 'seu')
    for j, a in enumerate(list(R.values()) + [K['seu'], K['boca']]): s.check(a, 401.26 + .03 * j, 2)
    return s


def cena_outro_gol():
    # 521,1 a 529,6: o gramado da marca fica sem condição e a disputa muda para o outro gol
    s = Scene(521.1, 529.6, (23, 23)); K = s.add_keepers('boca'); ref = s.add_ref(CX + 150, GL + 90)
    s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    Y2 = lambda y: 2010 - y
    def mud(g, t):
        k = E.out(prog(t, 521.4, 522.9))
        if k <= 0: return
        r = np.random.default_rng(4)
        g.save()
        for cx0, cy0, n, sx, sy in ((SPOT[0], SPOT[1] - 4, 16, 22, 16), (CX, GL + 16, 12, 34, 8)):
            for i in range(n):
                x = cx0 + r.normal(0, sx); y = cy0 + r.normal(0, sy); rr = r.uniform(4, 10) * (.6 + .4 * k)
                g.globalAlpha = .55 * k; g.fillStyle = ['#4f4325', '#5c4a2a', '#433820'][i % 3]
                g.beginPath(); g.ellipse(x, y, rr * 1.5, rr, r.uniform(0, 3), 0, 2 * math.pi); g.fill()
        g.restore()
    def other_half(g, t):
        g.save(); g.beginPath(); g.rect(0, 1005, W, 1100); g.clip(); g.translate(0, 2010); g.scale(1, -1)
        g.save(); g.scale(1 / ag.SS, 1 / ag.SS); g.drawImage(ag.BG, 0, 0); g.drawImage(ag.CROWD, 0, 0); g.restore()
        ag.draw_net(g, None); g.restore()
        a = clamp((t - 526.9) / .3)
        if a > 0: ag.draw_ball(g, SPOT[0], Y2(SPOT[1]), 0, a)
    s.pre += [other_half, mud]
    def first_ball(g, t):
        if t < 524.6: ag.draw_ball(g, SPOT[0], SPOT[1])
        elif t < 526.4: x, y, _ = ref.pos(t); ag.draw_ball(g, x - 14, y + 6)
    s.pre.append(first_ball)
    ref.at(523.9, CX + 150, GL + 90).at(524.6, SPOT[0] + 16, SPOT[1] - 4).at(526.4, SPOT[0] + 16, Y2(SPOT[1]) - 90).at(527.1, SPOT[0] - 140, Y2(SPOT[1]) - 40)
    s.bubbles.append((523.4, 524.4, ref, '!'))
    bg = K['boca']; bg.at(525.4, *GK_LINE).at(525.42, CX, Y2(GK_LINE[1])); bg.face = -math.pi / 2
    sg = K['seu']; sg.at(525.4, *CORNER['seu']).at(525.42, CORNER['seu'][0], Y2(CORNER['seu'][1]))
    kk = s.actor('seu', 9); kk.at(521.0, SPOT[0] - 30, SPOT[1] + 60).at(525.4, SPOT[0] - 30, SPOT[1] + 60).at(525.42, SPOT[0] - 30, Y2(SPOT[1]) - 60).at(527.2, SPOT[0] - 30, Y2(SPOT[1]) - 60)
    kk.face = math.pi / 2
    s.cam_to(524.3, 525.6, 1050, 1005, 1.16)
    s.cam_to(525.6, 526.9, CX + 88, Y2(268), 2.5)
    s.cam_to(526.9, 529.6, CX + 88, Y2(268) + 10, 2.6)
    s.rot_to(525.0, 526.9, math.pi)
    return s


def cena_final():
    # 539,6 a 559,2: ninguém erra, todos já bateram, o goleiro se adianta, expulsão, 10 contra 10, 30, 40, 100 cobranças
    s = Scene(539.6, 559.2, (27, 27)); K = s.add_keepers('seu'); ref = s.add_ref(CX + 160, 410)
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    for a in R.values(): s.check(a, -1e9, 2)
    s.kick('boca', 8, 539.85, 1, appear=.35); s.kick('seu', 11, 540.45, -1, appear=.35)
    s.cam_to(540.55, 541.35, *WIDE)
    s.check(K['seu'], -1e9, 2); s.check(K['boca'], -1e9, 2)
    s.rings += [(542.1, 543.5, K['seu']), (542.1, 543.5, K['boca'])]
    # o goleiro do Boca se adianta: a cobrança volta
    s.cam_to(542.85, 543.6, CX - 70, 270, 2.6)
    bg = K['boca']; sg = K['seu']
    bg.at(541.1, *CORNER['boca']).at(542.0, *GK_LINE); sg.at(541.1, *GK_LINE).at(542.0, *CORNER['seu'])
    kick9 = R[('seu', 9)]; p9 = slot('seu', SEU_ORD.index(9), 10)
    kick9.at(541.5, *p9).at(541.85, p9[0], p9[1] + 36).at(542.3, CX + 330, p9[1] + 36).at(543.4, *stand(1)).at(544.15, *stand(1)).at(544.42, *kick_at(1)).at(545.6, *kick_at(1))
    bg.at(543.9, *GK_LINE).at(544.3, CX + 2, GL + 40).at(545.8, CX + 2, GL + 40).at(546.4, *GK_LINE)
    s.kick('seu', 9, 544.42, 1, res='early_save', kicker=kick9, keeper=bg)
    s.bubbles.append((545.3, 546.3, ref, '!'))
    s.pre.append(spot_ball(545.9, 549.8))
    # reclama demais e é expulso
    ref.at(544.6, CX + 160, 410).at(545.3, SPOT[0] + 40, SPOT[1] + 30).at(549.6, SPOT[0] + 40, SPOT[1] + 30).at(550.6, CX + 160, 430)
    kick9.at(545.7, SPOT[0] + 10, SPOT[1] + 38).at(546.1, SPOT[0] + 14, SPOT[1] + 36)
    kick9.shake = 3.0; kick9.shake_t = (546.7, 548.6); ref.face = math.pi / 2
    s.refcards.append((548.7, 549.7, RED, kick9)); s.cardsev.append((548.85, 551.4, RED, kick9))
    kick9.at(549.3, SPOT[0] + 14, SPOT[1] + 36).at(551.4, CX + 520, SPOT[1] + 120); kick9.akeys = [(0, 1), (550.9, 1), (551.4, 0)]
    # o outro time tira um: 10 contra 10
    s.cam_to(550.2, 551.3, *CAM_ROWS)
    a6 = R[('boca', 6)]; p6 = slot('boca', BOCA_ORD.index(6), 10)
    s.rings.append((553.7, 554.5, a6))
    a6.at(554.2, *p6).at(554.6, p6[0], p6[1] - 36).at(555.6, ROWC - 560, p6[1] - 36); a6.akeys = [(0, 1), (555.1, 1), (555.6, 0)]
    # 30, 40, 100 cobranças
    s.cam_to(555.8, 556.55, CX - 88, 268, 2.45)
    s.set_score(556.7, 30, 30); s.set_score(557.36, 40, 40); s.set_score(558.1, 50, 50)
    sides = [1, -1, -1, 1, 1, -1, 1]
    for i, tc in enumerate([556.75, 557.05, 557.35, 557.65, 557.95, 558.25, 558.6]):
        tm = 'boca' if i % 2 == 0 else 'seu'
        s.kick(tm, [7, 10, 9, 11, 8, 4, 5][i], tc, sides[i], appear=.22, score=False)
    s.auto_keepers()
    return s


def cena_erro():
    # 562,6 a 565,5: alguém erra (bola na trave e para fora, em câmera lenta)
    s = Scene(562.6, 565.5, (50, 50)); K = s.add_keepers('seu'); s.add_ref(CX + 160, 410)
    s.kick('boca', 7, 562.95, 1, res='post_out', appear=.6, slow=1.8, dside=-1)
    s.cam_to(562.6, 565.5, CX - 10, 250, 2.9)
    return s


def cena_ordem_abba():
    # 110,24 a 118,2: a ordem que a Ifab testou, A-B-B-A, como no tie-break do tênis
    s = Scene(110.24, 118.2, (0, 0)); s.add_keepers('seu'); s.add_ref(CX + 160, 410)
    seq = [('boca', 9, 111.0, 1, 'A'), ('seu', 10, 112.15, -1, 'B'), ('seu', 9, 113.3, 1, 'B'),
           ('boca', 10, 114.45, -1, 'A'), ('boca', 7, 115.6, 1, 'A'), ('seu', 7, 116.75, -1, 'B')]
    for tm, n, tc, sd, tg in seq: s.kick(tm, n, tc, sd, tag=tg, appear=.6)
    s.auto_keepers()
    s.cam_to(110.24, 118.2, CX - 92, 276, 2.55)
    return s


def cena_acaba_antes():
    # 118,2 a 124,34: as cinco cobranças; quando um time não alcança mais o outro, acaba
    s = Scene(118.2, 124.34, (0, 0)); s.add_keepers('seu'); ref = s.add_ref(CX + 160, 410)
    sides = [1, -1, -1, 1, 1, -1]
    for i in range(6):
        tm = 'boca' if i % 2 == 0 else 'seu'; n = (BOCA_ORD if tm == 'boca' else SEU_ORD)[i // 2]
        s.kick(tm, n, 118.65 + .78 * i, sides[i], res='goal' if tm == 'boca' else 'save', appear=.45)
    s.auto_keepers()
    s.bubbles.append((123.05, 124.34, ref, 'X'))
    s.cam_to(118.2, 124.34, CX - 85, 280, 2.5)
    return s


def cena_morte_subita():
    # 142,62 a 151,34: quem bate primeiro na rodada não ganha com o pênalti dele; o seu time ainda responde
    s = Scene(142.62, 151.34, (5, 5)); s.add_keepers('seu'); ref = s.add_ref(CX + 160, 410)
    s.kick('boca', 8, 143.9, 1, appear=.75)
    s.kick('seu', 11, 149.35, -1, appear=3.4, tag='TEM QUE RESPONDER')
    s.auto_keepers()
    s.bubbles.append((145.0, 146.9, ref, '?'))
    s.cam_to(142.62, 151.34, CX - 70, 268, 2.7)
    return s


def cena_expulso():
    # 221,3 a 239,74: o Boca fica com 10, o seu time tem que tirar um; o técnico esconde o pior batedor
    s = Scene(221.3, 239.74, (0, 0)); ref = s.add_ref(ROWC + 250, 575)
    s.show_score = False  # o A.status por cima ocupa o canto do placar
    R = s.rows({'boca': BOCA_ORD, 'seu': SEU_ORD})
    ex = R[('boca', 5)]; p = slot('boca', 9, 10)
    ref.at(221.3, ROWC + 250, 575).at(221.75, p[0] + 46, p[1] - 30).at(223.1, p[0] + 46, p[1] - 30).at(224.0, ROWC + 250, 575)
    s.refcards.append((221.85, 222.75, RED, ex)); s.cardsev.append((221.95, 223.6, RED, ex))
    ex.at(222.6, *p).at(224.0, p[0] + 230, p[1] - 70)
    ex.akeys = [(0, 1), (223.3, 1), (224.0, 0)]
    seu = [R[('seu', n)] for n in SEU_ORD]
    for j, a in enumerate(seu): s.rings.append((224.6 + .05 * j, 228.4, a))
    ref.at(229.4, ROWC + 250, 575).at(230.4, ROWC + 250, 650).at(233.4, ROWC + 250, 650)
    s.bubbles.append((230.5, 232.3, ref, '!'))
    for j, n in enumerate([10, 8, 2, 4, 3]):
        s.rings.append((234.9 + .34 * j, 235.24 + .34 * j, R[('seu', n)]))
    w = R[('seu', 6)]; q = slot('seu', 9, 10)
    s.rings.append((236.6, 237.6, w)); s.tags.append((236.7, 238.3, w, 'O PIOR BATEDOR'))
    w.at(237.5, *q).at(239.2, q[0] + 250, q[1] + 60)
    w.akeys = [(0, 1), (238.5, 1), (239.3, 0)]
    s.cam_to(221.3, 221.9, *CAM_ROWS)
    s.cam_to(233.6, 239.74, CAM_ROWS[0] + 60, CAM_ROWS[1], CAM_ROWS[2] + .1)
    return s


def cena_troca_goleiro():
    # 328,8 a 334,94: o goleiro machucado sai e entra um dos jogadores que o técnico tinha tirado
    s = Scene(328.8, 334.94, (16, 16)); K = s.add_keepers('seu'); s.add_ref(CX + 150, GL + 90)
    sg = K['seu']; sg.at(328.8, *GK_LINE).at(329.6, *GK_LINE).at(331.4, CX + 250, GL + 60)
    sg.akeys = [(0, 1), (330.9, 1), (331.5, 0)]
    s.tags.append((329.0, 330.8, sg, 'MACHUCADO'))
    ng = s.actor('seu', 6, 'gk'); ng.at(328.8, CX + 330, GL + 70).at(330.9, CX + 330, GL + 70).at(333.0, *GK_LINE)
    ng.akeys = [(0, 0), (330.8, 0), (331.2, 1)]
    s.tags.append((331.0, 333.9, ng, 'TINHA SAÍDO'))
    s.cam_to(328.8, 334.94, CX + 40, 250, 2.6)
    return s


def cena_paradinha():
    # 370,8 a 374,8: paradinha no fim da corrida, a bola entra, mas é cobrança perdida e amarelo
    s = Scene(370.8, 374.8, (19, 19)); K = s.add_keepers('boca'); ref = s.add_ref(CX + 150, GL + 90)
    s.show_score = False  # o A.status por cima ocupa o canto do placar
    k = s.actor('seu', 9); sd = 1
    a0 = (SPOT[0] - sd * 70, SPOT[1] + 150); a1 = (SPOT[0] - sd * 14, SPOT[1] + 26)
    k.at(370.8, *a0).at(371.0, *a0).at(371.9, *a1).at(372.75, *a1).at(372.95, *kick_at(sd)).at(374.8, *kick_at(sd))
    s.kick('seu', 9, 372.95, sd, fast=False, kicker=k, score=False, dside=-sd)
    ref.at(373.3, CX + 150, GL + 90).at(373.8, SPOT[0] + 40, SPOT[1] + 6).at(374.8, SPOT[0] + 40, SPOT[1] + 6)
    s.bubbles.append((373.35, 374.8, ref, 'X'))
    s.refcards.append((373.85, 374.8, YEL, k)); s.cardsev.append((373.95, 374.8, YEL, k))
    s.tags.append((371.95, 372.75, k, 'PARADINHA'))
    s.cam_to(370.8, 374.8, CX - 40, 300, 2.55)
    return s


SCENES = dict(abertura=cena_abertura, goleiros=cena_goleiros, rodadas=cena_rodadas, segunda_volta=cena_segunda_volta,
              adiantado1=cena_adiantado1, adiantado2=cena_adiantado2, trave=cena_trave, outro_gol=cena_outro_gol,
              final=cena_final, erro=cena_erro, ordem_abba=cena_ordem_abba, acaba_antes=cena_acaba_antes,
              morte_subita=cena_morte_subita, expulso=cena_expulso, troca_goleiro=cena_troca_goleiro, paradinha=cena_paradinha)

if __name__ == '__main__':
    sc = SCENES[sys.argv[1]](); out = sys.argv[2]
    if len(sys.argv) > 3: sc.render(out, [float(x) for x in sys.argv[3].split(',')])
    else: sc.render(out)
