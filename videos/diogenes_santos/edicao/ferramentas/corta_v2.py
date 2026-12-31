import numpy as np, subprocess, json, wave
SR=44100; SRC="narracao_diogenes_final_109x.mp3"
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",SRC,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32)
D=int(round(100/30*SR))                                    # 100 quadros exatos
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for t in np.arange(493.36,493.92,.04): print(f"{t:.2f}:{db(a[int(t*SR):int((t+.04)*SR)]):.0f}",end=' ')
print()
for t in np.arange(496.7,497.24,.04): print(f"{t:.2f}:{db(a[int(t*SR):int((t+.04)*SR)]):.0f}",end=' ')
print()
best=min((max(db(a[int((c-.02)*SR):int((c+.02)*SR)]),db(a[int((c-.02)*SR)+D:int((c+.02)*SR)+D])),c) for c in np.arange(493.58,493.80,.005))
c0=int(best[1]*SR); print("corte",best[1],"nivel",best[0])
n=int(.015*SR); w=np.linspace(0,1,n,dtype=np.float32)
out=np.concatenate([a[:c0-n],a[c0-n:c0]*np.sqrt(1-w)+a[c0-n+D:c0+D]*np.sqrt(w),a[c0+D:]])
assert len(out)==len(a)-D
with wave.open("narracao_diogenes_final_109x_v2.wav","wb") as f:
    f.setnchannels(1); f.setsampwidth(3); f.setframerate(SR)
    f.writeframes((np.clip(out,-1,1)*8388607).astype("<i4").view(np.uint8).reshape(-1,4)[:,:3].tobytes())
S=json.load(open("diogenes_final_words.json")); N=[]; d=100/30
for s in S:
    if s["start"]>493.6 and s["end"]<497: print("sai:",s["text"]); continue
    if s["start"]>496.9:
        s["start"]=round(s["start"]-d,3); s["end"]=round(s["end"]-d,3)
        for x in s["words"]: x["s"]=round(x["s"]-d,3); x["e"]=round(x["e"]-d,3)
    N.append(s)
json.dump(N,open("diogenes_final_words_v2.json","w"),ensure_ascii=False,indent=0)
print(len(S),len(N),"duracao",len(out)/SR)
