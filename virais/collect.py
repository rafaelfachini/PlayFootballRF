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
# Terceira rodada (--longos): só vídeos longos (sem Shorts), com termos de formatos longos (react, podcast, análise, vlog…).
LONGOS = {
 'pt': (('pt','BR'), ['react futebol','reagindo futebol','podcast futebol','resenha futebol','análise tática','notícias do flamengo','notícias do palmeiras','notícias do corinthians','notícias do são paulo','notícias do vasco','notícias do grêmio','notícias do inter','notícias do cruzeiro','notícias do atlético mineiro','notícias do botafogo','notícias do santos','mercado da bola','vlog estádio','ida ao estádio','torcedor no estádio','futebol de várzea jogo completo','desafio futebol youtuber','pelada','história do futebol','curiosidades futebol','documentário futebol','entrevista jogador','coletiva técnico','seleção brasileira convocação','final libertadores 2026']),
 'en': (('en','GB'), ['football reaction','fan reaction','football podcast','tactical analysis','football news today','transfer news','matchday vlog','stadium vlog','away day vlog','sunday league match','football documentary','football history','premier league predictions','fantasy premier league','arsenal fan reaction','man united fan reaction','liverpool fan reaction','chelsea fan reaction','man city fan reaction','tottenham fan reaction','newcastle fan reaction','mls fans','usmnt','world cup 2026 preview','football quiz','football debate','ranking footballers','youtuber football match','grassroots football vlog','non league football']),
 'es': (('es','MX'), ['reacción futbol','reaccionando futbol','podcast futbol','análisis táctico','noticias del américa','noticias de chivas','noticias de boca','noticias de river','noticias del real madrid','noticias del barcelona','mercado de fichajes','vlog estadio','previa partido','futbol amateur partido completo','documental futbol','historia del futbol','debate futbol','liga mx noticias','selección mexicana','selección argentina noticias','futbol colombiano noticias','futbol chileno','futbol peruano','futbol uruguayo','reto futbol youtubers','curiosidades futbol','entrevista futbolista','rueda de prensa','kings league','copa del mundo 2026']),
 'it': (('it','IT'), ['reazione calcio','reaction juve','reaction inter','reaction milan','reaction napoli','podcast calcio','analisi tattica','notizie juventus','notizie inter','notizie milan','notizie napoli','notizie roma','calciomercato oggi','vlog stadio','trasferta tifosi','partita amatoriale','documentario calcio','storia del calcio','dibattito calcio','pagelle','conferenza stampa','intervista calciatore','serie b','calcio femminile serie a','sfida youtuber calcio','curiosità calcio','classifica serie a','pronostici serie a','fantacalcio consigli','nazionale italiana notizie']),
 'fr': (('fr','FR'), ['réaction foot','réaction psg','réaction om','podcast foot','analyse tactique','actu psg','actu om','actu ol','mercato psg','mercato om','vlog stade','déplacement supporters','match amateur foot','documentaire foot','histoire du foot','débat foot','après match','conférence de presse','interview footballeur','ligue 2','foot féminin d1','défi youtubeurs foot','anecdotes foot','classement ligue 1','pronostics ligue 1','équipe de france actu','foot algérien actu','foot marocain actu','foot africain actu','coupe du monde 2026']),
}
# Quarta rodada (--longos2): mais termos de vídeos longos, com ênfase em inglês, italiano e francês.
LONGOS2 = {
 'pt': (('pt','BR'), ['live futebol resenha','pós jogo','opinião torcedor','torcedor reage','palmeiras tetra libertadores','neymar santos','brasileirão última rodada','rebaixamento brasileirão','técnico demitido','futebol internacional notícias','cristiano ronaldo notícias','benfica notícias','sporting notícias','porto notícias','futebol português']),
 'en': (('en','US'), ['premier league reaction','champions league reaction','post match reaction','watchalong','fan tv','football fan channel','arsenal news','man united news','liverpool news','chelsea news','tottenham news','everton fans','aston villa fans','west ham fans','newcastle news','leeds united fans','championship football','scottish football','celtic rangers','irish football','usl soccer','mls cup','world cup 2026 tickets','soccer podcast','football talk show','football interview','ballon d\'or debate','messi inter miami','ronaldo al nassr news','football mystery']),
 'it': (('it','IT'), ['reazione partita','post partita','commento partita','live calcio','juventus live','inter live','milan live','napoli live','roma live','lazio tifosi','fiorentina tifosi','atalanta tifosi','torino tifosi','bologna tifosi','genoa tifosi','sampdoria','palermo calcio','bari calcio','calcio podcast','calcio talk','calcio intervista','serie a analisi','mister calcio','arbitro polemica','var polemica','coppa italia','nazionale gattuso','calcio storia documentario','calciatori retroscena','calcio giovanile']),
 'fr': (('fr','FR'), ['réaction match','après match psg','après match om','live foot','psg live','om live','ol live','lens supporters','lille supporters','rennes supporters','nantes supporters','saint etienne supporters','bordeaux girondins','asse','foot talk show','podcast football','émission foot','polémique arbitrage','var polémique','coupe de france','équipe de france deschamps','mbappé real madrid réaction','foot business','histoire club foot','documentaire football','interview exclusive foot','foot africain can 2025','algérie équipe nationale','maroc équipe nationale','ligue des champions réaction']),
 'es': (('es','AR'), ['reacción partido','post partido','en vivo futbol charla','hinchas reaccionan','boca noticias hoy','river noticias hoy','racing noticias','independiente noticias','san lorenzo','futbol argentino polémica','liga mx polémica','cruz azul noticias','pumas noticias','tigres noticias','monterrey noticias']),
}
if '--extra' in sys.argv: Q = EXTRA
if '--longos2' in sys.argv:
    Q = LONGOS2; PARAMS = {k: v for k, v in PARAMS.items() if k.startswith('long')}
if '--longos' in sys.argv:
    Q = LONGOS; PARAMS = {k: v for k, v in PARAMS.items() if k.startswith('long')}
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
        except y.Bloqueado: return j, []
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
