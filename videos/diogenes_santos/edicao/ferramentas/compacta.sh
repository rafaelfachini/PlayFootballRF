# 1080p final abaixo de 500 MB: duas passadas, com o áudio aprovado (mus/mix_final.wav)
X="-c:v libx264 -preset medium -profile:v high -pix_fmt yuv420p -b:v 6350k -maxrate 16M -bufsize 24M -g 60 -passlogfile tst/x264"
ffmpeg -y -v error -i build/diogenes_final.mp4 -map 0:v $X -pass 1 -an -f null - && echo passada1 $(date +%T)
ffmpeg -y -v error -i build/diogenes_final.mp4 -i mus/mix_final.wav -map 0:v -map 1:a $X -pass 2 -c:a aac -b:a 320k -ar 48000 -t 565.8 -movflags +faststart ../DIOGENES_FINAL_1080p.mp4 && echo pronto $(date +%T)
