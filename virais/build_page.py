import json, sys, re, datetime as dt, html
data = json.load(open(sys.argv[1])); out = sys.argv[2]
# revisão manual: lista de IDs, ou {"bloqueio": {id: motivo}, "idioma": {id: "pt"|"en"|...}}
rev = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else {}
if isinstance(rev, list): rev = {'bloqueio': {i: 'revisão manual' for i in rev}}
block = rev.get('bloqueio', {}); lang_fix = rev.get('idioma', {})
for v in data['videos']:
    if v['id'] in lang_fix: v['lang_override'] = lang_fix[v['id']]
NOW = dt.datetime.fromisoformat(data['generated'].replace('Z', '+00:00'))
CRIT = data.get('criteria', {'max_subs': 10000, 'min_views': 120000})
CRIT.setdefault('min_views_24h', CRIT['min_views'])  # coletas antigas: mesmo mínimo nos 3 períodos
LANGS = ['pt', 'en', 'es', 'it', 'fr']
TOP = 50            # vídeos por período e idioma
_a = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
if '--top' in sys.argv or '--periodos' in sys.argv:  # opções no fim: build_page.py dados saida rev --top 100 --periodos 3dias,24h
    TOP = int(_a('--top', TOP))
PERIODOS = [p for p in _a('--periodos', 'semana,3dias,24h').split(',')]
MAX_UPLOADS_7D = None  # None = aceita canais que postam mais de 1 vídeo por dia (antes: 7)
EXC = {
 'highlights, melhores momentos ou transmissão de jogo': r'highlight|melhores momentos|resumen|resumo do jogo|sintesi|r[ée]sum[ée] du match|best moments|extended highlights|all goals|todos os gols|todos los goles|tutti i gol|tous les buts|gols do jogo|goles del partido|melhores lances|mejores jugadas|best of\b|skills? (and|&) goals|goals? (and|&) skills|dribles|jogadas de|compilation|compila[cç][aã]o|recopilaci[oó]n|\bvs\.?\b.*\b\d+\s*[-x]\s*\d+',
 'futebol americano': r'\bnfl\b|college football|\bcfb\b|touchdown|quarterback|futebol americano|f[úu]tbol americano|football am[ée]ricain|football americano|super bowl',
 'videogame/simulação': r'\bea ?fc\b|\bfc ?2[5-7]\b|fifa ?2[5-7]|efootball|\bpes ?20|ball rush|simula[cçt]|roblox|fortnite|gameplay|career mode|modo carreira|modo carrera|ultimate team|\bfut\b champions|minecraft|football manager|\bfm2[5-7]\b',
}
def excluded(v):
    t = (v['title'] + ' ' + ' '.join(v.get('tags', []))).lower()
    for name, rx in EXC.items():
        if re.search(rx, t): return name
    if v.get('short'): return 'Short'
    if (v.get('subs') or 0) >= CRIT['max_subs'] or v['views'] < min(CRIT['min_views'], CRIT['min_views_24h']): return 'fora dos limites'
    if MAX_UPLOADS_7D is not None and (v.get('uploads_7d') or 0) > MAX_UPLOADS_7D: return 'canal posta mais de 1 vídeo/dia'
    if v['id'] in block: return block[v['id']]
    return None
def lang_of(v):
    if v.get('lang_override'): return v['lang_override']
    m = v.get('lang_meta')
    if m in LANGS: return m
    d = v.get('lang_detect')
    return d if d in LANGS else None
def dur(iso):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    if not m: return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s
kept, excl = [], {}
for v in data['videos']:
    r = excluded(v)
    if r: excl[r] = excl.get(r, 0) + 1; continue
    L = lang_of(v)
    if not L: excl['outro idioma'] = excl.get('outro idioma', 0) + 1; continue
    pub = dt.datetime.fromisoformat(v['published'].replace('Z', '+00:00'))
    age = (NOW - pub).total_seconds() / 3600
    secs = dur(v['duration'])
    kept.append({'id': v['id'], 't': v['title'], 'c': v['channel'], 'cid': v['channel_id'], 'h': v.get('handle'),
                 's': v['subs'], 'v': v['views'], 'l': v['likes'], 'p': v['published'], 'age': round(age, 1),
                 'd': secs, 'short': secs <= 180 and ('#short' in (v['title'] + v['desc']).lower() or secs <= 60),
                 'live': v.get('live'), 'lang': L, 'up7': v.get('uploads_7d')})
lists = {}
for L in LANGS:
    lists[L] = {}
    for key, hrs in ((k, h) for k, h in (('semana', 168), ('3dias', 72), ('24h', 24)) if k in PERIODOS):
        piso = CRIT['min_views_24h'] if key == '24h' else CRIT['min_views']  # 30 mil só vale para as últimas 24 horas
        sel = sorted([k for k in kept if k['lang'] == L and k['age'] <= hrs and k['v'] >= piso], key=lambda k: -k['v'])[:TOP]
        lists[L][key] = sel
payload = json.dumps({'generated': data['generated'], 'crit': CRIT, 'top': TOP, 'lists': lists, 'excl': excl, 'nota': rev.get('nota')}, ensure_ascii=False)
tpl = open(sys.path[0] + '/template.html').read()
open(out, 'w').write(tpl.replace('/*DATA*/null', payload.replace('</', '<\\/')))
print({L: {k: len(x) for k, x in d.items()} for L, d in lists.items()}, excl)
