import sys; sys.path.insert(0,'../pip/lib')
import cv2, numpy as np
a=cv2.imread('foto/irmao1.png'); b=cv2.imread('foto/irmao2.png')
ga,gb=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (a,b)]
s=cv2.SIFT_create(4000); ka,da=s.detectAndCompute(ga,None); kb,db=s.detectAndCompute(gb,None)
m=[p for p,q in cv2.BFMatcher().knnMatch(db,da,k=2) if p.distance<.75*q.distance]
P=np.float32([kb[i.queryIdx].pt for i in m]); Q=np.float32([ka[i.trainIdx].pt for i in m])
M,inl=cv2.estimateAffine2D(P,Q,ransacReprojThreshold=2.0,maxIters=5000)
inl=inl.ravel()>0; err=np.linalg.norm((P@M[:,:2].T+M[:,2])-Q,axis=1)[inl]
print('pontos',len(m),'dentro',inl.sum(),'erro medio',err.mean().round(2),'\n',M.round(3))
top=60; H,W=a.shape[:2]                      # 60 px a mais em cima
M2=M.copy(); M2[1,2]+=top
warp=cv2.warpAffine(b,M2,(W,H+top),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0))
cov=cv2.warpAffine(np.full(b.shape[:2],255,np.uint8),M2,(W,H+top)); print('cobertura da faixa',(cov[:top+12]>0).mean(1).min())
base=np.zeros((H+top,W,3),np.float32); base[top:]=a
# casa a cor da segunda com a primeira na região comum perto da emenda
r=slice(top,top+60); g=warp[r].reshape(-1,3).astype(np.float32); h=a[:60].reshape(-1,3).astype(np.float32)
warp=warp.astype(np.float32)
for c in range(3):
    k,o=np.polyfit(g[:,c],h[:,c],1); warp[:,:,c]=warp[:,:,c]*k+o; print('cor',c,round(k,3),round(o,1))
al=np.zeros((H+top,1,1),np.float32); al[top+2:]=1; n=14; al[top+2:top+2+n,0,0]=np.linspace(0,1,n)
out=np.clip(base*al+warp*(1-al),0,255).astype(np.uint8)
cv2.imwrite('foto/junta.png',out)
h16=round(W*9/16); y0=int(sys.argv[1]) if len(sys.argv)>1 else 18
f=cv2.resize(out[y0:y0+h16],(1920,1080),interpolation=cv2.INTER_LANCZOS4); cv2.imwrite('foto/irmao_final.png',f)
cv2.imwrite('foto/ver_topo.jpg',f[:420,560:1360])
