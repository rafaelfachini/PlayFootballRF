# tira fina: python3 tira.py saida.jpg corte:ini-fim[:passo] ...
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
F=ImageFont.truetype('mg/fonts/ArchivoBlack-Regular.ttf',14); J=[]
for a in sys.argv[2:]:
    p=a.split(':'); i,f=map(float,p[1].split('-')); st=float(p[2]) if len(p)>2 else .5; t=i
    while t<f-1e-6: J.append((p[0],round(t,2))); t+=st
def g(j):
    c,t=j; b=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f'footage/cuts/{c}.mp4','-frames:v','1','-vf','scale=240:-2','-f','image2pipe','-c:v','mjpeg','-'],capture_output=True).stdout
    import io; return Image.open(io.BytesIO(b)) if b else Image.new('RGB',(240,135))
with ThreadPoolExecutor(4) as ex: I=list(ex.map(g,J))
h=max(i.height for i in I); C=8; R=(len(J)+C-1)//C; S=Image.new('RGB',(C*243,R*(h+18))); d=ImageDraw.Draw(S)
for k,((c,t),im) in enumerate(zip(J,I)):
    x,y=k%C*243,k//C*(h+18); S.paste(im,(x,y+17)); d.text((x+2,y),f'{c} {t:g}',font=F,fill=(255,210,0))
S.save(sys.argv[1],quality=82); print(S.size)
