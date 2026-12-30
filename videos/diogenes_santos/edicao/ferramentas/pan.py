"""Recorte 16:9 com quadros-chave (acompanha bola e goleiro nos vídeos verticais). Gera footage/cuts/<saida>.mp4 (1920x1080, 30 fps).
uso: pan.py corte ini fim saida "t,cx,cy,w; t,cx,cy,w; ..."  (tudo em fração da fonte; w = largura do recorte)"""
import sys,subprocess
import cv2,numpy as np; cv2.setNumThreads(1)
c,ini,fim,out,K=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5]
K=np.array([[float(v) for v in k.split(',')] for k in K.split(';') if k.strip()])
f=f'footage/cuts/{c}.mp4'
w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split(',')[:2])
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ini),'-t',str(fim-ini),'-i',f,'-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
n=int(round((fim-ini)*30))+30; t=ini+np.arange(n)/30
def sm(v,s=.13):
    s*=30; k=np.exp(-.5*(np.arange(-int(3*s),int(3*s)+1)/s)**2); k/=k.sum(); return np.convolve(np.pad(v,len(k)//2,'edge'),k,'valid')[:n]
cx,cy,cw=[sm(np.interp(t,K[:,0],K[:,j])) for j in(1,2,3)]
o=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f'footage/cuts/{out}.mp4'],stdin=subprocess.PIPE)
i=0
while True:
    b=p.stdout.read(w*h*3)
    if len(b)<w*h*3 or i>=n: break
    F=np.frombuffer(b,np.uint8).reshape(h,w,3); W=cw[i]*w; H=W*9/16; z=1920/W
    x=np.clip(cx[i]*w-W/2,0,w-W); y=np.clip(cy[i]*h-H/2,0,h-H)
    o.stdin.write(cv2.warpAffine(F,np.float32([[z,0,-x*z],[0,z,-y*z]]),(1920,1080),flags=cv2.INTER_CUBIC).tobytes()); i+=1
o.stdin.close(); o.wait(); print(out,i,'quadros, zoom',round(1920/(cw.mean()*w),2))
