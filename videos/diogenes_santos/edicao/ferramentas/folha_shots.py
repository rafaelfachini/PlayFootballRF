"""folha das cenas prontas (início, meio, fim): folha_shots.py saida.jpg i0 i1"""
import sys,subprocess,io,json
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
S=json.load(open('build/mapa.json'))['shots']; F=ImageFont.truetype('mg/fonts/ArchivoBlack-Regular.ttf',15); I=[s for s in S if int(sys.argv[2])<=s['i']<int(sys.argv[3]) and s['k']=='clip']
def um(q):
    s,k=q; d=s['end']-s['t']; t=(.05,d/2,d-.12)[k]
    b=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{t:.2f}','-i',f"build/diogenes/shots/{s['i']:03d}.mp4",'-frames:v','1','-vf','scale=320:180','-f','image2pipe','-c:v','bmp','-'],capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGB') if b else Image.new('RGB',(320,180),(150,0,0))
Q=[(s,k) for s in I for k in range(3)]
with ThreadPoolExecutor(3) as ex: R=list(ex.map(um,Q))
n=len(I); c=2; L=-(-n//c); W=Image.new('RGB',(c*974,L*202),(20,14,10)); d=ImageDraw.Draw(W)
for j,s in enumerate(I):
    x,y=j//L*974,j%L*202; d.text((x+4,y+1),f"{s['i']}  {int(s['t']//60)}:{s['t']%60:04.1f}  {s['cut']}@{s['ss']} x{s['slow']}  {s['end']-s['t']:.1f}s",font=F,fill=(255,214,60))
    for k in range(3): W.paste(R[j*3+k],(x+k*323,y+20))
W.save(sys.argv[1],quality=84)
