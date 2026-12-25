# Motor das cenas animadas da final imaginária (personagens vistos de cima, no gramado).
# Cada cena usa tempos absolutos da narração (T0..T1); o arquivo começa em T0.
import sys, math, subprocess
import numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_gramado as ag
from anim_gramado import CX, GL, SPOT, NET_D, BOX_W, GOAL_W, W, H, FPS, BOCA
import anim_etapa4 as e4
from anim_etapa4 import Actor, draw_char, RED, slot, ROWC, ROWY
import cards
from cards import C, E, prog, clamp, lerp, jround, txt, txtMid, fit, measure, asc

YEL = '#e8c21a'
GK_LINE = (CX, GL + 8)
CORNER = {'boca': (CX - BOX_W / 2 - 26, GL + 18), 'seu': (CX + BOX_W / 2 + 26, GL + 18)}
CAM_GOAL = (CX - 88, 268, 2.5)
CAM_ROWS = (ROWC, 600, 2.4)
def other(t): return 'seu' if t == 'boca' else 'boca'
def stand(side): return (SPOT[0] - side * 26, SPOT[1] + 52)
def kick_at(side): return (SPOT[0] - side * 8, SPOT[1] + 14)
def target(side): return (CX + side * 48, GL - NET_D * .55)


class Scene:
    def __init__(s, T0, T1, score0=(0, 0)):
        s.T0, s.T1 = T0, T1; s.actors = []; s.kicks = []; s.score = [(-1e9, score0[0], score0[1])]
        s.cam = [(T0, *CAM_GOAL)]; s.tags = []; s.checks = {}; s.rings = []; s.cardsev = []; s.refcards = []; s.bubbles = []
        s.pre = []; s.post = []; s.hud = []; s.keepers = {}; s.ref = None; s.crowd_boost = []
        s.bgflip = False; s.rot = []

    # ---------- elenco ----------
    def actor(s, team, num, kind='p'):
        a = Actor(team, num, kind); s.actors.append(a); return a
    def add_keepers(s, defending_first):
        for tm in ('seu', 'boca'):
            a = s.actor(tm, 1, 'gk'); s.keepers[tm] = a
            a.at(s.T0 - 1, *(GK_LINE if tm == defending_first else CORNER[tm]))
        return s.keepers
    def add_ref(s, x, y):
        s.ref = Actor('ref', 0, 'ref', seed=5); s.ref.at(s.T0 - 1, x, y); s.actors.append(s.ref); return s.ref
    def rows(s, order, n=None, kicked=()):
        """fileiras no meio-campo: order = {'boca': [nums], 'seu': [nums]}"""
        R = {}
        for tm, lst in order.items():
            for i, num in enumerate(lst):
                a = s.actor(tm, num); a.at(s.T0 - 1, *slot(tm, i, n or len(lst))); R[(tm, num)] = a
                if num in kicked: a.akeys = [(0, .5)]; s.checks[a] = [(-1e9, 1)]
        s.R = R; return R

    # ---------- placar ----------
    def goal_at(s, t, team):
        _, a, b = s.score[-1]; s.score.append((t, a + (team == 'seu'), b + (team == 'boca')))
    def set_score(s, t, seu, boca): s.score.append((t, seu, boca))
    def score_at(s, t):
        cur = s.score[0]; ch = {'seu': -9, 'boca': -9}; prev = s.score[0]
        for e in s.score:
            if e[0] <= t:
                if e[1] != cur[1]: ch['seu'] = e[0]
                if e[2] != cur[2]: ch['boca'] = e[0]
                cur = e
        return {'seu': cur[1], 'boca': cur[2]}, ch

    # ---------- cobranças ----------
    def kick(s, team, num, tc, side, res='goal', fast=True, kicker=None, tag=None, dside=None, keeper=None, slow=1.0, shake=0, appear=.55, back=True, score=True):
        """fast: o batedor surge na marca (montagem rápida); senão `kicker` já tem o caminho até a marca."""
        if kicker is None:
            kicker = s.actor(team, num); st = stand(side)
            kicker.at(tc - appear - .3, *st).at(tc - .28 * slow, *st).at(tc, *kick_at(side)).at(tc + .9, *kick_at(side))
            fo = (.12, .22) if appear < .3 else (.28, .42) if appear < .5 else (.75, .95)
            kicker.akeys = [(0, 0), (tc - appear - .2, 0), (tc - appear, 1), (tc + fo[0], 1), (tc + fo[1], 0)]
            kicker.shake = shake; kicker.shake_t = (tc - appear, tc - .3)
        if dside is None: dside = side if res in ('save', 'early_save', 'post_back') else -side
        k = dict(team=team, tc=tc, side=side, res=res, kicker=kicker, dside=dside, slow=slow,
                 keeper=keeper or s.keepers.get(other(team)), tplace=tc - max(appear, .6) - .2, quick=appear < .3)
        f = slow
        k['tg'] = tc + .33 * f
        if res == 'post_back': k['tp'], k['tb'], k['tn'] = tc + .3 * f, tc + .55 * f, tc + .85 * f; k['tg'] = k['tn']
        s.kicks.append(k)
        if tag: s.tags.append((tc - appear, tc + .6, kicker, tag))
        if res in ('goal', 'post_back') and score: s.goal_at(k['tg'], team)
        return k

    def ball_at(s, t):
        out = []
        for k in s.kicks:
            tc, side, f = k['tc'], k['side'], k['slow']
            if t < (tc - .3 if k.get('quick') else k['tplace']) or t > k.get('tend', tc + 1.6 * f + .6): continue
            a = clamp((t - k['tplace']) / .25)
            if t < tc: out.append((SPOT[0], SPOT[1], 0, a)); continue
            r = k['res']; tg = k['tg']
            if r in ('goal',):
                if t < tg: kf = prog(t, tc, tg); tx, ty = target(side); out.append((lerp(SPOT[0], tx, E.out(kf)), lerp(SPOT[1], ty, E.out(kf)), math.sin(math.pi * kf) * .6, 1))
                else: tx, ty = target(side); fd = (.12, .26) if k.get('quick') else (.8, 1.1); out.append((tx, ty - 6 * clamp((t - tg) / .2), 0, 1 - prog(t, tg + fd[0], tg + fd[1])))
            elif r in ('save', 'early_save'):
                kx = GL + 4 + (30 if r == 'early_save' else 0)
                t1 = tc + .28 * f
                if t < t1: kf = prog(t, tc, t1); out.append((lerp(SPOT[0], CX + side * 44, E.out(kf)), lerp(SPOT[1], kx, E.out(kf)), math.sin(math.pi * kf) * .4, 1))
                else:
                    kf = prog(t, t1, t1 + .55 * f); out.append((lerp(CX + side * 44, CX + side * 170, E.out(kf)), lerp(kx, kx + 70, E.out(kf)), math.sin(math.pi * kf) * .5, 1 - prog(t, t1 + .9 * f, t1 + 1.2 * f)))
            elif r == 'post_back':
                post = (CX + side * (GOAL_W / 2 - 3), GL + 1); backp = (CX + side * 26, GL + 18); net = (CX + side * 22, GL - NET_D * .5)
                if t < k['tp']: kf = prog(t, tc, k['tp']); out.append((lerp(SPOT[0], post[0], E.out(kf)), lerp(SPOT[1], post[1], E.out(kf)), math.sin(math.pi * kf) * .5, 1))
                elif t < k['tb']: kf = prog(t, k['tp'], k['tb']); out.append((lerp(post[0], backp[0], kf), lerp(post[1], backp[1], kf), 0, 1))
                elif t < k['tn']: kf = prog(t, k['tb'], k['tn']); out.append((lerp(backp[0], net[0], E.out(kf)), lerp(backp[1], net[1], E.out(kf)), 0, 1))
                else: out.append((net[0], net[1], 0, 1 - prog(t, k['tn'] + 1.6, k['tn'] + 2.0)))
            elif r == 'post_out':
                post = (CX + side * (GOAL_W / 2 - 3), GL + 1); t1 = tc + .3 * f
                if t < t1: kf = prog(t, tc, t1); out.append((lerp(SPOT[0], post[0], E.out(kf)), lerp(SPOT[1], post[1], E.out(kf)), math.sin(math.pi * kf) * .5, 1))
                else: kf = prog(t, t1, t1 + .9 * f); out.append((lerp(post[0], post[0] + side * 160, E.out(kf)), lerp(post[1], post[1] + 90, E.out(kf)), math.sin(math.pi * kf) * .3, 1 - prog(t, t1 + 1.6 * f, t1 + 2.0 * f)))
            elif r == 'over':
                t1 = tc + .5 * f; ex, ey = CX + side * 34, GL - NET_D - 70
                kf = prog(t, tc, t1); out.append((lerp(SPOT[0], ex, E.out(kf)), lerp(SPOT[1], ey, E.out(kf)), math.sin(math.pi * min(kf, .5)) * 1.8 + (1 - math.sin(math.pi * min(kf, .5))) * 0, 1 - prog(t, t1 - .05, t1 + .25)))
        return out

    def bulge_at(s, t):
        for k in s.kicks:
            tg = k['tg']
            if k['res'] in ('goal', 'post_back') and tg <= t < tg + 1.4:
                if k['res'] == 'goal': tx, ty = target(k['side'])
                else: tx, ty = CX + k['side'] * 22, GL - NET_D * .5
                return (tx, ty, math.exp(-(t - tg) * 3.2) * abs(math.cos((t - tg) * 9)))
        return None

    def dive_of(s, a, t):
        for k in s.kicks:
            if k['keeper'] is a:
                tc, f = k['tc'], k['slow']
                if tc - .1 <= t < tc + 2.0 * f:
                    d = prog(t, tc + .05 * f, tc + .38 * f) * (1 - prog(t, tc + 1.3 * f, tc + 1.7 * f))
                    if d > 0: return d, k['dside']
        return 0, 1

    def auto_keepers(s, swap_walk=1.2):
        """goleiro de quem defende na linha e o outro na quina da área; trocam entre as cobranças"""
        ks = sorted(s.kicks, key=lambda k: k['tc'])
        for i, k in enumerate(ks):
            if i == 0: continue
            p = ks[i - 1]
            dn, dp = other(k['team']), other(p['team'])
            if dn == dp: continue
            t0, t1 = p['tc'] + 1.0 * p['slow'], k['tc'] - .55
            a_in, a_out = s.keepers[dn], s.keepers[dp]
            if t1 - t0 >= swap_walk:
                a_in.at(t0, *CORNER[dn]).at(t1, *GK_LINE); a_out.at(t0, *GK_LINE).at(t1, *CORNER[dp])
            else:   # troca rápida: some e aparece
                m = (t0 + t1) / 2
                a_in.at(m - .001, *CORNER[dn]).at(m, *GK_LINE); a_out.at(m - .001, *GK_LINE).at(m, *CORNER[dp])
                for a in (a_in, a_out): a.akeys = a.akeys + [(m - .14, 1), (m - .02, 0), (m + .02, 0), (m + .14, 1)]

    # ---------- câmera ----------
    def cam_to(s, t0, t1, cx, cy, z):
        s.cam.append((t0, None, None, None)); s.cam.append((t1, cx, cy, z))
    def rot_to(s, t0, t1, a): s.rot.append((t0, t1, a))
    def rotation(s, t):
        r = 0
        for (t0, t1, a) in sorted(s.rot):
            if t >= t1: r = a
            elif t > t0: r = lerp(r, a, E.inOut(prog(t, t0, t1)))
        return r
    def camera(s, t):
        keys = [s.cam[0]]
        for c in s.cam[1:]:
            if c[1] is None: keys.append((c[0], *keys[-1][1:]))
            else: keys.append(c)
        keys.sort(key=lambda c: c[0])
        if t <= keys[0][0]: return keys[0][1:]
        for a, b in zip(keys, keys[1:]):
            if a[0] <= t < b[0]:
                k = E.inOut(prog(t, a[0], b[0])); return tuple(lerp(a[i], b[i], k) for i in (1, 2, 3))
        return keys[-1][1:]

    # ---------- marcas ----------
    def check(s, a, t, n=1): s.checks.setdefault(a, []).append((t, n))
    def dim(s, a, t, to=.5): a.akeys = sorted(a.akeys + [(t, a.alpha(t) if a.akeys else 1), (t + .25, to)])

    # ---------- quadro ----------
    def frame(s, t):
        g = cards.ctx; ag.MAIN.clear(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1
        cx, cy, z = s.camera(t)
        g.save(); g.translate(960, 540); rr = s.rotation(t)
        if rr: g.rotate(rr)
        g.scale(z, z); g.translate(-cx, -cy)
        g.save(); g.scale(1 / ag.SS, 1 / ag.SS); g.drawImage(ag.BG, 0, 0); g.restore()
        for f in s.pre: f(g, t)
        lastg = max([k['tg'] for k in s.kicks if k['res'] in ('goal', 'post_back') and k['tg'] <= t] or [-9])
        sh = .5 + .5 * math.sin(t * 1.9) + .35 * math.exp(-(t - lastg) * 1.5) * math.sin((t - lastg) * 6)
        g.save(); g.globalAlpha = clamp(sh); g.scale(1 / ag.SS, 1 / ag.SS); g.drawImage(ag.CROWD, 0, 0); g.restore()
        ag.draw_net(g, s.bulge_at(t))
        balls = s.ball_at(t)
        for (bx, by, h, al) in balls:
            if h <= .3 and al > 0: ag.draw_ball(g, bx, by, h, al)
        items = []
        for a in s.actors:
            if a.alpha(t) <= 0: continue
            x, y, _ = a.pos(t); hd, dist = a.moving(t)
            gk_line = a.kind == 'gk' and y < GL + 60 and abs(x - CX) < 120
            ang = hd if hd is not None else (getattr(a, 'face', None) if getattr(a, 'face', None) is not None else (math.pi / 2 if gk_line else -math.pi / 2))
            sway = math.sin(dist / 6 + a.ph) * .14 if hd is not None else math.sin(t * 2.3 + a.ph) * .05
            sk = getattr(a, 'shake', 0); st = getattr(a, 'shake_t', (0, 0))
            if sk and st[0] <= t < st[1]: x += math.sin(t * 31 + a.ph) * sk; sway += math.sin(t * 27) * .06
            dc = getattr(a, 'dance', None)
            if dc and dc[0] <= t < dc[1]: x += math.sin((t - dc[0]) * 7.5) * 16 * min(1, (t - dc[0]) / .3, (dc[1] - t) / .3); sway += math.sin(t * 15) * .25
            items.append((y, a, x, ang, sway))
        for y, a, x, ang, sway in sorted(items, key=lambda q: q[0]):
            dive, dside = s.dive_of(a, t) if a.kind == 'gk' else (0, 1)
            draw_char(g, x, y, a, t, ang, sway, dive, dside, None)
        for (bx, by, h, al) in balls:
            if h > .3 and al > 0: ag.draw_ball(g, bx, by, h, al)
        for f in s.post: f(g, t)
        # cartões levantados pelo juiz e cartões sobre a cabeça
        for (t0, t1, col, who) in s.refcards:
            if t0 <= t < t1:
                rx, ry, _ = s.ref.pos(t); k = E.out(prog(t, t0, t0 + .25)) * (1 - prog(t, t1 - .25, t1))
                g.save(); g.translate(rx + 10, ry - 12 - 14 * k); g.rotate(-.2); g.globalAlpha = k
                g.fillStyle = col; g.fillRect(-6, -9, 12, 18); g.strokeStyle = C['white']; g.lineWidth = 1.4; g.strokeRect(-6, -9, 12, 18); g.restore()
        for (t0, t1, col, a) in s.cardsev:
            if t0 <= t < t1 and a.alpha(t) > 0:
                x, y, _ = a.pos(t); k = clamp((t - t0) / .3); sc = .4 + .6 * E.out(k)
                g.save(); g.globalAlpha = a.alpha(t) * (1 - prog(t, t1 - .3, t1)); g.translate(x + 7, y - 22 - 5 * k); g.rotate(.18); g.scale(sc, sc)
                g.fillStyle = col; g.fillRect(-4.5, -6.5, 9, 13); g.strokeStyle = C['white']; g.lineWidth = 1.2; g.strokeRect(-4.5, -6.5, 9, 13); g.restore()
        # visto de quem já bateu
        for a, lst in s.checks.items():
            n = 0; t0 = None
            for (tc, nn) in lst:
                if t >= tc: n = nn; t0 = tc
            if not n or a.alpha(t) <= 0: continue
            x, y, _ = a.pos(t); k = E.out(clamp((t - t0) / .3)) if t0 > -1e8 else 1
            for j in range(n):
                drawcheck(g, x - 7 * (n - 1) + 14 * j, y - 21, k)
        for (t0, t1, a) in s.rings:
            if t0 <= t < t1:
                x, y, _ = a.pos(t); k = E.out(prog(t, t0, t0 + .3)) * (1 - prog(t, t1 - .3, t1))
                g.save(); g.globalAlpha = k * (.65 + .35 * math.sin((t - t0) * 6)); g.strokeStyle = C['white']; g.lineWidth = 2.2
                g.beginPath(); g.arc(x, y + 2, 20 + 2 * math.sin((t - t0) * 6), 0, 2 * math.pi); g.stroke(); g.restore()
        for (t0, t1, a, s_) in s.bubbles:
            if t0 <= t < t1:
                x, y, _ = a.pos(t); k = E.out(prog(t, t0, t0 + .3)) * (1 - prog(t, t1 - .25, t1))
                g.save(); g.globalAlpha = k; g.fillStyle = C['white']; g.beginPath(); g.arc(x + 18, y - 30, 12, 0, 2 * math.pi); g.fill()
                g.beginPath(); g.moveTo(x + 9, y - 22); g.lineTo(x + 4, y - 13); g.lineTo(x + 15, y - 20); g.fill()
                txtMid(s_, x + 18, y - 30, {'size': 17, 'color': C['black'], 'align': 'center'}); g.restore()
        g.restore()
        # rótulos de posição em tela (não escalam)
        for (t0, t1, a, lab) in s.tags:
            if t0 <= t < t1 and a.alpha(t) > 0:
                x, y, _ = a.pos(t); sx, sy = 960 + (x - cx) * z, 540 + (y - cy) * z
                k = E.out(prog(t, t0, t0 + .25)) * (1 - prog(t, t1 - .2, t1))
                o = {'size': 34, 'font': 'Bebas Neue', 'ls': 4}; w = jround(measure(lab, o) + 30); hh = 48
                bx, by = jround(sx - w / 2), jround(sy + 34)
                g.save(); g.globalAlpha = k; g.fillStyle = 'rgba(10,9,8,.82)'; g.fillRect(bx, by, w, hh)
                g.strokeStyle = C['white']; g.lineWidth = 2; g.strokeRect(bx, by, w, hh)
                txtMid(lab, bx + w / 2, by + hh / 2, {**o, 'color': C['white']}); g.restore()
        for f in s.hud: f(g, t)
        if getattr(s, 'show_label', True): ag.label(g)
        if getattr(s, 'show_score', True):
            ag.PANEL = getattr(s, 'panel', {}); sa = s.score_alpha(t) if hasattr(s, 'score_alpha') else 1
            if sa > 0:
                g.save()
                if sa < 1: g.beginPath(); g.rect(0, 600, 60 + 1100 * E.inOut(sa), 480); g.clip()   # entra da esquerda, como os cards
                sc_, ch = s.score_at(t); ag.score_panel(g, t, sc_, ch); g.restore()
        for f in getattr(s, 'top', []): f(g, t)
        return ag.MAIN.rgba()[..., :3]

    def finalize(s):
        for a in s.actors:
            a.keys.sort(key=lambda k: k[0]); a.akeys.sort(key=lambda k: k[0])

    def render(s, out, stills=None):
        s.finalize(); ag.setup(); global CUR; CUR = s
        if stills:
            from PIL import Image as PImg
            for t in stills: PImg.fromarray(s.frame(t)).save(out.replace('.png', '') + f'_{t:.2f}.png')
            return
        n = jround((s.T1 - s.T0) * FPS)
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'medium', out], stdin=subprocess.PIPE)
        import multiprocessing as mp
        with mp.get_context('fork').Pool(4) as pool:
            for b in pool.imap(_work, [s.T0 + i / FPS for i in range(n)], chunksize=2): ff.stdin.write(b)
        ff.stdin.close(); ff.wait(); print('done', out, n)

CUR = None
def _work(t): return np.ascontiguousarray(CUR.frame(t)).tobytes()

def drawcheck(g, x, y, k):
    g.save(); g.globalAlpha = k; g.translate(x, y); s = .6 + .4 * E.out(k); g.scale(s, s)
    g.fillStyle = C['white']; g.beginPath(); g.arc(0, 0, 8, 0, 2 * math.pi); g.fill()
    g.strokeStyle = C['black']; g.lineWidth = 2.4; g.lineCap = 'round'; g.lineJoin = 'round'
    g.beginPath(); g.moveTo(-4, 0); g.lineTo(-1, 3.5); g.lineTo(4.5, -3.5); g.stroke(); g.restore()
