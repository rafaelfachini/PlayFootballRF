# fotos (fundo desfocado + zoom lento) e trechos com o logo apagado
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
def wh(c):
    o=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f'footage/cuts/{c}.mp4'],capture_output=True,text=True).stdout.strip().split(',')
    return int(o[0]),int(o[1])
def foto(a):
    n,t,(x0,y0,x1,y1)=a; W,H=wh('01_1'); k=W/1920
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i','footage/cuts/01_1.mp4','-frames:v','1','-vf',f'crop={int((x1-x0)*k)}:{int((y1-y0)*k)}:{int(x0*k)}:{int(y0*k)},scale=-2:1080:flags=lanczos','images/'+n+'.png'],check=True)
    fc=("[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40:3,eq=brightness=-.18:saturation=.8[bg];"
        "[b]scale=1760:1000:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,scale=3840:2160,"
        "zoompan=z='1.0+0.05*on/150':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=150:s=1920x1080:fps=30,format=yuv420p[v]")
    subprocess.run(['ffmpeg','-y','-v','error','-i','images/'+n+'.png','-filter_complex',fc,'-map','[v]','-frames:v','150','-c:v','libx264','-preset','veryfast','-crf','14',f'footage/cuts/{n}.mp4'],check=True)
def logo(a):
    n,c,i,f,(x0,y0,x1,y1)=a; W,H=wh(c)
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(i),'-t',str(f-i),'-i',f'footage/cuts/{c}.mp4','-an','-vf',f'delogo=x={int(W*x0)}:y={int(H*y0)}:w={int(W*(x1-x0))}:h={int(H*(y1-y0))},scale=1920:1080:flags=lanczos,fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14',f'footage/cuts/{n}.mp4'],check=True)
A=(.04,.035,.195,.13); C=(.045,.05,.15,.21)
J=[(foto,('01f1',37.4,(330,118,1590,962))),(foto,('01f2',43.6,(632,0,1288,1080))),(foto,('01f3',104.8,(516,0,1404,1080))),(foto,('01f4',158.2,(396,120,1524,952))),
   (logo,('19a','19_1',87.7,90.55,A)),(logo,('41a','41_1',2.6,6.3,C)),(logo,('24a','24_2',114.85,118.5,A))]
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j:j[0](j[1]),J))
