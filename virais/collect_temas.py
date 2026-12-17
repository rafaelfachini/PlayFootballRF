"""Busca por tema (jogadores, técnicos, clubes, seleções, formatos narrativos e assuntos da semana), só vídeos longos.

Por que existe: a busca do YouTube corta os resultados em ~350 por termo, e um termo genérico ("futebol", "fútbol")
enche essa lista com canais grandes. Os virais de canais pequenos (histórias de jogador, curiosidades, casos) só
aparecem quando a busca é pelo assunto deles ("musiala", "garnacho", "efeito mandela").
Usa o filtro de duração da busca (4–20 min e +20 min), então os Shorts não ocupam os resultados.

Uso: python3 collect_temas.py saida.json [candidatos_anteriores.json ...]
Os arquivos anteriores servem para tirar os assuntos da semana (hashtags e nomes mais frequentes nos títulos).
"""
import sys, json, base64, re, time, collections, concurrent.futures as cf
sys.path.insert(0, sys.path[0])
import ytsearch as y

def P(*b): return base64.b64encode(bytes(b)).decode()
PARAMS = {  # filtro: semana (8,3), vídeo (0x10,1), duração 4–20 min (0x18,3) ou +20 min (0x18,2); ordem por views (8,3)
    'med_views': P(8, 3, 0x12, 6, 8, 3, 0x10, 1, 0x18, 3),
    'long_views': P(8, 3, 0x12, 6, 8, 3, 0x10, 1, 0x18, 2),
    'med_rel': P(0x12, 6, 8, 3, 0x10, 1, 0x18, 3),
}
PAGES = 3

JOGADORES = '''messi; cristiano ronaldo; neymar; mbappé; haaland; vinicius jr; bellingham; lamine yamal; raphinha; pedri; gavi;
lewandowski; kane; salah; de bruyne; rodri; foden; saka; odegaard; rice; palmer; enzo fernández; caicedo; garnacho; rashford;
bruno fernandes; mainoo; højlund; zirkzee; sancho; antony; casemiro; musiala; wirtz; kimmich; sané; gnabry; musah; pulisic;
leão; theo hernández; lautaro; dybala; di maría; julián álvarez; mac allister; dibu martínez; paredes; de paul; otamendi;
endrick; rodrygo; militão; estêvão; arda güler; valverde; tchouaméni; camavinga; modric; kroos; courtois; alexander-arnold;
huijsen; carreras; mastantuono; franco mastantuono; nico williams; olmo; ferran torres; fermín lópez; cubarsí; araujo;
de jong; ter stegen; joan garcía; rashford barcelona; osimhen; kvaratskhelia; lukaku; mctominay; dembélé; doué; vitinha;
hakimi; marquinhos; donnarumma; kolo muani; griezmann; giroud; benzema; pogba; kanté; varane; isak; gyökeres; ekitike;
sesko; alvarez; james rodríguez; luis díaz; falcao; cuadrado; alexis sánchez; arturo vidal; suárez; cavani; darwin núñez;
guerrero; ochoa; raúl jiménez; chicharito; santiago giménez; quiñones; memphis depay; gabigol; pedro flamengo; arrascaeta;
de la cruz; hulk; paulinho; dudu; raphael veiga; estêvão palmeiras; vitor roque; yuri alberto; coutinho; marcelo; daniel alves;
thiago silva; ronaldinho; kaká; ronaldo fenômeno; romário; zico; pelé; maradona; zidane; henry; beckham; totti; buffon;
del piero; pirlo; maldini; baggio; ibrahimović; rooney; gerrard; lampard; terry; drogba; eto'o; ballack; robben; ribéry;
sneijder; van persie; iniesta; xavi; puyol; casillas; ramos; piqué; busquets; jordi alba; fàbregas; torres; villa; raúl'''
TECNICOS = '''guardiola; ancelotti; mourinho; klopp; simeone; xabi alonso; flick; arteta; amorim; ten hag; pochettino; tuchel;
luis enrique; de zerbi; conte; allegri; spalletti; gasperini; inzaghi; chivu; gattuso; deschamps; scaloni; bielsa; abel ferreira;
filipe luís; dorival; tite; jorge jesus; renato gaúcho; fernando diniz; almada; almeyda; gallardo; gago; aguirre; lopetegui;
arne slot; maresca; emery; howe; postecoglou; nuno espírito santo; martínez seleção; julián nagelsmann'''
SELECOES = '''seleção brasileira; argentina seleção; espanha seleção; frança seleção; inglaterra seleção; alemanha seleção;
portugal seleção; itália seleção; méxico seleção; uruguai seleção; colômbia seleção; marrocos seleção; copa do mundo 2026'''
CLUBES = {
 'pt': 'flamengo; palmeiras; corinthians; são paulo; santos; vasco; botafogo; fluminense; grêmio; internacional; cruzeiro; atlético mineiro; bahia; fortaleza; sport; benfica; porto; sporting; braga',
 'en': 'arsenal; manchester united; manchester city; liverpool; chelsea; tottenham; newcastle; aston villa; west ham; everton; leeds; wrexham; inter miami; la galaxy; celtic; rangers; real madrid; barcelona; bayern; psg',
 'es': 'real madrid; barcelona; atlético de madrid; sevilla; betis; athletic bilbao; real sociedad; valencia; villarreal; boca juniors; river plate; racing; independiente; san lorenzo; américa; chivas; cruz azul; pumas; tigres; monterrey; colo colo; nacional; peñarol; millonarios',
 'it': 'juventus; inter; milan; napoli; roma; lazio; atalanta; fiorentina; bologna; torino; genoa; como 1907; palermo; bari; sampdoria',
 'fr': 'psg; om; ol; monaco; lille; lens; rennes; nice; nantes; saint-étienne; bordeaux; strasbourg; toulouse; marseille',
}
FORMATOS = {
 'pt': 'história de; a história do; o que aconteceu com; por que o; a verdade sobre; o caso; destruiu a carreira; ascensão e queda; maiores mistérios do futebol; efeito mandela futebol; curiosidades do futebol; jogador que sumiu; o dia em que; documentário; polêmica futebol; jogadores que; times que; o pior; o maior; nunca existiu',
 'en': 'the story of; what happened to; why the; the truth about; the case of; ruined his career; rise and fall; football mysteries; football history; forgotten footballer; the day that; documentary football; football scandal; players who; clubs that; worst transfer; greatest ever; explained football; how a club; untold story',
 'es': 'la historia de; qué pasó con; por qué el; la verdad sobre; el caso de; destrozó su carrera; auge y caída; misterios del fútbol; historia del fútbol; futbolista olvidado; el día que; documental fútbol; escándalo fútbol; jugadores que; clubes que; el peor fichaje; el mejor de la historia; explicado fútbol; cómo un club; la triste historia',
 'it': 'la storia di; che fine ha fatto; perché il; la verità su; il caso; ha distrutto la carriera; ascesa e caduta; misteri del calcio; storia del calcio; calciatore dimenticato; il giorno in cui; documentario calcio; scandalo calcio; giocatori che; squadre che; peggior acquisto; il più forte di sempre; spiegato calcio; come una squadra; la triste storia',
 'fr': "l'histoire de; que devient; pourquoi le; la vérité sur; l'affaire; a détruit sa carrière; ascension et chute; mystères du foot; histoire du foot; footballeur oublié; le jour où; documentaire foot; scandale foot; joueurs qui; clubs qui; pire transfert; le meilleur de l'histoire; expliqué foot; comment un club; la triste histoire",
}
SUFIXO = {'pt': 'futebol', 'en': 'football', 'es': 'fútbol', 'it': 'calcio', 'fr': 'foot'}
LOCAL = {'pt': ('pt', 'BR'), 'en': ('en', 'GB'), 'es': ('es', 'ES'), 'it': ('it', 'IT'), 'fr': ('fr', 'FR')}
STOP = set('''the and for with from that this what when your você para com uma que dos das por los las del con una que
per con che della dei les des pour avec dans sur pas est mais shorts short viral football futebol fútbol futbol calcio foot
soccer fyp trending reels edit live vivo gol gols goles goal goals vs x
high school basketball boys girls nfl college footballshorts'''.split())

def split(s): return [t.strip() for t in s.replace('\n', ' ').split(';') if t.strip()]

def temas_da_semana(paths, lang, n=60):
    """Hashtags e nomes próprios mais frequentes nos títulos já coletados naquele idioma."""
    c = collections.Counter()
    for p in paths:
        d = json.load(open(p))
        for v in (d['videos'] if 'videos' in d else d.values()):  # aceita também a saída de api_collect.py
            if not any(h[0] == lang for h in v.get('hits', [])): continue
            t = v.get('title') or ''
            for h in re.findall(r'#(\w{4,})', t): c[h.lower()] += 1
            for w in re.findall(r'\b([A-ZÀ-Ý][a-zà-ÿ]{3,}(?:\s[A-ZÀ-Ý][a-zà-ÿ]{3,})?)\b', t): c[w.lower()] += 1
    return [w for w, _ in c.most_common(400) if w not in STOP and not any(s in w.split() for s in STOP)][:n]

def queries(lang, prev):
    q = []
    q += split(JOGADORES) + split(TECNICOS)
    q += [s.replace('seleção', {'pt': 'seleção', 'en': 'national team', 'es': 'selección', 'it': 'nazionale', 'fr': 'équipe nationale'}[lang]) for s in split(SELECOES)]
    q += split(CLUBES[lang])
    suf = lambda f: f if SUFIXO[lang] in f else f + ' ' + SUFIXO[lang]
    q += [suf(f) for f in split(FORMATOS[lang])]
    q += [suf(t) for t in (temas_da_semana(prev, lang) if prev else [])]
    seen, out = set(), []
    for x in q:
        if x.lower() not in seen: seen.add(x.lower()); out.append(x)
    return out

def main(out_path, prev):
    jobs = []
    for lang, (hl, gl) in LOCAL.items():
        for q in queries(lang, prev):
            for k, p in PARAMS.items(): jobs.append((lang, q, k, p, hl, gl))
    print('buscas:', len(jobs), flush=True)
    out = {}
    bloq = [0]  # 403 seguidos: com o site bloqueado, para e salva o que já tem
    def run(j):
        lang, q, k, p, hl, gl = j
        if bloq[0] >= 20: return j, []
        for att in range(3):
            try:
                res = y.search(q, p, hl, gl, PAGES); bloq[0] = 0; return j, res
            except y.Bloqueado: bloq[0] += 1; return j, []
            except Exception: time.sleep(2 + att * 3)
        return j, []
    with cf.ThreadPoolExecutor(8) as ex:
        for n, (j, res) in enumerate(ex.map(run, jobs), 1):
            for r in res:
                e = out.setdefault(r['id'], {**r, 'hits': []})
                if r.get('views') and (not e.get('views') or r['views'] > e['views']): e['views'] = r['views']
                e['hits'].append([j[0], j[1], j[2]])
            if n % 500 == 0:
                print(n, len(jobs), len(out), flush=True)
                json.dump(out, open(out_path, 'w'), ensure_ascii=False)  # parcial
    if bloq[0] >= 20: print('BLOQUEADO (403): parou antes do fim', flush=True)
    json.dump(out, open(out_path, 'w'), ensure_ascii=False)
    print('fim', len(out), 'vídeos;', sum(1 for v in out.values() if (v.get('views') or 0) >= 120000), 'com 120 mil+')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
