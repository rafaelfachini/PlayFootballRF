import json
a=json.load(open('build/mapa_v1.json')); b=json.load(open('build/mapa.json')); c0=json.load(open('crops_v1.json')); c1=json.load(open('crops.json'))
print('recortes mudaram:',{k:(c0.get(k),c1.get(k)) for k in set(c0)|set(c1) if c0.get(k)!=c1.get(k)})
A=[s for s in a['shots'] if s['i']!=146]; B=b['shots']; f=lambda t:round(t*30); n=0; print(len(A),len(B))
for x,y in zip(A,B):
    d=0 if x['i']<146 else 100
    if not(abs(f(x['t'])-d-f(y['t']))<1 and x['cut']==y['cut'] and x['ss']==y['ss'] and x['slow']==y['slow'] and x['crop']==y['crop']): print(' cena',x['i'],x['cut'],x['ss'],f(x['t'])-d,'->',y['cut'],y['ss'],f(y['t']),'dur',f(y['end'])-f(y['t'])); n+=1
    elif f(x['end'])-(0 if x['i']<146 else 100)!=f(y['end']): print(' fim',x['i'],f(x['end'])-(0 if x['i']<146 else 100),f(y['end']))
j=0
for c in a['cards']:
    if c['type']=='A.lower' and abs(c['t0']-493.9)<.3: print('card removido:',c['type'],round(c['t0'],2)); continue
    y=b['cards'][j]; j+=1; d=0 if c['t0']<493.7 else 100/30
    if c['type']!=y['type'] or abs(c['t0']-d-y['t0'])>.017 or abs(c['t1']-d-y['t1'])>.017: print('card difere',c,y)
print('cards',j,len(b['cards']))
