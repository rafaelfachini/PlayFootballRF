import requests, json, re, sys, base64
S = requests.Session()
S.headers.update({'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'})
KEY_URL='https://www.youtube.com/youtubei/v1/search?prettyPrint=false'
def ctx(hl,gl):
    return {'client':{'clientName':'WEB','clientVersion':'2.20261201.00.00','hl':hl,'gl':gl}}
def parse_num(t):
    if not t: return None
    t=t.lower().replace('\xa0',' ').replace(' ',' ')
    m=re.search(r'(\d[\d.,\s]*\d|\d)\s*(mld|mln|mio|mil|mi|md|bi|k|m|b)?(?![a-z])',t)
    if not m: return None
    n=m.group(1).strip().replace(' ',''); suf=m.group(2) or ''
    if suf:
        n=n.replace(',','.')
        if n.count('.')>1: n=n.replace('.','',n.count('.')-1)
    else: n=re.sub(r'[.,]','',n)
    try: v=float(n)
    except: return None
    mult={'k':1e3,'mil':1e3,'m':1e6,'mi':1e6,'mln':1e6,'mio':1e6,'b':1e9,'bi':1e9,'md':1e9,'mld':1e9}.get(suf,1)
    return int(v*mult)
def walk(o,acc):
    if isinstance(o,dict):
        if 'videoRenderer' in o:
            r=o['videoRenderer']
            vc=r.get('viewCountText',{})
            vct=vc.get('simpleText') or ''.join(x.get('text','') for x in vc.get('runs',[]))
            acc.append({'id':r['videoId'],'title':''.join(x['text'] for x in r['title'].get('runs',[])),
                'views_text':vct,'views':parse_num(vct),
                'channel':''.join(x['text'] for x in r.get('ownerText',{}).get('runs',[])),
                'channel_id':(r.get('ownerText',{}).get('runs',[{}])[0].get('navigationEndpoint',{}).get('browseEndpoint',{}).get('browseId')),
                'published':r.get('publishedTimeText',{}).get('simpleText'),
                'live': bool(r.get('badges') and any('LIVE' in json.dumps(b) for b in r['badges'])),
                'kind':'long'})
        elif 'shortsLockupViewModel' in o:
            r=o['shortsLockupViewModel']
            vid=r.get('onTap',{}).get('innertubeCommand',{}).get('reelWatchEndpoint',{}).get('videoId')
            ov=r.get('overlayMetadata',{})
            t=ov.get('primaryText',{}).get('content'); vt=ov.get('secondaryText',{}).get('content')
            if vid: acc.append({'id':vid,'title':t,'views_text':vt,'views':parse_num(vt),'kind':'short'})
        else:
            for v in o.values(): walk(v,acc)
    elif isinstance(o,list):
        for v in o: walk(v,acc)
def find_cont(o):
    s=json.dumps(o)
    m=re.findall(r'"continuationCommand": \{"token": "([^"]+)"',s)
    return m[-1] if m else None
class Bloqueado(Exception): pass
def search(q,params,hl='en',gl='US',pages=5):
    body={'context':ctx(hl,gl),'query':q,'params':params}
    acc=[]
    for p in range(pages):
        r=S.post(KEY_URL,json=body,timeout=30)
        if r.status_code==403: raise Bloqueado('busca do site bloqueada (403)')
        d=r.json()
        before=len(acc); walk(d,acc)
        tok=find_cont(d)
        if not tok or len(acc)==before: break
        body={'context':ctx(hl,gl),'continuation':tok}
    return acc
if __name__=='__main__':
    res=search(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5]) if len(sys.argv)>5 else 3)
    print(len(res))
    for x in res[:8]: print(x)
