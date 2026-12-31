# 1080p final em duas partes, sem recomprimir a imagem: corte em 362,333 s (quadro 10870), no começo do card do capítulo 6, no silêncio da voz
ffmpeg -v error -y -i build/diogenes_final.mp4 -map 0:v -c copy -f segment -segment_times 362.32 -reset_timestamps 1 -segment_format mp4 parte_%d.mp4
C=17392000   # a mesma posição no áudio aprovado: 10870 quadros x 1600 amostras (48 kHz)
ffmpeg -v error -y -i parte_0.mp4 -i mus/mix_final.wav -filter_complex "[1:a]atrim=end_sample=$C,asetpts=N/SR/TB[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 320k -movflags +faststart DIOGENES_1080p_PARTE_1.mp4
ffmpeg -v error -y -i parte_1.mp4 -i mus/mix_final.wav -filter_complex "[1:a]atrim=start_sample=$C:end_sample=27158400,asetpts=N/SR/TB[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 320k -movflags +faststart DIOGENES_1080p_PARTE_2.mp4
