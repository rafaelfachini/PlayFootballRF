# Final imaginária e jogo hipotético vistos de cima (vídeo do campeão rebaixado, Claude_Duet 13). Regras: REGRAS_SIMULACAO.md.
# Usa o módulo pronto mg/simulacao/scripts/anim_jogo.py; aqui ficam só os elencos, os movimentos e os tempos (os da narração).
#
#   python3 mg/simulacao/exemplos/jogo_final_imaginaria.py final saida.mp4             (rodar da raiz do repositório)
#   python3 mg/simulacao/exemplos/jogo_final_imaginaria.py final quadro.png 11.2,12    (só os quadros nesses tempos)
#
# Situações hipotéticas: o adversário da final não tem nome, e o jogo com o Operário é a piada do narrador.
import os, sys, math
RAIZ = os.environ.get('SIM_MOTOR', os.path.join(os.getcwd(), 'mg', 'simulacao', 'scripts'))
sys.path.insert(0, RAIZ)
import anim_jogo as aj
from anim_jogo import Sim, times, relogio, CX, GL, MID, tagbox, label_tl, E, prog, C, clamp, lerp, jround, txtMid, measure, W, H

T = {k: float(v) for k, v in (a.split('=') for a in os.environ.get('SIM_T', '').split(',') if a)}   # tempos da fala (EDL)
VERMELHO, BRANCO, PRETO = '#c4161c', '#f6f2ea', '#141210'

def selo(texto):
    return lambda g, t: label_tl(g, texto, 1, y=60)

def faixa_noite(g, t):
    """jogo de noite: o gramado escurece e sobram os quatro focos dos refletores (sem piscar)"""
    g.save(); g.fillStyle = 'rgba(6,9,18,.34)'; g.fillRect(-400, -400, 3000, 2600); g.restore()

def refletores(g, t):
    for i, (x, y) in enumerate(((CX - 640, GL - 10), (CX + 640, GL - 10), (CX - 640, MID - 120), (CX + 640, MID - 120))):
        r = 560; gr = g.createRadialGradient(x, y, 0, x, y, r)
        for p, a in ((0, .26), (.3, .15), (.65, .05), (1, 0)): gr.addColorStop(p, f'rgba(255,243,214,{a})')
        g.save(); g.globalAlpha = .92 + .08 * math.sin(t * .9 + i); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 2 * math.pi); g.fill(); g.restore()

def comemora(s, quem, t, ponto, resto, passo=26):
    """depois do gol: o autor corre para o ponto e os companheiros chegam em volta dele"""
    x, y, _ = quem.pos(t); quem.at(t, x, y); quem.at(t + 1.1, *ponto)
    for i, a in enumerate(resto):
        x, y, _ = a.pos(t + .15); an = math.pi * (.15 + .7 * i / max(1, len(resto) - 1))
        a.at(t + .15 + i * .05, x, y); a.at(t + 1.25 + i * .08, ponto[0] + math.cos(an) * passo * 1.7, ponto[1] + math.sin(an) * passo * 1.5)

def leva(a, t0, x0, y0, t1, x1, y1): a.at(t0, x0, y0); a.at(t1, x1, y1); return a

def final():
    """"O United vence a Champions": final imaginária, gol do United nos acréscimos"""
    t0, t1 = T.get('t0', 10.04), T.get('t1', 13.0)
    times(casa=dict(shirt=VERMELHO, num=BRANCO, gk='#2f6b3a'), fora=dict(shirt=BRANCO, num=PRETO, gk='#e0a92b'))
    s = Sim(t0, t1); tg = t0 + (t1 - t0) * .42
    gk = s.actor('fora', 1, CX - 6, GL + 16, 'gk')
    B = s.actor('casa', 8, CX + 210, GL + 380); M = s.actor('casa', 19, CX - 40, GL + 330); O = [s.actor('casa', n, x, y) for n, x, y in ((10, CX - 250, GL + 300), (16, CX + 30, GL + 520), (7, CX + 330, GL + 300))]
    D = [s.actor('fora', n, x, y) for n, x, y in ((4, CX - 90, GL + 215), (5, CX + 80, GL + 205), (3, CX - 260, GL + 215), (2, CX + 270, GL + 230), (6, CX + 40, GL + 400))]
    leva(B, t0, CX + 210, GL + 380, tg - .55, CX + 190, GL + 330); leva(M, t0, CX - 40, GL + 330, tg - .3, CX - 8, GL + 232)
    leva(O[0], t0, CX - 250, GL + 300, tg, CX - 190, GL + 210); leva(O[2], t0, CX + 330, GL + 300, tg, CX + 260, GL + 170)
    for d, (dx, dy) in zip(D, ((44, -30), (-10, -10), (50, -20), (-40, -20), (-20, -60))): x, y, _ = d.pos(t0); leva(d, t0, x, y, tg - .1, x + dx, y + dy)
    s.holder0 = B; s.pas(tg - .85, .5, B, M, lob=.7); s.chute(tg - .3, .3, M, 1, gk)
    comemora(s, M, tg + .12, (CX + 60, GL + 300), [B, O[0], O[1], O[2]])
    s.score = dict(h='MAN. UNITED', a='RIVAL', goals=[(tg, 'h')], pre='FINAL IMAGINÁRIA • ', clock=relogio(92 * 60 + 40, [(t0, 92 * 60 + 40, 'linear')]))
    s.hud.append(selo('SIMULAÇÃO'))
    s.cam_key(t0, CX - 60, GL + 235, 1.95).cam_key(tg, CX - 40, GL + 170, 2.25).cam_key(t1 + .1, CX - 20, GL + 215, 2.35)
    return s

def operario():
    """"ia jogar contra o Operário numa terça-feira à noite lá em Ponta Grossa. Acho que a sensação seria tipo essa": o gol do Operário"""
    t0, t1 = T.get('t0', 205.09), T.get('t1', 213.45); tn = T.get('nome', 207.2); tq = T.get('terca', 208.9); tp = T.get('ponta', 210.0); ts = T.get('sens', 211.05)
    times(casa=dict(shirt=BRANCO, num=PRETO, gk='#e0a92b'), fora=dict(shirt=VERMELHO, num=BRANCO, gk='#2f6b3a'))
    s = Sim(t0, t1); tg = ts + .55
    gk = s.actor('fora', 1, CX, GL + 18, 'gk')
    P = {n: s.actor('casa', n, x, y) for n, x, y in ((5, CX - 120, MID - 130), (8, CX + 150, MID - 210), (7, CX + 420, GL + 470), (9, CX - 10, GL + 420), (11, CX - 380, GL + 440), (10, CX + 60, GL + 560))}
    U = {n: s.actor('fora', n, x, y) for n, x, y in ((8, CX + 30, MID - 260), (16, CX - 220, GL + 480), (5, CX - 110, GL + 260), (6, CX + 100, GL + 250), (3, CX - 340, GL + 300), (2, CX + 340, GL + 320), (10, CX + 260, GL + 560))}
    # troca de passes do Operário, com o United correndo atrás
    seq = [(t0 + .5, P[5], P[8]), (t0 + 1.7, P[8], P[10]), (t0 + 2.9, P[10], P[11]), (t0 + 4.0, P[11], P[5]), (t0 + 4.9, P[5], P[7])]
    s.holder0 = P[5]
    for t, a, b in seq: s.pas(t, .62, a, b)
    leva(P[7], t0, CX + 420, GL + 470, t0 + 5.5, CX + 330, GL + 330); leva(P[9], t0, CX - 10, GL + 420, tg - .3, CX + 10, GL + 190)
    leva(P[11], t0, CX - 380, GL + 440, tg - .1, CX - 210, GL + 215); leva(P[10], t0 + 3, CX + 60, GL + 560, tg, CX - 40, GL + 330)
    for n, pts in {8: ((t0 + 1.2, CX + 120, MID - 300), (t0 + 2.6, CX + 40, GL + 520), (tg, CX + 90, GL + 380)), 16: ((t0 + 1.5, CX - 120, GL + 500), (t0 + 3.6, CX - 300, GL + 440), (tg, CX - 130, GL + 330)),
                   5: ((t0 + 4.5, CX - 90, GL + 250), (tg, CX - 60, GL + 190)), 6: ((t0 + 4.6, CX + 120, GL + 250), (tg, CX + 90, GL + 185)), 3: ((t0 + 4.4, CX - 320, GL + 290), (tg, CX - 230, GL + 200)),
                   2: ((t0 + 4.8, CX + 320, GL + 300), (tg - .4, CX + 290, GL + 280)), 10: ((t0 + 2.4, CX + 180, GL + 500), (tg, CX + 180, GL + 400))}.items():
        x, y, _ = U[n].pos(t0); U[n].at(t0, x, y)
        for t, x, y in pts: U[n].at(t, x, y)
    s.pas(tg - .95, .62, P[7], P[9], lob=.8); s.chute(tg - .3, .3, P[9], -1, gk)
    comemora(s, P[9], tg + .15, (CX - 120, GL + 300), [P[11], P[10], P[8], P[7]])
    s.pre.append(faixa_noite); s.pre.append(refletores)
    s.score = dict(h='OPERÁRIO', a='MAN. UNITED', goals=[(tg, 'h')], pre='SEGUNDA DIVISÃO • ', clock=relogio(88 * 60 + 5, [(t0, 88 * 60 + 5, 'linear')]))
    s.hud.append(selo('SIMULAÇÃO'))
    def etiquetas(g, t):          # TERÇA-FEIRA À NOITE / PONTA GROSSA, no canto de cima à direita, entrando com a fala
        for tt, txt_, y in ((tq, 'TERÇA-FEIRA À NOITE', 60), (tp, 'PONTA GROSSA', 158)):
            k = E.out(prog(t, tt, tt + .25))
            if k <= 0: continue
            o = {'size': 58, 'font': 'Bebas Neue', 'ls': 5}; w = jround(measure(txt_, o) + 52); x = W - 90 - w
            g.save(); g.globalAlpha = k; g.fillStyle = C['white']; g.fillRect(x, y, w, 84); txtMid(txt_, x + w / 2, y + 42, {**o, 'color': C['black']}); g.restore()
    s.hud.append(etiquetas)
    s.cam_key(t0, CX - 20, MID - 330, 1.72).cam_key(t0 + 4.6, CX + 10, GL + 400, 1.72).cam_key(tg, CX - 20, GL + 205, 2.0).cam_key(t1 + .1, CX - 60, GL + 235, 2.2)
    return s

if __name__ == '__main__':
    s = dict(final=final, operario=operario)[sys.argv[1]]()
    aj.render(s, sys.argv[2], [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None)
