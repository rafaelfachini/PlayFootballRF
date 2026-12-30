"""Reenquadra um trecho para 16:9 seguindo o rosto (suave), sem cortar a cabeça. Gera footage/cuts/<saida>.mp4 (1920x1080, 30 fps).
uso: reframe.py corte ini fim saida [--larg 1.0] [--alvo .42] [--sigma .6] [--x0 0 --x1 1 --y0 0 --y1 1] [--px .5]
larg = largura do recorte (fração da largura da fonte); alvo = altura do centro do rosto dentro do quadro; x0..y1 = área permitida (sem logo/legenda)"""
import sys,argparse,subprocess,json
import cv2,numpy as np; cv2.setNumThreads(1)
A=argparse.ArgumentParser(); A.add_argument('c'); A.add_argument('ini',type=float); A.add_argument('fim',type=float); A.add_argument('out')
for k,v in dict(larg=1.0,alvo=.42,sigma=.6,x0=0,x1=1,y0=0,y1=1,px=.5).items(): A.add_argument('--'+k,type=float,default=v)
A.add_argument('--ref',type=str,default=''); a=A.parse_args()   # ref "x,y" = rosto a seguir no 1º quadro (0-1)
f=f'footage/cuts/{a.c}.mp4'
w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split(',')[:2])
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a.ini),'-t',str(a.fim-a.ini),'-i',f,'-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
F=[]
while True:
    b=p.stdout.read(w*h*3)
    if len(b)<w*h*3: break
    F.append(np.frombuffer(b,np.uint8).reshape(h,w,3))
s=640/max(w,h); dw,dh=int(w*s),int(h*s)
Y=cv2.FaceDetectorYN.create('mod/yunet.onnx','',(dw,dh),.6,.3,50)
T=[];C=[]; last=np.array(eval(f'({a.ref})')) if a.ref else None
for i in range(0,len(F),3):
    _,r=Y.detect(cv2.resize(F[i],(dw,dh)))
    if r is None: continue
    q=[(x/dw+ww/dw/2,y/dh+hh/dh/2,ww/dw,hh/dh) for x,y,ww,hh in r[:,:4]]
    k=min(q,key=lambda v:np.hypot(v[0]-last[0],v[1]-last[1])) if last is not None else max(q,key=lambda v:v[3])
    if last is not None and np.hypot(k[0]-last[0],k[1]-last[1])>.25: continue
    last=np.array(k[:2]); T.append(i); C.append(k)
if not C: raise SystemExit('sem rosto')
C=np.array(C); n=len(F); I=np.arange(n)
cx,cy,fh=[np.interp(I,T,C[:,j]) for j in(0,1,3)]
def sm(v):
    sg=a.sigma*30; k=np.exp(-.5*(np.arange(-int(3*sg),int(3*sg)+1)/sg)**2); k/=k.sum(); return np.convolve(np.pad(v,len(k)//2,'edge'),k,'valid')[:n]
cx,cy=sm(cx),sm(cy); cw=a.larg*w; ch=cw*9/16
if ch>h: ch=h; cw=h*16/9
X0=np.clip(cx*w-a.px*cw,a.x0*w,max(a.x0*w,a.x1*w-cw)); Y0=np.clip(cy*h-a.alvo*ch,a.y0*h,max(a.y0*h,a.y1*h-ch))
o=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f'footage/cuts/{a.out}.mp4'],stdin=subprocess.PIPE)
z=1920/cw
for i in range(n): o.stdin.write(cv2.warpAffine(F[i],np.float32([[z,0,-X0[i]*z],[0,z,-Y0[i]*z]]),(1920,1080),flags=cv2.INTER_CUBIC if z>1 else cv2.INTER_AREA).tobytes())
o.stdin.close(); o.wait()
topo=(C[:,1]-C[:,3]*.75)*h-np.interp(T,I,Y0); base=(C[:,1]+C[:,3]*.55)*h-np.interp(T,I,Y0)
print(f'{a.out}: {n} quadros, rosto em {len(C)}/{len(range(0,n,3))}, altura do rosto {np.median(C[:,3])*h/ch:.2f} do quadro, topo da cabeça min {topo.min()/ch:.2f}, queixo max {base.max()/ch:.2f}, zoom {z:.2f}')
