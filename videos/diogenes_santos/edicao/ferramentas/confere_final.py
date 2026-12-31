# compara, quadro a quadro, o final com a prévia aprovada (v1): mesma cena, mesmo card, mesmo instante
import subprocess,numpy as np,json,sys
from concurrent.futures import ThreadPoolExecutor
W,H=96,54
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-threads','2','-i',f,'-an','-vf',f'scale={W}:{H}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W).astype(np.float32)
with ThreadPoolExecutor(2) as ex: F,P=ex.map(le,(sys.argv[1],'build/diogenes_v1_1080.mp4'))
print('quadros',len(F),len(P)); c=round(493.705*30)
M=json.load(open('build/mapa.json')); ruim=[]; todos=[]
for s in M['shots']:
    a,b=round(s['t']*30),min(round(s['end']*30),len(F)); d=0 if a<c else 100
    idx=np.arange(a,b); idx=idx[idx+d<len(P)]; e=np.abs(F[idx]-P[idx+d]).mean((1,2)); todos.append(e.mean())
    if e.max()>8 or e.mean()>4: ruim.append((s['i'],s['cut'],round(s['t'],2),round(float(e.mean()),1),round(float(e.max()),1)))
print('diferença média',round(float(np.mean(todos)),2),'| cenas para olhar:',*ruim,sep='\n ')
dd=np.abs(np.diff(F,axis=0)).mean((1,2)); br=F.mean((1,2)); print('quadros pretos fora do fim',[round(i/30,2) for i in np.where(br[:-45]<4)[0]][:10],'| fim',[round(float(x)) for x in br[-31::6]])
par=dd<.02; r=0
for i,x in enumerate(par):
    r=r+1 if x else 0
    if r==30: print('parado 1 s em',round((i-29)/30,1))
