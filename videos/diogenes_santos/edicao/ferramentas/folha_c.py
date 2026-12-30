import sys,json,glob,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('mg/fonts/ArchivoBlack-Regular.ttf',15)
def planos(c):
    sc=json.load(open(f'build/cenas/{c}.json')); n=len(glob.glob(f'an/{c}/*.jpg')); D=n/4
    try:
        d=json.load(open(f'build/cenas2/{c}.json'))['d']
        for i in range(1,len(d)):
            if d[i]>.55 and d[i]>1.6*np.median(d[max(0,i-8):i+9]) and not any(abs(i/4-.12-s)<.5 for s in sc): sc.append(i/4-.12)
    except FileNotFoundError: pass
    return [0]+sorted(sc)+[D]
def folha(cs,out,passo=8,minimo=1.2,cols=8,tw=240):
    T=[]
    for c in cs:
        fr=sorted(glob.glob(f'an/{c}/*.jpg')); P=planos(c)
        for a,b in zip(P,P[1:]):
            if b-a<minimo: continue
            m=max(1,round((b-a)/passo))
            for j in range(m):
                t=a+(b-a)*(j+.5)/m; T.append((c,t,a,b,m,fr[min(len(fr)-1,int(t*4))]))
    im0=Image.open(T[0][5]); r=im0.height/im0.width; vert=r>1
    if vert: tw=150; cols=13
    th=int(tw*r); R=(len(T)+cols-1)//cols; S=Image.new('RGB',(cols*(tw+4),R*(th+22)),(20,20,20)); d=ImageDraw.Draw(S); last=None
    for i,(c,t,a,b,m,q) in enumerate(T):
        x,y=i%cols*(tw+4),i//cols*(th+22); im=Image.open(q); im.thumbnail((tw,th)); S.paste(im,(x,y+20))
        d.text((x+2,y+1),(f'{c} ' if len(cs)>1 and (not vert or c!=last) else '')+(f'{a:.1f}-{b:.1f}' if m==1 else f'@{t:.0f} [{a:.0f}-{b:.0f}]'),font=F,fill=(255,210,0)); last=c
    S.save(out,quality=82); print(out,len(T),S.size)
if __name__=='__main__': folha(sys.argv[2].split(','),sys.argv[1],*(float(v) for v in sys.argv[3:4]))
