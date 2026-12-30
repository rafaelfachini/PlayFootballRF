"""folhas com cada card por cima da cena: folha_cards.py prefixo [indices]"""
import json,sys,os,subprocess,io
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
M=json.load(open('build/mapa.json')); C,S=M['cards'],M['shots']; F=ImageFont.truetype('mg/fonts/ArchivoBlack-Regular.ttf',26)
def fundo(t):
    s=[x for x in S if x['t']<=t+1e-3][-1]
    if s['k']!='clip': return Image.new('RGB',(1920,1080))
    c=s.get('crop') or (0,0,1,1); c=eval(c) if isinstance(c,str) else c; u=s['ss']+(t-s['t'])*(s['slow'] or 1)
    vf=f"crop=iw*{c[2]-c[0]}:ih*{c[3]-c[1]}:iw*{c[0]}:ih*{c[1]},split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:2,eq=brightness=-.15[a];[b]scale=1920:1080:force_original_aspect_ratio=decrease[b];[a][b]overlay=(W-w)/2:(H-h)/2" 
    q=subprocess.run(['ffmpeg','-v','error','-ss',f'{u:.2f}','-i',f"footage/cuts/{s['cut']}.mp4",'-frames:v','1','-filter_complex','[0:v]'+vf,'-f','image2pipe','-c:v','mjpeg','-'],capture_output=True).stdout
    return Image.open(io.BytesIO(q)).convert('RGB') if q else Image.new('RGB',(1920,1080),(120,0,0))
def um(i):
    c=C[i]; k=Image.open('build/stills/'+os.path.basename(c['f']).split('.')[0]+'.png').convert('RGBA')
    if c['ov']: b=fundo(c['t1']-.6).resize((1920,1080)); b.paste(k,(0,0),k)
    else: b=k.convert('RGB')
    return b.resize((960,540),Image.LANCZOS)
if __name__=='__main__':
    I=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(C))
    with ThreadPoolExecutor(3) as ex: R=list(ex.map(um,I))
    N=8
    for a in range(0,len(R),N):
        q=R[a:a+N]; W=Image.new('RGB',(2*970-10,((len(q)+1)//2)*586),(20,14,10)); d=ImageDraw.Draw(W)
        for j,im in enumerate(q):
            i=list(I)[a+j]; t=C[i]['t0']; x,y=j%2*970,j//2*586; W.paste(im,(x,y+40)); d.text((x+8,y+4),f"CARD {i+1}  •  {int(t//60)}:{int(t%60):02d}",font=F,fill=(255,214,60))
        W.save(f'{sys.argv[1]}_{a//N+1}.jpg',quality=86)
