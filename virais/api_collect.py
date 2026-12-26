"""Coleta via YouTube Data API v3. Chave: header X-Goog-Api-Key injetado pelo proxy, ou env YOUTUBE_API_KEY."""
import os, sys, json, time, datetime as dt, requests, re
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0
API = 'https://www.googleapis.com/youtube/v3/'
KEY = os.environ.get('YOUTUBE_API_KEY')
MIN_VIEWS = 120000   # views mínimas do vídeo
MAX_SUBS = 10000     # canal com menos que isso
MIN_VIEWS_24H = 30000  # views mínimas só para vídeos das últimas 24 horas
RAW_MIN_24H = 15000  # pré-filtro da busca para vídeos de poucas horas
RAW_MIN = 60000      # pré-filtro nas views vistas na busca (o vídeo pode ter crescido desde então)
def _arg(name, default):
    return int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
MAX_SUBS = _arg('--max-subs', MAX_SUBS)     # ex.: --max-subs 5000
MIN_VIEWS = _arg('--min-views', MIN_VIEWS)
MIN_VIEWS_24H = _arg('--min-views-24h', MIN_VIEWS_24H)
RAW_MIN = _arg('--raw-min', RAW_MIN)            # ex.: --raw-min 35000 numa busca com piso menor
RECENTE = re.compile(r'segund|second|minut|hora|hour|\bore\b|heure|\b1 (dia|día|day|giorno|jour)\b', re.I)  # 'há 5 horas', '1 day ago'...
S = requests.Session()
units = 0
def call(ep, cost=1, **p):
    global units
    if KEY: p['key'] = KEY
    for att in range(4):
        r = S.get(API + ep, params=p, timeout=30)
        if r.status_code == 200:
            units += cost; return r.json()
        if r.status_code in (500, 503): time.sleep(2 + att * 2); continue
        raise SystemExit(f'{ep} HTTP {r.status_code}: {r.text[:400]}')
NOW = dt.datetime.now(dt.timezone.utc)
WEEK = NOW - dt.timedelta(days=7)
def iso(t): return t.strftime('%Y-%m-%dT%H:%M:%SZ')
LANGS = {
 'pt': ('BR', ['futebol', 'flamengo', 'palmeiras', 'corinthians', 'são paulo', 'vasco', 'neymar', 'futebol brasileiro', 'várzea futebol', 'futsal', 'desafio futebol']),
 'en': ('GB', ['football', 'soccer', 'premier league', 'messi', 'ronaldo', 'football challenge', 'arsenal', 'manchester united', 'liverpool', 'chelsea', 'sunday league']),
 'es': ('ES', ['fútbol', 'futbol', 'real madrid', 'barcelona', 'messi', 'liga mx', 'boca juniors', 'river plate', 'futbol argentino', 'reto futbol', 'futbol mexicano']),
 'it': ('IT', ['calcio', 'serie a', 'juventus', 'inter', 'milan', 'napoli', 'roma', 'calciatore', 'sfida calcio', 'tifosi', 'calcetto']),
 'fr': ('FR', ['football', 'foot', 'ligue 1', 'psg', 'om marseille', 'mbappé', 'équipe de france', 'footballeur', 'défi foot', 'foot amateur', 'supporters foot']),
}
def secs(iso):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s
def mark_shorts(videos):
    """Short = até 3 min e vertical. Dois sinais públicos, sem gastar cota:
    1) muitos Shorts têm a miniatura oardefault.jpg (vídeos horizontais dão 404);
    2) na hqdefault de um Short a imagem nítida fica numa faixa vertical no centro e as laterais ficam
       desfocadas ou pretas: nitidez das laterais / nitidez do centro < 0,36 (horizontais ficam acima de 0,4)."""
    import io
    from PIL import Image, ImageStat, ImageFilter
    for v in videos:
        if secs(v['duration']) > 180: v['short'] = False; continue
        if S.head(f"https://i.ytimg.com/vi/{v['id']}/oardefault.jpg", timeout=20).status_code == 200:
            v['short'] = True; continue
        im = Image.open(io.BytesIO(S.get(f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", timeout=20).content)).convert('L')
        e = im.filter(ImageFilter.FIND_EDGES)
        side = (ImageStat.Stat(e.crop((8, 60, 125, 300))).mean[0] + ImageStat.Stat(e.crop((355, 60, 472, 300))).mean[0]) / 2
        v['short'] = side / (ImageStat.Stat(e.crop((160, 60, 320, 300))).mean[0] + 1e-6) < 0.36
def main(raw_path, out_path, do_search=True):
    ids = set()
    hits = {}
    for rp in (raw_path or '').split(','):  # vários arquivos separados por vírgula
        if not os.path.exists(rp): continue
        raw = json.load(open(rp))
        if 'videos' in raw:  # saída anterior de api_collect: reaproveita os IDs (inclusive os da busca pela API)
            for v in raw['videos']: ids.add(v['id']); hits.setdefault(v['id'], v.get('hits', []))
            continue
        for k, v in raw.items():
            n = v.get('views') or 0
            if n >= RAW_MIN or (n >= RAW_MIN_24H and RECENTE.search(v.get('published') or '')):
                ids.add(k); hits.setdefault(k, []).extend(v.get('hits', []))
    if do_search:
        for lang, (reg, qs) in LANGS.items():
            for q in qs:
                for after, tag in ((WEEK, 'w'), (NOW - dt.timedelta(days=1), 'd')):
                    if tag == 'd' and q not in qs[:3]: continue
                    d = call('search', 100, part='id', q=q, type='video', order='viewCount', maxResults=50,
                             publishedAfter=iso(after), relevanceLanguage=lang, regionCode=reg)
                    for it in d.get('items', []):
                        vid = it['id']['videoId']; ids.add(vid); hits.setdefault(vid, []).append([lang, q, 'api_' + tag])
            print('search', lang, len(ids), 'units', units, flush=True)
    vids = {}
    L = sorted(ids)
    for i in range(0, len(L), 50):
        d = call('videos', 1, part='snippet,statistics,contentDetails,liveStreamingDetails', id=','.join(L[i:i+50]), maxResults=50)
        for it in d.get('items', []):
            sn = it['snippet']; st = it.get('statistics', {})
            pub = dt.datetime.fromisoformat(sn['publishedAt'].replace('Z', '+00:00'))
            if pub < WEEK: continue
            v = int(st.get('viewCount', 0))
            if v < MIN_VIEWS and not (pub >= NOW - dt.timedelta(days=1) and v >= MIN_VIEWS_24H): continue
            vids[it['id']] = {'id': it['id'], 'title': sn['title'], 'desc': sn.get('description', '')[:600], 'channel': sn['channelTitle'],
                'channel_id': sn['channelId'], 'published': sn['publishedAt'], 'views': v, 'likes': int(st.get('likeCount', 0) or 0),
                'comments': int(st.get('commentCount', 0) or 0), 'duration': it['contentDetails']['duration'],
                'category': sn.get('categoryId'), 'audio_lang': sn.get('defaultAudioLanguage'), 'meta_lang': sn.get('defaultLanguage'),
                'tags': sn.get('tags', [])[:20], 'live': 'liveStreamingDetails' in it, 'live_now': sn.get('liveBroadcastContent'),
                'thumb': (sn.get('thumbnails', {}).get('medium') or sn.get('thumbnails', {}).get('default', {})).get('url'),
                'hits': hits.get(it['id'], [])}
    print(f'videos >={MIN_VIEWS} this week:', len(vids), 'units', units, flush=True)
    chans = {}
    C = sorted({v['channel_id'] for v in vids.values()})
    for i in range(0, len(C), 50):
        d = call('channels', 1, part='snippet,statistics,contentDetails', id=','.join(C[i:i+50]), maxResults=50)
        for it in d.get('items', []):
            st = it['statistics']
            chans[it['id']] = {'subs': None if st.get('hiddenSubscriberCount') else int(st.get('subscriberCount', 0)),
                'videos_total': int(st.get('videoCount', 0)), 'uploads': it['contentDetails']['relatedPlaylists']['uploads'],
                'handle': it['snippet'].get('customUrl'), 'country': it['snippet'].get('country'),
                'avatar': it['snippet']['thumbnails'].get('default', {}).get('url')}
    small = [c for c, x in chans.items() if x['subs'] is not None and x['subs'] < MAX_SUBS]
    for c in (small if '--sem-envios' not in sys.argv else []):  # --sem-envios: não conta envios (economiza cota)
        d = call('playlistItems', 1, part='contentDetails', playlistId=chans[c]['uploads'], maxResults=50)
        ts = [dt.datetime.fromisoformat(it['contentDetails']['videoPublishedAt'].replace('Z', '+00:00'))
              for it in d.get('items', []) if it['contentDetails'].get('videoPublishedAt')]
        chans[c]['uploads_7d'] = sum(1 for t in ts if t >= WEEK)
    out = []
    for v in vids.values():
        ch = chans.get(v['channel_id'])
        if not ch or ch['subs'] is None or ch['subs'] >= MAX_SUBS: continue
        v.update({k: ch.get(k) for k in ('subs', 'uploads_7d', 'handle', 'country', 'avatar', 'videos_total')})
        lang = (v['audio_lang'] or v['meta_lang'] or '').split('-')[0].lower()
        try: det = detect(v['title'] + ' ' + v['desc'][:200])
        except Exception: det = ''
        v['lang_meta'] = lang; v['lang_detect'] = det
        out.append(v)
    mark_shorts(out)
    json.dump({'generated': iso(NOW), 'units': units, 'criteria': {'max_subs': MAX_SUBS, 'min_views': MIN_VIEWS, 'min_views_24h': MIN_VIEWS_24H}, 'videos': out}, open(out_path, 'w'), ensure_ascii=False, indent=1)
    print('small-channel videos:', len(out), 'units used', units)
if __name__ == '__main__':
    if '--shorts-only' in sys.argv:  # marca Shorts num arquivo já coletado, sem gastar cota
        d = json.load(open(sys.argv[1]))
        for v in d['videos']: v.pop('short', None)
        mark_shorts(d['videos'])
        json.dump(d, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); raise SystemExit
    main(sys.argv[1], sys.argv[2], '--no-search' not in sys.argv)
