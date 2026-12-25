"""Arquivo só com os trechos corrigidos, para o Rafa aprovar (cada trecho com a minutagem do vídeo na tela).
uso: python3 scripts/trechos_correcoes.py <video.mp4> <saida.mp4> "39.6-47.2" "193.8-199.5" ...
Sai em 540p; a minutagem no canto é a do vídeo completo (para conferir com a lista de correções)."""
import sys, subprocess, os, tempfile

src, out, *spans = sys.argv[1:]
font = "mg/fonts/BebasNeue-Regular.ttf"
tmp = tempfile.mkdtemp()
parts = []
for i, sp in enumerate(spans):
    a, b = map(float, sp.split("-"))
    p = os.path.join(tmp, f"{i:02d}.mp4")
    tc = f"%{{eif\\:floor((t+{a})/60)\\:d}}\\:%{{eif\\:mod(floor(t+{a})\\,60)\\:d\\:2}}"
    vf = (f"scale=960:540,drawbox=x=14:y=14:w=150:h=46:color=black@0.6:t=fill,"
          f"drawtext=fontfile={font}:text='{tc}':fontcolor=white:fontsize=40:x=30:y=18")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a:.3f}", "-vf", vf,
                    "-af", "afade=t=in:d=0.15,afade=t=out:st=%.3f:d=0.15" % (b - a - 0.15),
                    "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", p], check=True)
    parts.append(p)
lst = os.path.join(tmp, "l.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out], check=True)
print(out)
