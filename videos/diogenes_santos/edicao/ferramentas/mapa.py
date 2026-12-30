"""Mapa card -> arquivo renderizado (mesma conta do motor). Grava build/mapa.json"""
import sys,os,json
def mapa(edlp='edl_diogenes.py'):
    src=open('scripts/montar_video.py').read().split('def render_card')[0]
    sys.argv=['x',edlp,'build/diogenes.mp4','--sheet-only']; g={'__name__':'m','__file__':os.path.abspath('scripts/montar_video.py')}
    sys.path.insert(0,'scripts'); exec(compile(src,'mv','exec'),g); e=g['edl']; o=[]
    for i,s in enumerate(g['shots']):
        if s['k']=='card': o.append(dict(t0=s['t'],t1=s['end'],type=s['p']['type'],ov=0,f=g['card_file'](s['params'],False),p=s['params']))
    for c in e.OVER: o.append(dict(t0=c['t0'],t1=c['t1'],type=c['p']['type'],ov=1,f=g['card_file'](c['params'],True),p=c['params']))
    o.sort(key=lambda x:x['t0']); sh=[dict(i=i,t=s['t'],end=s['end'],k=s['k'],cut=s.get('cut'),ss=s.get('ss'),slow=s.get('slow'),crop=s.get('crop')) for i,s in enumerate(g['shots'])]
    json.dump(dict(cards=o,shots=sh),open('build/mapa.json','w'),default=str,ensure_ascii=False); return o,sh
if __name__=='__main__':
    o,sh=mapa(); print(len(o),sum(os.path.exists(c['f']) for c in o),'cards prontos;',len(sh),'cenas')
