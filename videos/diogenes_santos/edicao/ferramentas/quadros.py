"""Folha rápida: 3 quadros de cada cena já com o recorte (sem renderizar). quadros.py saida.jpg i0 i1"""
import importlib.util,sys,subprocess,io,json
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
F=ImageFont.truetype('mg/fonts/ArchivoBlack-Regular.ttf',14)
sp=importlib.util.spec_from_file_location('edl','edl_diogenes.py'); e=importlib.util.module_from_spec(sp); sp.loader.exec_module(e)
S=sorted(e.S,key=lambda x:x[0]); out=sys.argv[1]; Q=set(int(v) for v in sys.argv[2].split(",")) if "," in sys.argv[2] else set(range(int(sys.argv[2]),int(sys.argv[3]))); J=[]
for i,(t,x) in enumerate(S):
    if i not in Q or x['k']!='clip': continue
    d=(S[i+1][0] if i+1<len(S) else 569.18)-t; c=x.get('crop') or (0,0,1,1)
    for u in (.04,.5,.96): J.append((i,t,x['cut'],x['ss']+d*x['slow']*u,c))
def g(j):
    i,t,c,ss,k=j
    q=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.2f}','-i',f'footage/cuts/{c}.mp4','-frames:v','1','-vf',f'crop=iw*{k[2]-k[0]}:ih*{k[3]-k[1]}:iw*{k[0]}:ih*{k[1]},scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:0','-f','image2pipe','-c:v','mjpeg','-'],capture_output=True).stdout
    return Image.open(io.BytesIO(q)) if q else Image.new('RGB',(320,180),(200,0,0))
with ThreadPoolExecutor(3) as ex: I=list(ex.map(g,J))
W=Image.new('RGB',(6*322,(len(J)+5)//6*198)); d=ImageDraw.Draw(W)
for k,(j,im) in enumerate(zip(J,I)):
    x,y=k%6*322,k//6*198; W.paste(im,(x,y+17)); d.text((x+2,y),f'{j[0]} {j[1]:.0f}s {j[2]}@{j[3]:.1f}',font=F,fill=(255,210,0))
W.save(out,quality=80)
