# trechos recortados dos vídeos verticais (acompanham o rosto ou a bola); rodar na pasta da edição, junto com prep.py (fotos e logos)
python3 pan.py 09_1 13.0 16.95 09b "13,.5,.43,1;14,.5,.42,1;14.6,.5,.43,1;15.2,.5,.46,1;15.8,.5,.5,1;16.8,.5,.51,1"
python3 pan.py 47_1 3.4 8.6 47a "3.4,.5,.56,1;4.4,.5,.56,1;4.75,.5,.49,1;5.0,.5,.40,1;5.4,.5,.35,1;5.9,.5,.36,1;6.2,.5,.39,1;6.8,.5,.44,1;7.6,.5,.52,1;8.4,.5,.56,1"
python3 pan.py 47_1 24.6 29.2 47c "24.6,.5,.33,1;25,.5,.36,1;25.8,.5,.42,1;26.4,.5,.46,1;27,.5,.45,1;27.4,.5,.46,1;28.4,.5,.46,1"
python3 pan.py 48_1 19.4 25.9 48c "19.4,.5,.48,1;20.6,.5,.48,1;21.8,.5,.48,1;22.2,.5,.44,1;23.2,.5,.42,1;23.6,.5,.42,1;24,.5,.40,1;25.8,.5,.37,1"
python3 pan.py 48_1 29.2 33.7 48d "29.2,.5,.40,1;30.6,.5,.42,1;31,.5,.42,1;31.4,.5,.40,1;31.7,.5,.40,1;32.4,.5,.38,1;33.4,.5,.38,1"
python3 pan.py 48_1 17.78 19.85 48e "17.8,.5,.45,1;18.4,.5,.45,1;19.8,.5,.48,1"
python3 pan.py 49_1 8.72 10.62 49a "8.72,.5,.47,1; 9.6,.5,.46,1; 10.6,.5,.46,1"
python3 pan.py 49_1 16.92 19.75 49b "16.92,.5,.47,1; 17.8,.5,.46,1; 18.5,.5,.40,1; 19.75,.5,.41,1"
python3 reframe.py 07_1 13.4 18.6 07a --alvo .45
python3 reframe.py 07_1 18.4 25.8 07b --alvo .45
python3 reframe.py 09_1 0.1 3.95 09a --alvo .42
python3 reframe.py 28_1 58.9 64.3 28a --alvo .42
python3 reframe.py 30_1 20.3 24.4 30a --y0 .18 --alvo .4
python3 reframe.py 30_1 57.6 63.6 30b --y0 .18 --alvo .4
python3 reframe.py 30_1 14.86 17.5 30c --y0 .18 --alvo .4
ffmpeg -y -ss 0 -t 2.6 -i footage/cuts/27_1.mp4 -vf "fps=30,delogo=x=808:y=170:w=200:h=165,crop=1080:1290:0:150" -an -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p footage/cuts/27a.mp4
ffmpeg -y -ss 5.3 -t 2.4 -i footage/cuts/27_1.mp4 -vf "fps=30,delogo=x=808:y=170:w=200:h=165,crop=1080:1400:0:60" -an -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p footage/cuts/27b.mp4
ffmpeg -y -ss 85.72 -t 3.12 -i footage/cuts/50_1.mp4 -vf "delogo=x=1090:y=18:w=160:h=100,fps=30" -an -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p footage/cuts/50a.mp4
ffmpeg -y -ss 28.8 -t 3.8 -i footage/cuts/14_1.mp4 -vf "crop=882:496:165:112,scale=1920:1080:flags=lanczos,fps=30" -an -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p footage/cuts/14a.mp4
ffmpeg -y -ss 85.7 -t 3.0 -i footage/cuts/14_1.mp4 -vf "crop=882:496:165:112,scale=1920:1080:flags=lanczos,fps=30" -an -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p footage/cuts/14b.mp4
ffmpeg -y -loop 1 -framerate 30 -t 8 -i foto/irmao_final.png -c:v libx264 -preset slow -crf 10 -pix_fmt yuv420p footage/cuts/ftirmao.mp4   # foto do irmão, parada; feita por junta_foto.py com as duas fotos que o Rafa enviou (foto/irmao1.png e irmao2.png), que não estão no repositório porque ele é público
