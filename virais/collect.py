import sys, json, base64, concurrent.futures as cf, time
sys.path.insert(0, sys.path[0])
import ytsearch as y
def P(*b): return base64.b64encode(bytes(b)).decode()
PARAMS = {
 'long_week':  P(8,3,0x12,4,8,3,0x10,1),
 'long_today': P(8,3,0x12,4,8,2,0x10,1),
 'short_week': P(0x12,4,8,3,0x10,9),
 'short_today':P(0x12,4,8,2,0x10,9),
}
Q = {
 'pt': (('pt','BR'), ['futebol','futebol brasileiro','flamengo','palmeiras','corinthians','são paulo fc','vasco','grêmio','internacional','santos neymar','cruzeiro','atlético mineiro','botafogo','fluminense','várzea','futsal','golaço','brasileirão','libertadores','seleção brasileira','futebol engraçado','desafio de futebol','torcida','futebol portugal benfica porto sporting','jogador de futebol']),
 'en': (('en','GB'), ['football','soccer','premier league','messi','ronaldo','football challenge','football funny','arsenal','manchester united','liverpool','chelsea','manchester city','tottenham','champions league','world cup','footballer','football fans','sunday league','soccer skills challenge','goalkeeper','football story','mls','grassroots football','football tiktok','football edit']),
 'es': (('es','ES'), ['fútbol','futbol','real madrid','barcelona','messi','liga mx','boca juniors','river plate','selección argentina','américa','chivas','laliga','atlético de madrid','futbol chistoso','reto de futbol','golazo','hinchas','futbol argentino','futbol mexicano','futbol colombiano','copa libertadores','lamine yamal','futbolista','portero','futbol callejero']),
 'it': (('it','IT'), ['calcio','serie a','juventus','inter','milan','napoli','roma','lazio','atalanta','fiorentina','calciatore','tifosi','calcio divertente','sfida calcio','nazionale italiana','gol pazzesco','portiere','calcio storie','calcetto','champions league italia','fantacalcio','allenatore','derby','calcio meme','calcio balilla']),
 'fr': (('fr','FR'), ['football','foot','ligue 1','psg','om marseille','mbappé','équipe de france','ol lyon','losc','rc lens','footballeur','supporters','foot drôle','défi foot','but incroyable','gardien','foot amateur','city stade','football africain','ligue des champions','foot histoire','dembélé','monaco','nice ogc','foot meme']),
}
# Segunda rodada (--extra): mais termos em italiano e francês, onde a primeira busca achou poucos canais pequenos.
EXTRA = {
 'it': (('it','IT'), ['calcio shorts','serie a shorts','tifosi juve','tifosi inter','tifosi milan','tifosi napoli','curva sud','stadio','calcio dilettanti','terza categoria','calcio femminile','pallone','allenamento calcio','skills calcio','sfida rigori','traversa challenge','calcio scherzi','calciatori interviste','mercato calcio','calcio news','conte napoli','spalletti juventus','chivu inter','allegri milan','gasperini roma','italia mondiali','scommesse calcio','calcio anni 90','leggende calcio','commentatore calcio']),
 'fr': (('fr','FR'), ['foot shorts','ligue 1 shorts','supporters psg','supporters om','ultras','stade vélodrome','parc des princes','foot de quartier','five foot','foot féminin','entraînement foot','skills foot','défi penalty','crossbar challenge','blague foot','interview footballeur','mercato foot','actu foot','luis enrique psg','de zerbi om','deschamps','zidane','équipe de france coupe du monde','algérie foot','maroc foot','sénégal foot','côte d\'ivoire foot','foot belgique','foot suisse','légendes du foot']),
}
if '--extra' in sys.argv: Q = EXTRA
jobs=[]
for lang,((hl,gl),qs) in Q.items():
    for q in qs:
        for k,p in PARAMS.items():
            pages = 5 if 'week' in k else 3
            jobs.append((lang,q,k,p,hl,gl,pages))
out={}
def run(j):
    lang,q,k,p,hl,gl,pages=j
    for att in range(3):
        try: return j, y.search(q,p,hl,gl,pages)
        except Exception as e: time.sleep(2+att*3)
    return j, []
n=0
with cf.ThreadPoolExecutor(8) as ex:
    for j,res in ex.map(run,jobs):
        n+=1
        lang,q,k=j[0],j[1],j[2]
        for r in res:
            e=out.setdefault(r['id'],{**r,'hits':[]})
            if r.get('views') and (not e.get('views') or r['views']>e['views']): e['views']=r['views']
            for f in ('channel','channel_id','published'):
                if r.get(f) and not e.get(f): e[f]=r[f]
            e['hits'].append([lang,q,k])
        if n%50==0: print(n,len(jobs),len(out),flush=True)
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False)
print('done',len(out), sum(1 for v in out.values() if (v.get('views') or 0)>=150000))
