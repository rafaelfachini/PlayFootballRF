"""Edit decision list. Times are local to each audio part (seconds, from Whisper).
Each shot runs until the next shot's start (or the end of the part).
  (t, "yt",  "<cut>@<ss>", "", desc, opt)  -> footage/cuts/<cut>.mp4 from about <ss> s (the assembler moves the start to
                                             the nearest window with no internal cut/effect)
  (t, "img", "<file>",     "", desc, opt)  -> photo in images/ (Ken Burns)
  (t, "mg",  "<card id>",  "", "", {})     -> full-screen card from mg/cards_list.json (start comes from the card list)
opt: slow=<factor> (0.5 = half speed), fifa=True ("IMAGENS: FIFA" bar; keep the shot <= 5 s), label="<stamp>",
     fallback="<cut>@<ss>" (used only while the clip has not been downloaded yet)
Overlay cards (alpha) are placed automatically from mg/cards_list.json over whatever footage is running.
"""
S = {
 "A": [
  (0.0,  "yt", "02_1@4",  "", "arquibancada lotada do Lusail", {"slow": .6}),
  (5.0,  "yt", "01_1@15", "", "fogos sobre o Lusail", {"slow": .7}),
  (10.2, "img", "messi_taca.jpg", "", "Messi levantando a taça", {"fifa": True}),
  (14.6, "yt", "05_1@5",  "", "argentinos comemorando", {}),
  (18.0, "yt", "07_1@4",  "", "Lusail por dentro, torcida", {}),
  (24.0, "img", "althumama_03.jpg", "", "guindastes: o Catar se preparando por uma década", {}),
  (29.5, "yt", "08_1@6",  "", "Doha de carro à noite", {}),
  (36.0, "yt", "09_1@4",  "", "estação de metrô", {}),
  (39.0, "img", "metro_02.jpg", "", "estação de metrô", {}),
  (41.5, "img", "metro_03.jpg", "", "vagão do metrô", {}),
  (43.6, "img", "airport_02.jpg", "", "aeroporto Hamad", {}),
  (46.3, "img", "lusail_03.png", "", "Lusail vista do alto", {}),
  (48.6, "yt", "11_1@4",  "", "Lusail de carro", {}),
  (51.5, "yt", "13_1@4",  "", "gramado e arquibancada climatizados", {}),
  (55.0, "yt", "21_1@4",  "", "estádio no deserto", {}),
  (59.6, "mg", "a_money", "", "", {}),
  (69.8, "yt", "03_1@6",  "", "torcedores no Lusail", {}),
  (74.0, "yt", "07_2@4",  "", "torcedores indo embora", {}),
  (78.0, "yt", "33_1@3",  "", "estádio vazio, plano aberto", {}),
  (88.0, "yt", "43_1@4",  "", "974 (prévia do último)", {}),
 ],
 "B": [
  (0.0,  "yt", "06_1@4",  "", "chegando ao Lusail", {}),
  (7.5,  "img", "lusail_05.png", "", "fachada dourada do Lusail", {}),
  (13.0, "yt", "07_1@24", "", "Lusail por dentro", {}),
  (18.0, "yt", "12_1@4",  "", "Lusail, marina", {}),
  (22.5, "yt", "07_1@14", "", "cadeiras do Lusail", {}),
  (27.0, "img", "lusail_01.jpg", "", "projeto do Lusail", {}),
  (32.0, "yt", "15_1@4",  "", "Lusail Boulevard", {}),
  (35.2, "img", "lusail_04.jpg", "", "projeto do bairro de Lusail", {}),
  (39.4, "yt", "06_2@6",  "", "Lusail à noite (pausa 'será que virou?')", {}),
  (41.8, "yt", "02_1@20", "", "Lusail lotado: palco de finais", {}),
  (48.0, "yt", "16_1@4",  "", "festa do título", {}),
  (54.1, "yt", "07_2@12", "", "torcedores no Lusail", {}),
  (58.0, "yt", "18_1@4",  "", "laser na final da Copa Árabe", {"slow": .6, "fifa": True}),
  (62.0, "yt", "02_1@14", "", "Lusail lotado", {}),
  (67.0, "yt", "06_1@14", "", "Lusail à noite", {}),
  (74.6, "mg", "b_finalissima", "", "", {}),
  (80.0, "img", "albayt_03.png", "", "Al Bayt, a tenda", {}),
  (86.9, "img", "albayt_01.jpg", "", "Al Bayt por dentro", {}),
  (92.5, "yt", "22_1@0.3", "", "parque do Al Bayt", {}),
  (97.6, "yt", "21_1@8",  "", "cadeiras do Al Bayt", {}),
 ],
 "C": [
  (0.0,  "yt", "23_1@4",  "", "Al Bayt", {}),
  (5.5,  "yt", "13_1@4",  "", "fileiras de cadeiras", {}),
  (9.8,  "yt", "19_1@4",  "", "Al Bayt hoje, sem obras", {}),
  (16.5, "yt", "24_1@4",  "", "abertura da Copa Árabe 2025", {"slow": .6, "fifa": True}),
  (21.0, "img", "albayt_01.jpg", "", "Al Bayt lotado", {}),
  (26.4, "mg", "c_albayt_vs", "", "", {}),
  (33.8, "yt", "20_1@4",  "", "entorno do Al Bayt à noite", {}),
  (39.5, "img", "albayt_02.jpg", "", "Al Bayt (e o hotel?)", {}),
  (46.5, "yt", "40_2@4",  "", "Ahmad bin Ali por fora", {}),
  (52.0, "yt", "25_2@4",  "", "argentinos no Ahmad bin Ali", {}),
  (58.5, "yt", "26_1@6",  "", "arquibancada do Ahmad bin Ali", {}),
  (68.3, "yt", "extra_flamengo_1@1", "", "torcedor do Flamengo em Doha", {}),
  (72.5, "yt", "extra_flamengo_2@1", "", "rubro-negros na arquibancada", {"slow": .7}),
  (77.5, "mg", "c_ahmad_vs", "", "", {}),
  (84.7, "yt", "26_1@16", "", "arquibancada superior", {}),
  (88.7, "img", "educationcity_01.jpg", "", "fachada da Cidade da Educação", {}),
  (94.5, "yt", "27_3@4",  "", "fachada de triângulos", {}),
  (100.8,"img", "educationcity_02.jpg", "", "estádio lotado", {}),
 ],
 "D": [
  (0.0,  "yt", "extra_palmeiras_1@3.1", "", "palmeirenses no Catar", {}),
  (4.6,  "yt", "28_1@4",  "", "Cidade da Educação por dentro", {}),
  (13.0, "mg", "d_placares", "", "", {}),
  (21.6, "yt", "27_1@4",  "", "torcedores chegando ao estádio", {}),
  (27.0, "yt", "27_2@4",  "", "entorno do estádio", {}),
  (31.5, "yt", "28_1@14", "", "estádio cheio", {}),
  (38.0, "yt", "29_1@4",  "", "torcida na arquibancada", {}),
  (45.4, "mg", "d_educ_vs", "", "", {}),
  (52.8, "yt", "27_3@14", "", "plano aberto do estádio", {}),
  (59.6, "yt", "32_1@4",  "", "Khalifa por fora", {}),
  (66.0, "img", "khalifa_03.jpg", "", "Khalifa por dentro", {}),
  (72.0, "yt", "31_1@6",  "", "Khalifa à noite", {}),
  (75.6, "img", "khalifa_04.jpg", "", "Khalifa lotado (final da Sub-17)", {}),
  (80.5, "yt", "30_1@4",  "", "área do Khalifa e do Aspire", {}),
  (85.2, "yt", "34_2@4",  "", "jogo nos campos de treino do Aspire", {}),
  (94.2, "img", "khalifa_02.jpg", "", "Khalifa iluminado (só a final no estádio)", {}),
  (99.9, "yt", "36_1@0.5", "", "Al Janoub à noite, quase vazio", {}),
  (105.0,"yt", "38_1@14", "", "Al Janoub por dentro", {}),
 ],
 "E": [
  (0.0,  "img", "aljanoub_ext.jpg", "", "Al Janoub por fora: a casca em forma de vela", {}),
  (6.5,  "yt", "39_1@4",  "", "teto do Al Janoub por dentro", {}),
  (13.0, "img", "althumama_02.jpg", "", "Al Thumama", {}),
  (16.5, "img", "althumama_01.jpg", "", "Al Thumama lotado", {}),
  (20.5, "yt", "41_1@4",  "", "Al Thumama por fora", {}),
  (28.5, "yt", "38_1@4",  "", "Al Janoub cheio (Austrália x Coreia)", {}),
  (35.5, "yt", "36_1@10", "", "torcedores no Al Janoub", {}),
  (40.8, "yt", "37_1@2.4", "", "jogo da liga do Catar", {}),
  (47.0, "yt", "20_1@4",  "", "estádio quase vazio à noite", {}),
  (53.6, "yt", "20_1@12", "", "área vazia à noite (a 'foto do abandono')", {}),
  (56.7, "yt", "39_1@18", "", "Al Janoub: segue recebendo jogos", {}),
  (62.4, "yt", "33_1@12", "", "estádio silencioso", {"slow": .7}),
  (67.3, "yt", "43_1@9.5", "", "974", {}),
  (72.0, "yt", "43_2@0.3", "", "contêineres do 974", {}),
  (86.4, "yt", "46_1@4.0", "", "974 visto de fora (contêiner 'Welcome')", {"slow": .6}),
  (92.7, "yt", "43_3@6.1", "", "974 por dentro", {}),
  (95.4, "yt", "extra_974_1@3.6", "", "torcedores brasileiros no 974", {}),
  (98.8, "yt", "43_3@1",  "", "974: o último jogo da Copa", {}),
  (103.8,"img", "s974_01.jpg", "", "Ras Abu Aboud (área do 974) + card de checagem", {}),
 ],
 "F": [
  (7.9,  "yt", "43_1@0.3", "", "974 de pé, com as placas da Copa", {}),
  (14.1, "yt", "43_3@13", "", "974 recebendo jogos", {}),
  (20.9, "yt", "46_1@8.0", "", "974 à noite, visto do alto (Omã x Comores)", {"slow": .52}),
  (28.0, "yt", "43_2@14.8", "", "974 de pé", {"slow": .5}),
  (33.9, "yt", "06_1@20", "", "Lusail à noite", {}),
  (39.8, "yt", "32_1@4",  "", "Khalifa conservado: não virou ruína", {}),
  (44.4, "yt", "16_1@11", "", "festa no Boulevard de Lusail", {}),
  (48.0, "yt", "24_2@4",  "", "estádio lotado na Copa Árabe", {"slow": .6, "fifa": True}),
  (51.0, "yt", "extra_flamengo_2@5", "", "torcida do Flamengo", {}),
  (55.5, "yt", "21_1@7.6", "", "cadeiras", {}),
  (60.0, "yt", "13_1@4",  "", "fileiras de cadeiras", {}),
  (63.9, "yt", "28_1@10", "", "estádio do tamanho da Copa", {}),
  (68.6, "mg", "f_checklist", "", "", {}),
  (75.6, "yt", "34_2@10", "", "Sub-17 nos campos de treino", {}),
  (82.0, "yt", "18_1@10", "", "estádio iluminado: vitrine", {"slow": .6, "fifa": True}),
  (87.0, "yt", "06_2@14", "", "Lusail à noite, esperando a próxima final", {}),
 ],
 "G": [
  (0.0,  "yt", "06_2@22", "", "Lusail à noite", {}),
  (2.0,  "mg", "g_cta", "", "", {}),
  (11.8, "yt", "01_1@24", "", "fogos sobre o Lusail", {"slow": .7}),
 ],
}

# requested dramatic pauses: (part, local time inside the pause, extra seconds)
EXTRA_PAUSES = [
    ("B", 41.40, 0.8),    # "Então, será que virou?" ... "Não"
    ("G", 19.55, 1.0),    # "por aqui," ... "Fui!"
]
END_SILENCE = 1.0          # silence after the last word

# region of each clip that is kept (x0, y0, x1, y1 as fractions) to hide watermarks / burned-in text
WATERMARK_CROP = {
    "06_1": (0.18, 0.18, 1.0, 1.0), "06_2": (0.18, 0.18, 1.0, 1.0),     # "Explore with Qasim 4K" logo (top-left)
    "07_1": (0.16, 0.0, 1.0, 0.84), "07_2": (0.16, 0.0, 1.0, 0.84),     # "4K Qatar Walks" (bottom-left)
    "11_1": (0.16, 0.0, 1.0, 0.84), "20_1": (0.16, 0.0, 1.0, 0.84),     # "4K Qatar Walks" (bottom-left)
    "08_1": (0.0, 0.0, 0.88, 0.88),                                      # "J UTAH" (bottom-right)
    "25_2": (0.10, 0.22, 1.0, 1.0),                                      # round channel logo (top-left)
    "12_1": (0.0, 0.0, 0.88, 0.88),                                      # PowerDirector (bottom-right)
    "19_1": (0.0, 0.12, 0.88, 1.0), "19_2": (0.0, 0.12, 0.88, 1.0),     # YouTube icon (top-right)
    "03_1": (0.0, 0.0, 1.0, 0.88), "03_2": (0.0, 0.0, 1.0, 0.88),       # InShot (bottom-right)
    "40_1": (0.0, 0.0, 0.86, 0.86), "40_2": (0.0, 0.0, 0.86, 0.86),     # stadium caption (bottom-right)
    "13_1": (0.09, 0.09, 1.0, 1.0),                                      # "Qatar 2022" (top-left)
    "34_1": (0.13, 0.13, 1.0, 1.0), "34_2": (0.13, 0.13, 1.0, 1.0),     # "The memories I make" (top-left)
    "09_1": (0.0, 0.0, 0.88, 0.88),
    "46_1": (0.0, 0.34, 0.64, 0.98),                                     # "SUBSCRIBED" button (top-right)                                      # location caption (bottom-right)
    "extra_palmeiras_1": (0.1, 0.0, 0.9, 0.8),                           # "Resenha Alviverde" / "Inscreva-se" (bottom)
}
# clips whose usable part is limited (burned-in text outside this range)
CLIP_RANGE = {"22_1": (0.0, 5.5), "13_1": (0.0, 13.0), "37_1": (2.3, 9.5), "43_1": (0.0, 15.0),
              "32_1": (0.0, 13.0), "46_1": (4.0, 11.8), "41_1": (0.0, 11.0)}
# stretches with transition effects that scene detection does not catch (seen in the review sheet)
EXCLUDE = {"43_3": [(9.0, 12.8)]}

MUSIC_ORDER = ["audio/musica/beat_your_competition.mp3", "audio/musica/great_pig_in_the_sty.mp3", "audio/musica/duty_calls.mp3"]
