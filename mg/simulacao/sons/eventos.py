# Exporta os eventos de som das cenas animadas (tempos internos de cada cena).
import sys, json
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import anim_cenas as A
import anim_cenas2 as A2
out = {}
ALL = dict(A.SCENES); ALL.update(A2.SCENES)
for name, fn in ALL.items():
    s = fn(); ev = []
    prev = -1e9
    every = getattr(s, 'sfx_every', 1)
    for ik, k in enumerate(sorted(s.kicks, key=lambda k: k['tc'])):
        if ik % every: continue
        f = k['slow']; feat = k['tc'] - prev >= 1.6; prev = k['tc']
        if feat: ev.append((k['tc'] - .75, 'whistle_short'))
        ev.append((k['tc'], 'kick'))
        r = k['res']
        if r == 'goal': ev.append((k['tg'], 'net'))
        elif r in ('save', 'early_save'): ev.append((k['tc'] + .28 * f, 'save'))
        elif r == 'post_back': ev += [(k['tp'], 'post'), (k['tb'], 'save'), (k['tn'], 'net')]
        elif r == 'post_out': ev.append((k['tc'] + .3 * f, 'post'))
    for (t0, t1, col, who) in s.refcards: ev.append((t0, 'whistle'))
    for (t0, t1, a, s_) in s.bubbles:
        if s_ in ('!', 'X'): ev.append((t0, 'whistle'))
    ev += [tuple(e) for e in getattr(s, 'sfx', [])]
    ev = sorted(e for e in ev if e)
    ded = []
    for e in ev:
        if e[1].startswith('whistle') and any(d[1].startswith('whistle') and e[0]-d[0] < .9 for d in ded): continue
        ded.append(e)
    ev = ded
    out[name] = dict(T0=s.T0, T1=s.T1, ev=ev)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eventos.json'), 'w'), indent=0)
for n, d in out.items(): print(n, d['T0'], len(d['ev']), d['ev'][:6])
