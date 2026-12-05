"""Roteiro de cenas (EDL) do vídeo do Musiala, sincronizado com audio/musiala_narracao.mp3 (8:12) — versão 1 (dezembro de 2026).

Segue o modelo aprovado do Garnacho (scripts/edl_garnacho.py e MODELO_EDICAO.md). Cada cena começa numa palavra da narração
(at("frase") = início da primeira palavra, pelo Whisper com tempo por palavra: transcripts/musiala_final_words.json) e vai até o
começo da cena seguinte. As janelas de cada corte foram conferidas na folha de contato (lista_cortes_youtube.md, seções
"Conferência dos cortes baixados").

Tipos de cena: clip(corte, ss, slow), img(foto), card(params), split(painéis), insta(print com zoom e marca-texto).
Sobreposições (OVER): cards com fundo transparente por cima das cenas. Os tempos em "cue" são absolutos.
GRADE: P&B da piada dos nomes (do primeiro som da tentativa até a primeira palavra do roteiro depois dela) e cor fria e
dessaturada nas cenas sensíveis (as quedas e as crises). Tema de epilepsia: nenhum flash, nenhuma piscada.
"""
import json, re, unicodedata, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_words = [w for s in json.load(open(os.path.join(ROOT, "transcripts/musiala_final_words.json"))) for w in s["words"]]


def _n(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in t if unicodedata.category(c) != "Mn"))


_tok = []
for w in _words:
    for k in _n(w["w"]): _tok.append((k, w["s"], w["e"]))


def at(phrase, after=0.0, end=False):
    key = _n(phrase)
    for i in range(len(_tok) - len(key) + 1):
        if _tok[i][1] >= after - 0.01 and [x[0] for x in _tok[i:i + len(key)]] == key:
            return _tok[i + len(key) - 1][2] if end else _tok[i][1]
    raise KeyError(f"frase não encontrada: {phrase!r} depois de {after}")


AUDIO = "audio/musiala_narracao.mp3"
PLAYER = ("Musiala", "musiala")
# pausas longas (momentos de tensão, intervalos para anúncio): batida grave e câmera lenta, a imagem nunca para
PAUSES = [at("no tempo", end=True), at("seis meses fora", end=True), at("nunca confirmou", end=True), at("todo mundo", 188, end=True),
          at("mais uma crise", end=True), at("com remédio", end=True), at("até 2027", end=True), at("fica sombrio", end=True),
          at("outra lesão", end=True), at("portas fechadas", end=True), at("o corpo deixa", end=True)]
# P&B (deliverables/diferencas_roteiro_audio.md, conferido pela energia do áudio) e cor fria nas cenas sensíveis
GRADE = [(251.45, 253.99, "bw"), (311.96, 316.31, "bw"), (324.33, 328.17, "bw"),
         (at("o musiala cai"), at("e aí o musiala vai"), "cold"),
         (at("veio mais uma crise"), at("ele treinou"), "cold"),
         (at("e mais na mesma semana"), at("a imprensa inglesa"), "cold")]
# trilha (scripts/trilha_musica.py): troca de música em cada capítulo; Duty Calls nos polêmicos, Defying Gravity nos tensos;
# cada faixa continua de onde parou; corte seco nos trechos P&B. fim_util = antes do fade/silêncio final do arquivo
MUSICA = dict(faixas={"great_pig": ("audio/musica/the_great_pig_in_the_sty.mp3", 121.0),
                      "duty_calls": ("audio/musica/duty_calls.mp3", 92.0),
                      "defying_gravity": ("audio/musica/defying_gravity.mp3", 209.0)},
              partes=[(0, "great_pig"),                          # abertura + cap. 1 O GAROTO
                      (at("fevereiro de 2025"), "defying_gravity"),  # cap. 2 OS SINAIS (tenso)
                      (at("o diagnóstico"), "great_pig"),         # cap. 3 O DIAGNÓSTICO
                      (at("agora pensa"), "duty_calls"),          # cap. 4 AS CONTAS (polêmico)
                      (at("é aqui que"), "defying_gravity"),      # cap. 5 FICA SOMBRIO (tenso)
                      (at("o outro lado"), "duty_calls")])        # cap. 6 O OUTRO LADO (polêmico)

# recortes contra logo/placar/texto (x0, y0, x1, y1; mesma proporção nos dois eixos = sem distorção)
_TR, _TL, _BR, _BL, _C = (0, .12, .88, 1), (.12, .12, 1, 1), (0, 0, .88, .88), (.12, 0, 1, .88), (.1, .1, .9, .9)
_TOP = (0, .12, .88, 1)
WATERMARK_CROP = {
    "01_1": _TR, "01_2": _TR, "01_3": _TR, "03_1": (.07, .14, .93, 1), "04_1": _TR, "05_1": (0, .06, .88, .94), "06_1": _TR,
    "09_1": _TR, "09_2": _TR, "09_3": _TR, "11_1": (.075, .15, .925, 1), "15_1": _TR, "19_1": _TR, "19_2": _TR, "23_1": _TR, "24_1": _TR,
    "24_2": _TR, "25_1": (.08, 0, 1, .92), "29_1": _TR, "31_1": _TR, "35_1": _TR, "37_1": _TR, "40_1": _TR, "43_1": _TL,
    "46_1": (0, .06, .88, .94), "47_1": _BR, "49_1": _TR, "50_1": (.05, .05, .95, .95), "51_1": (0, .06, .88, .94), "54_1": _BR,
    "56_1": _TR, "56_2": _TR, "57_1": _TR, "57_2": _TR, "59_1": _C, "59_2": _C, "61_1": _TR, "62_1": _TR, "65_1": _C,
    "68_1": (.06, .12, .94, 1), "69_1": _TOP, "69_2": _TOP, "70_1": _TOP, "71_1": _TOP, "73_2": _TOP, "74_1": _TL,
    "75_1": (0, .1, .9, 1), "76_1": (.05, .05, .95, .95), "78_1": (0, .1, .9, 1), "79_1": (.1, .1, 1, 1), "82_1": _TL,
    "83_1": (0, .1, .9, 1), "84_1": (.11, 0, .89, .78), "87_1": (0, .1, .9, 1)}
# trechos proibidos (texto na tela, piscadas, outra pessoa, o Musiala no chão de perto)
EXCLUDE = {
    "01_1": [(20.6, 23.4), (29.4, 99)], "01_2": [(0, 7.0), (21.7, 99)], "01_3": [(20, 21.2)], "04_1": [(17, 21), (248, 999)],
    "05_1": [(87.7, 90.2)], "06_1": [(59.8, 61.6), (205, 999)], "09_1": [(8.4, 12)], "09_3": [(6.8, 99)], "11_1": [(0, .7), (5.8, 7.6)],
    "19_1": [(7.3, 14.4), (25.8, 99)], "19_2": [(0, 12.4), (17.4, 24.1)], "21_1": [(0, 4.9), (16.6, 22.6)],
    "23_1": [(0, 14), (26.4, 31), (53.6, 99)], "24_1": [(6, 16)], "26_1": [(7.4, 12)], "26_2": [(25.3, 99)], "29_1": [(3, 99)],
    "37_1": [(2.1, 4.4)], "44_1": [(0, 3), (7.35, 8.45), (33.4, 35), (39.2, 40), (42.7, 43.4), (50.6, 52), (56.7, 57.1), (84, 133)],
    "45_1": [(0, 8.6), (81.6, 83.7), (121.9, 124.8), (144.1, 144.7), (172.4, 173), (197.7, 999)],
    "46_1": [(0, 4.5), (20.1, 22.1), (39.1, 41.1), (50.2, 51.8), (112, 999)], "47_1": [(0, 8.2), (51.5, 55.5), (76.4, 999)],
    "49_1": [(6.9, 52), (54.8, 99)], "50_1": [(8.5, 10.5)], "51_1": [(4.4, 6)], "52_1": [(0, 6.9), (17.5, 99)],
    "55_1": [(19.8, 22), (46.2, 46.6), (61.9, 63.4)], "56_1": [(13.3, 20)], "56_2": [(13.5, 20), (28.1, 99)], "57_2": [(0, 4)],
    "59_1": [(0, 4.9), (32, 99)], "59_2": [(3, 21.7)], "60_1": [(0, 9.1), (12.7, 99)], "60_2": [(0, 19.8)],
    "61_1": [(0, 21.8), (23.6, 32.7), (35.3, 999)], "62_1": [(0, 204), (222, 999)], "64_1": [(3.5, 99)], "65_1": [(0, 6), (11, 26), (31, 99)],
    "68_1": [(6, 19.8), (24.3, 99)], "70_1": [(0, 12.7)], "71_1": [(19.3, 99)], "73_2": [(0, 12.4), (26.7, 99)],
    "75_1": [(0, 23), (43.2, 44.8), (140, 161), (306, 999)], "82_1": [(0, 197.9), (206.6, 999)],
    "83_1": [(0, 9.6), (84, 133.7), (142.6, 193.2), (211, 999)], "84_1": [(0, 34), (39, 99)]}

# falsos cortes da detecção de cena (câmera rápida), conferidos a 0,1 s: dentro destes intervalos é uma tomada só
SCENE_IGNORE = {"50_1": [(7.2, 8.4)]}

# fonte (vídeo do YouTube) de cada corte, lida do manifest; risco: red = transmissão, yellow = freeclip/lances (máx. 4 s e
# 2 usos por fonte), green = torcedor/drone, interview = entrevistas, coletivas e bastidores (sem limite)
_man = json.load(open(os.path.join(ROOT, "footage/cuts/manifest.json")))
SOURCE = {f"{m['n']:02d}_{m['k']}": m["id"] for m in _man}
_RED = ["02_2", "10_1", "15_1", "28_1", "32_1", "53_1", "65_1", "82_1"]
_GREEN = ["07_1", "14_1", "18_1", "22_1", "25_1", "38_1", "39_1", "39_2", "64_1", "85_1", "85_2"]
_IV = ["01_1", "03_1", "06_1", "09_1", "09_2", "13_1", "19_1", "20_1", "21_1", "23_1", "24_1", "24_2", "26_1", "31_1", "34_1", "35_1",
       "37_1", "40_1", "43_1", "56_1", "57_1", "58_1", "59_1", "60_1", "61_1", "62_1", "63_1", "69_1", "70_1", "71_1", "73_1",
       "74_1", "75_1", "76_1"]
TIER = {s: "yellow" for s in SOURCE.values()}
for c in _RED: TIER[SOURCE[c]] = "red"
for c in _GREEN: TIER[SOURCE[c]] = "green"
for c in _IV: TIER[SOURCE[c]] = "interview"
INTERVIEW = set()
SUPPORT = {"07_1", "14_1", "18_1", "25_1", "29_1", "35_1", "38_1", "39_1", "85_1", "justiz_muenchen_01.jpg", "mbstadium_01.jpg"}
SUPPORT_LONG_OK = set()
NOT_PLAYER = {"37_1", "40_1", "43_1", "57_2", "69_1", "69_2", "70_1", "71_1", "73_2", "74_1", "75_1", "76_1"}


def clip(cut, ss, slow=1.0, **o): return dict(k="clip", cut=cut, ss=ss, slow=slow, **o)
def img(f, fx=.5, fy=.5, z0=1.0, z1=1.12, **o): return dict(k="img", f=f, fx=fx, fy=fy, z0=z0, z1=z1, **o)
def card(**p): return dict(k="card", p=p)
def split(*panels): return dict(k="split", panels=[dict(cut=c, ss=s, t=t, **(o[0] if o else {})) for c, s, t, *o in panels])
def insta(f, box, lines, tHl, hlDur=1.8, **o): return dict(k="insta", img=f, box=box, lines=lines, tZoom=.3, tHl=tHl, hlDur=hlDur, **o)


S = []    # (início, cena)
OVER = []  # dict(t0, t1, p)
def sh(t, x): S.append((t, x))
def ov(t0, t1, **p): OVER.append(dict(t0=t0, t1=t1, p=dict(p, overlay=True)))
def chapter(t, n, name, sub, size=280): sh(t, card(type="B.title", num=f"CAPÍTULO {n}", name=name, sub=sub, nameSize=size))


# ---------------- BLOCO 1 — A GERAÇÃO ----------------
sh(0.0, clip("44_1", 8.55, .8))                                              # já começa com ele em campo, close
sh(at("nada bate"), clip("01_1", 6.2))                                      # close sério, entrevista do retorno
sh(at("ele surgiu"), clip("51_1", 20.0, .85))                                # close rindo
sh(at("jude"), split(("78_1", 90.6, at("jude")), ("03_1", .5, at("wirtz"), dict(cx=.22)), ("79_1", 84.0, at("pedri")),
                     ("87_1", 11.8, at("bukayo"))))
ov(at("jude"), at("os garotos"), type="B.checklist", fill=True,
   rows=[["BELLINGHAM", "INGLATERRA", True], ["WIRTZ", "ALEMANHA", True], ["PEDRI", "ESPANHA", True], ["SAKA", "INGLATERRA", True]],
   cue={"rowT.0": at("jude"), "rowT.1": at("wirtz"), "rowT.2": at("pedri"), "rowT.3": at("bukayo")})
sh(at("os garotos"), clip("47_1", 10.1))                                     # twixtor
sh(at("dominar o futebol") + .9, clip("19_2", 26.1))                       # chegando à Allianz de fone
sh(at("e o musiala tinha"), clip("04_1", 198.3))                            # comemorando em Mainz
sh(at("tão grande"), clip("05_1", 67.49, .55))                                # comemorando
sh(at("hoje aos 23"), clip("06_1", 54.2))                                   # sozinho no treino, de gorro
ov(at("23 anos"), at("e ninguém sabe"), type="A.age", n=23)
sh(at("e ninguém sabe"), clip("21_3", 7.9))                                 # close sério (seleção)

# ---------------- BLOCO 2 — QUEM ERA O MUSIALA ----------------
chapter(at("para entender o tamanho"), 1, "O GAROTO", "QUE IA DOMINAR O FUTEBOL")
sh(at("formado na base"), clip("11_1", 12.2))                               # criança em Wembley
sh(at("chegou ao bayern"), clip("09_1", 2.2))                               # novinho no Bayern, rindo no aquecimento
ov(at("16 anos"), at("com 18"), type="A.age", n=16, sub="CHEGA AO BAYERN")
sh(at("estreou pela seleção"), clip("82_1", 198.5))                         # a estreia, camisa 8 (🔴 3 s)
ov(at("com 18"), at("na eurocopa") + 2.0, type="A.age", n=18, sub="ESTREIA PELA SELEÇÃO")
sh(at("na eurocopa"), clip("50_1", 7.18, .39, interp=True))                # o Musiala de costas, camisa 10, comemorando na Euro 2024 (câmera lenta interpolada)
sh(at("terminou entre"), clip("15_1", 33.0))                                # comemorando com o Gündogan (🔴)
ov(at("terminou entre"), at("pelo bayern já"), type="B.mini", head="EUROCOPA 2024", big="ARTILHEIRO", label="ENTRE OS MELHORES DO TORNEIO")
sh(at("pelo bayern já"), clip("09_2", 4.4))                                  # título em Colônia com a torcida
sh(at("em 235"), clip("52_1", 14.3))                                       # comemorando, mão no peito
sh(at("e 6 títulos") + .06, clip("49_1", 2.22, .64))                      # com a Meisterschale em Colônia (2023)
ov(at("71 gols"), at("ele era aquele") + 1.0, type="A.status", rows=[["GOLS", "71", ""], ["JOGOS", "235", ""], ["TÍTULOS DA BUNDESLIGA", "6", ""]],
   cue={"rowT.0": at("71 gols"), "rowT.1": at("em 235"), "rowT.2": at("e 6 títulos")})
sh(at("ele era aquele"), clip("47_1", 13.6))
sh(at("dribla três"), clip("54_1", 128.62, .78))                                  # drible no meio de três
sh(at("como se a bola"), clip("46_1", 64.1))                                # bola colada no pé, de perto
sh(at("na alemanha falavam"), clip("21_2", 12.65, .95))                           # close sorrindo, escudo da DFB
ov(at("na alemanha falavam"), at("rosto da próxima década", end=True) + 1.1, type="A.frase", label="NA ALEMANHA:", text="O ROSTO DA PRÓXIMA DÉCADA",
   cue={"t2": at("o rosto")})

# ---------------- BLOCO 3 — O PROBLEMA ----------------
sh(at("só que o problema"), clip("01_3", 11.62, .95))                             # close
sh(at("daqueles que"), clip("19_2", 12.5))                                  # respondendo, close
sh(at("não é balada"), clip("24_2", 3.6))                                  # sorrindo no treino
ov(at("não é balada"), at("o problema do musiala é"), type="B.checklist",
   rows=[["BALADA", "NÃO É", False], ["DISCIPLINA", "NÃO É", False], ["TALENTO", "NÃO É", False], ["VONTADE", "NÃO É", False]],
   cue={"rowT.0": at("balada"), "rowT.1": at("disciplina"), "rowT.2": at("talento"), "rowT.3": at("vontade")})
sh(at("o problema do musiala é"), clip("01_1", 9.7, .82))                    # na esteira, recuperação
ov(at("o problema do musiala é"), at("e para entender como") + .8, type="A.frase", label="O PROBLEMA É", text="O PRÓPRIO CORPO", noBar=True,
   cue={"t2": at("o próprio corpo")})
sh(at("e para entender como"), clip("07_1", 5))                             # Allianz ao entardecer (drone, apoio)
sh(at("a gente precisa voltar"), clip("01_2", 7.2, .7))                     # treinando, câmera lenta na pausa

# ---------------- BLOCO 4 — OS SINAIS ----------------
chapter(at("fevereiro de 2025"), 2, "OS SINAIS", "FEVEREIRO DE 2025 A AGOSTO DE 2026")
sh(at("de muziala até"), clip("23_1", 40.3))                                # na arquibancada com a camisa 2030
ov(at("até 2030") - .2, at("dois meses depois"), type="B.mini", head="CONTRATO RENOVADO ATÉ", big="2030")
sh(at("é o maior contrato"), clip("24_1", .3))                              # no gramado da Allianz, de perto
sh(at("dois meses depois"), clip("58_1", 26.0))                             # coletiva, sério
sh(at("em abril eles"), clip("25_1", 5))                                    # autoestrada alemã (apoio)
sh(at("numa autoestrada"), clip("59_1", 11.0))                              # andando no CT
sh(at("ele e a irmã"), clip("21_1", 6.5))                                   # close
sh(at("os representantes"), clip("56_2", 3.1))                              # close de frente
sh(at("e a promotoria"), img("justiz_muenchen_01.jpg", .5, .45, 1.04, 1.16))
sh(at("dois assuntos"), clip("31_1", 3))                                    # entrevista
sh(at("o detalhe"), clip("59_2", 24.0))                                     # close na grade do CT
sh(at("o musiala é examinado"), clip("57_1", 3))                            # de terno, sério
ov(at("examinado"), at("ninguém fica") + .5, type="A.frase", label="ABRIL DE 2025:", text="SINTOMAS DE CRISES DE AUSÊNCIA",
   cue={"t2": at("sintomas")})
sh(at("crises de ausência") + .76, clip("26_2", 3))                         # coletiva, plano fixo ("Ninguém fica sabendo")
sh(at("em junho"), clip("09_1", 19.25, .7))                                      # no gramado, ao lado do Pavard
sh(at("boca"), clip("09_2", 8.0))                                          # comemorando com os companheiros
sh(at("cerca de 20"), clip("09_3", 3.7))                                    # perfilado, sério
ov(at("boca"), at("oficialmente"), type="B.scores", title="COPA DO MUNDO DE CLUBES • JUNHO DE 2025", rows=[["BAYERN", 2, 1, "BOCA JUNIORS"]], rowT=[.1])
sh(at("oficialmente"), clip("01_1", .5))                                    # na bicicleta com o fisioterapeuta
ov(at("oficialmente"), at("em julho"), type="A.status", rows=[["OFICIALMENTE", "PANTURRILHA", ""]], cue={"rowT.0": at("oficialmente")})
sh(at("em julho"), img("mbstadium_01.jpg", .5, .5, 1.04, 1.16))             # estádio da partida em Atlanta
sh(at("o choque"), clip("64_1", 0.0))                                       # o choque com o Donnarumma, da arquibancada (torcedor)
ov(at("contra o psg"), at("fratura"), type="B.scores", title="COPA DO MUNDO DE CLUBES • JULHO DE 2025", rows=[["PSG", 2, 0, "BAYERN"]], rowT=[.1])
sh(at("fratura"), clip("01_1", 18.18, .66))                                   # na piscina, recuperação
ov(at("fratura"), at("seis meses"), type="A.status", rows=[["FÍBULA", "FRATURA", "x"], ["TORNOZELO", "LESÃO", "x"]],
   cue={"rowT.0": at("fratura"), "rowT.1": at("lesão no tornozelo")})
sh(at("seis meses"), clip("06_1", 119.4, .68))                              # de volta ao treino, câmera lenta na pausa
ov(at("seis meses"), at("e segundo a imprensa"), type="B.mini", n=6, label="MESES FORA", square=True)
sh(at("e segundo a imprensa"), clip("85_1", 8.5))                           # Allianz iluminada (torcedor, apoio)
sh(at("2026", 156), clip("31_1", 30))                                       # entrevista na Champions
sh(at("madrid") - .16, clip("21_2", 5.1))                                   # close
ov(at("segundo a imprensa"), at("o lado dele") + .5, type="A.frase", label="SEGUNDO A IMPRENSA ALEMÃ:", text="TERIA TIDO UMA CRISE",
   cue={"t2": at("ele teria tido")})
sh(at("o lado dele"), clip("26_1", 15, .8))                                 # coletiva, câmera lenta na pausa
sh(at("até que chega"), clip("68_1", 20.0))                                 # no amistoso contra o Leipzig, de perto
sh(at("amistoso"), clip("01_3", 1.35, .85))                                  # em Leipzig com os companheiros
ov(at("amistoso"), at("o musiala cai"), type="B.scores", title="AMISTOSO DE PRÉ-TEMPORADA • AGOSTO DE 2026", rows=[["BAYERN", "", "", "LEIPZIG"]], rowT=[.1])
sh(at("o musiala cai"), clip("65_1", 7.6, .95))                             # sozinho e cedendo, de longe (🔴, cor fria)
sh(at("sem ninguém"), clip("21_1", 22.7, .9))                               # close (cor fria)
sh(at("poucos dias depois", 170), clip("44_1", 70.9))                            # no banco
sh(at("segundo tempo"), clip("04_1", 99.45))                                # em campo, conduzindo (cor fria)
sh(at("jogadores dos dois") + .14, clip("65_1", 26.95))                            # a roda, plano aberto (🔴)
sh(at("em volta dele"), clip("24_1", 16.2, .8))                             # braços cruzados, câmera lenta
sh(at("quatro dias"), clip("01_2", 19.45, .55))                              # entrevista ao ar livre, câmera lenta na pausa
ov(at("duas quedas"), at("e aí o musiala vai"), type="A.status", rows=[["QUEDAS EM 4 DIAS", "2", ""]], cue={"rowT.0": at("duas quedas")})
# print traduzido (scripts/prints/instagram_musiala_pt.json); o marca-texto termina antes do capítulo
sh(at("e aí o musiala vai"), insta("print_instagram_musiala_pt.png", [.54, .27, .70, .40],
                                    [[.6583, .3102, .6871, .3269], [.563, .3269, .6975, .3435], [.563, .3435, .5913, .3602]], at("instagram"), 1.5))

# ---------------- BLOCO 5 — O DIAGNÓSTICO ----------------
chapter(at("o diagnóstico"), 3, "O DIAGNÓSTICO", "CRISES DE AUSÊNCIA")
sh(at("disfunção"), clip("57_1", 14))                                       # de terno, sério
ov(at("disfunção"), at("epilepsia", end=True) + 1.0, type="A.frase", label="CAUSA:", text="DISFUNÇÃO NEUROLÓGICA LIGADA À EPILEPSIA")
sh(at("na prática"), clip("01_2", 15.2, .8))                                # perfil no escuro
sh(at("o musiala disse"), clip("56_1", 26.3))                               # respondendo, close
sh(at("disse que ele está"), clip("60_2", 20.0))                            # rindo no podcast
ov(at("tratável"), at("o técnico"), type="B.checklist", rows=[["TRATÁVEL", "SIM", True], ["OTIMISTA", "SIM", True], ["RISCO EXTRA", "NENHUM", True]],
   cue={"rowT.0": at("tratável"), "rowT.1": at("otimista"), "rowT.2": at("nenhum risco")})
sh(at("o técnico"), clip("40_1", 3))                                        # Kompany na coletiva
ov(at("o técnico"), at("as quedas"), type="A.lower", name="VINCENT KOMPANY", sub="TÉCNICO DO BAYERN")   # entra com a imagem dele (pedido do Rafa)
sh(at("as quedas"), clip("06_1", 26.6))                                     # treino
sh(at("que causou"), clip("19_1", 2.0))                                     # close respondendo
ov(at("mudança"), at("parecia", end=True), type="A.frase", label="KOMPANY:", text="MUDANÇA NO TRATAMENTO", cue={"t2": at("mudança") + .1})
sh(at("parecia"), clip("06_1", 183.5))                                      # passe com o preparador
sh(at("no meio de uma semana"), clip("35_1", 1))                            # treino de novembro (apoio)
sh(at("veio mais uma crise"), clip("01_1", 23.5, .7))                       # cor fria, câmera lenta na pausa
ov(at("em novembro"), at("ele treinou"), type="B.mini", head="NOVEMBRO", big="NOVA CRISE")
sh(at("ele treinou"), clip("13_1", 24.6, .95))                              # treinando de colete
sh(at("e os médicos"), clip("06_1", 65.5, .85))
sh(at("mas naquela"), clip("18_1", 32))                                     # Allianz vermelha à noite (apoio)
sh(at("o conselho"), clip("26_2", 12))                                      # coletiva
sh(at("e o presidente"), clip("70_1", 13.0))                                # Hoeneß no púlpito (P&B na tentativa do nome)
ov(at("presidente de honra"), at("já tinha dito") + .3, type="A.lower", name="ULI HOENESS", sub="PRESIDENTE DE HONRA DO BAYERN")
sh(253.99, clip("21_2", 5.2))                                               # close
sh(at("simplesmente"), clip("23_1", 48.0, .7))                              # no gramado, braços cruzados, câmera lenta na pausa
ov(at("é uma doença"), at("com remédio", end=True) + 1.2, type="A.frase", label="HOENESS:", text="“NÃO SE CURA, SÓ SE CONTROLA COM REMÉDIO”",
   cue={"t2": at("é uma doença") + .1})

# ---------------- BLOCO 6 — AS CONTAS ----------------
chapter(at("agora pensa"), 4, "AS CONTAS", "O LADO DO BAYERN")
sh(at("o musiala recebe"), clip("24_2", 9.5))                               # ao piano, de smoking
ov(at("25 milhões"), at("a revista"), type="B.mini", head="POR TEMPORADA", n=25, label="MILHÕES DE EUROS")
sh(at("a revista"), clip("23_1", 16.95, .84))                                     # camisa 2030
ov(at("bônus"), at("ele era o mais"), type="A.status", rows=[["BÔNUS DE ASSINATURA", "22 MILHÕES", ""]], cue={"rowT.0": at("bônus")})
sh(at("ele era o mais"), clip("24_1", 19.0))                                # segurando a camisa 2030
sh(at("harry kane"), clip("37_1", 128.5))                                   # Kane
sh(at("diagnóstico", 282), clip("01_1", 26.3))                              # flexões, recuperação
sh(at("em setembro"), clip("58_1", 4))                                      # coletiva da seleção
sh(at("e a previsão"), clip("21_3", 28.38, .88))                              # close (seleção)
ov(at("quatro semanas"), at("voltou contra"), type="A.status", rows=[["PREVISÃO", "4 SEMANAS", ""], ["FORA", "QUASE 8", "x"]],
   cue={"rowT.0": at("quatro semanas"), "rowT.1": at("quase oito")})
sh(at("voltou contra"), clip("54_1", 9.2))                                  # correndo
sh(at("contra o lille"), clip("84_1", 34.21, .77))                                # de volta contra o Lille
sh(at("muscular"), clip("01_1", 14.8, .8))                                  # recuperação
ov(at("fora até"), at("é aqui que"), type="B.mini", head="FORA ATÉ", big="2027")
chapter(at("é aqui que"), 5, "FICA SOMBRIO", "QUANDO O CASO DEIXA DE SER MÉDICO")

# ---------------- BLOCO 7 — FICA SOMBRIO ----------------
sh(at("no começo de novembro"), clip("31_1", 40))                           # entrevista
sh(311.96, clip("69_2", 1.0))                                               # Hoeneß (P&B #2)
ov(311.96, 316.31, type="A.lower", name="ULI HOENESS", sub="PRESIDENTE DE HONRA DO BAYERN")
sh(316.31, clip("59_1", 20))                                                # andando no CT
ov(316.31, at("semanas depois") - .1, type="B.mini", head="HOENESS, NUMA RÁDIO:", big="CONTRATO", label="JÁ NÃO CORRESPONDE")
sh(at("semanas depois"), clip("57_1", 22))                                  # de terno
sh(324.33, clip("69_1", 1.0))                                               # Rummenigge (P&B #3)
ov(324.33, 328.17, type="A.lower", name="KARL-HEINZ RUMMENIGGE", sub="EX-DIRETOR-EXECUTIVO DO BAYERN")
sh(328.17, clip("71_1", .5))                                                # Rummenigge em estúdio ("Na Sky")
sh(at("de que o musiala"), clip("56_2", 20.2))                              # close
sh(at("aqueles valores"), clip("31_1", 50))                                 # entrevista
ov(at("aqueles valores"), at("viáveis", end=True) + 1.0, type="A.frase", label="RUMMENIGGE, NA SKY:", text="“ESSES VALORES JÁ NÃO SÃO VIÁVEIS”",
   cue={"t2": at("aqueles valores") + .1})
sh(at("a ideia era"), clip("26_1", 25))                                     # coletiva
ov(at("reduzir"), at("repara") + 2.0, type="B.mini", head="A IDEIA:", big="REDUZIR", label="O SALÁRIO DELE")   # +2 s (pedido do Rafa)
sh(at("repara"), clip("60_1", 9.15, .9))                                    # podcast, sério
sh(at("com uma doença"), clip("57_1", 9.0))                                   # de terno, sério
sh(at("na televisão"), split(("69_2", 20, at("na televisão"), dict(cx=.6)), ("71_1", 10, at("pelos próprios"), dict(cx=.625))))  # os dois dirigentes, rosto no centro do painel
ov(at("repara") + 2.0, at("e mais na mesma"), type="A.frase", label="REPARA:", text="SALÁRIO DISCUTIDO NA TV", cue={"t2": at("salário discutido")})
sh(at("e mais na mesma"), clip("23_1", 35.2))                               # xadrez, cor fria
ov(at("e mais na mesma"), at("a imprensa inglesa"), type="B.mini", head="NA MESMA SEMANA:", big="MAIS UMA CRISE")
sh(at("a imprensa inglesa"), clip("49_1", 52.05, .96))                            # entrevista da seleção
sh(at("que o bayer estuda"), clip("83_1", 194.0, iv=True))                  # de boné, entrevista
ov(at("noticiar"), at("vendê", end=True) + 1.2, type="A.frase", label="IMPRENSA INGLESA:", text="BAYERN ESTUDA VENDÊ-LO")
sh(at("e segundo a sky o"), clip("57_2", 5))                                # Kompany
sh(at("dúvidas sobre"), clip("39_1", 1))                                    # estádio do Lille à noite (torcedor, apoio)
sh(at("mas o musiala quis"), clip("84_1", 37.01, .75))                       # close contra o Lille
sh(at("por causa da pressão"), clip("61_1", 32.7, .9))                      # close
sh(at("saiu de lá"), clip("01_2", 11.0, .7))                                # treinando, câmera lenta na pausa
chapter(at("o outro lado"), 6, "O OUTRO LADO", "O QUE DIZ O BAYERN")
sh(at("no fim de novembro"), clip("58_1", 18))                              # coletiva
sh(at("soltaram"), clip("56_2", 7.0))                                       # close
ov(at("prometendo"), at("e o diretor") + .9, type="A.frase", label="COMUNICADO CONJUNTO:", text="APOIO TOTAL", cue={"t2": at("apoio total")})
sh(at("e o diretor"), clip("43_1", 3))                                      # Dreesen no PresseClub
ov(at("diretor executivo"), at("que o contrato"), type="A.lower", name="JAN-CHRISTIAN DREESEN", sub="DIRETOR-EXECUTIVO DO BAYERN")
sh(at("que o contrato"), clip("24_1", 22.5))                                # camisa 2030
ov(at("até 2030", 390), at("o comunicado também"), type="B.mini", head="CONTRATO ATÉ", big="2030", label="CONTINUA DE PÉ")
sh(at("o comunicado também"), insta("print_comunicado_bayern.png", [.19, .71, .80, .83],
                                    [[.2597, .7574, .7882, .7759], [.2042, .7869, .3181, .8054]], at("os sintomas começaram"), 2.2,
                                    color="#ffd93b", dark=True))   # de "Jamal" até "ausência", palavras inteiras; amarelo no fundo escuro
sh(at("ou seja"), clip("24_1", 27.0))                                       # fotos com a família na renovação

# ---------------- BLOCO 8 — O VESTIÁRIO ----------------
sh(at("e aí o vestiário"), clip("51_1", 10.8, .54))                          # o abraço do Kimmich
sh(at("o kimmich"), clip("74_1", 2.5))                                      # Kimmich na zona mista em Lille
ov(at("kimmich"), at("disse que o clube"), type="A.lower", name="JOSHUA KIMMICH", sub="CAPITÃO NAQUELE JOGO")
sh(at("disse que o clube"), clip("31_1", 15))
sh(at("mas não maior"), clip("26_2", 20))
ov(at("disse que o clube"), at("pessoa", end=True) + 1.0, type="A.frase", label="KIMMICH:", text="“O CLUBE NÃO É MAIOR QUE A PESSOA”",
   cue={"t2": at("mas não maior")})
sh(at("classificou"), clip("73_2", 13))                                     # Kimmich, close
sh(at("e disse que esse"), clip("57_1", 28.0, .8))                          # de terno, câmera lenta na pausa
ov(at("inaceitável"), at("portas fechadas", end=True) + 1.0, type="A.frase", label="KIMMICH:", text="“INACEITÁVEL. ISSO SE TRATA A PORTAS FECHADAS”")
sh(at("a fifpro"), clip("26_1", 3))                                         # coletiva
sh(at("acusou"), insta("print_fifpro_pt.png", [.17, .40, .82, .555], [[.3448, .5083, .562, .5287]], at("campanha coordenada"), 1.3))   # traduzido (scripts/prints/fifpro_pt.json)
sh(at("o olize"), clip("75_1", 214))                                        # Olise
sh(at("que dizia"), insta("print_olise_curtida_limpo.png", [.30, .50, .47, .645],
                          [[.326, .533, .452, .549], [.326, .549, .452, .565], [.31, .617, .40, .633]], at("o bayer tem que"), 1.6))
ov(at("o bayer tem que"), at("wohler") + .4, type="A.frase", text="“O BAYERN TEM QUE RESPEITAR MUSIALA”", noBar=True)
sh(at("wohler"), clip("76_1", 3))                                           # Rudi Völler na coletiva
ov(at("wohler"), at("saiu em defesa") + .4, type="A.lower", name="RUDI VÖLLER", sub="DIRETOR DA SELEÇÃO ALEMÃ")
sh(at("em defesa"), clip("21_2", 7.0))                                      # close (seleção)
ov(at("pediu calma"), at("jogando", 440, end=True) + 1.0, type="A.frase", label="VÖLLER:", text="“CALMA. ELE ESTÁ JOGANDO”")
sh(at("e logo depois"), clip("01_3", 23.5))                                 # close
sh(at("harry kane", 440), clip("37_1", 208.0))                              # o abraço no Kane
ov(at("a gente apoia"), at("tem uma frase"), type="A.frase", label="HARRY KANE:", text="“A GENTE APOIA ELE 100%”")

# ---------------- BLOCO 9 — A FRASE ----------------
# a frase inteira escrita, cada trecho entrando junto com a fala (pedido do Rafa)
sh(at("tem uma frase"), card(type="A.sentence", title="A FRASE QUE RESUME O CASO", box=3, split=2,
                             lines=["“O BAYERN NÃO TÁ ERRADO", "EM FAZER CONTAS.", "O ERRO FOI FAZER AS CONTAS", "EM PÚBLICO,", "COM UM MENINO DOENTE NO MEIO.”"],
                             cue={"tTitle": at("tem uma frase"), "lineT.0": at("o bayer não"), "lineT.1": at("em fazer contas"), "lineT.2": at("o erro foi"),
                                  "lineT.3": at("em público", 455), "lineT.4": at("com um menino")}))
sh(at("o talento"), clip("46_1", 45.05, .85))                               # drible de perto
sh(at("o corpo deixa"), clip("52_1", 7.5, .7))                              # o lance de perto, câmera lenta na pausa
ov(at("o talento"), at("e pra você"), type="B.checklist", rows=[["O TALENTO", "CONTINUA ALI", True], ["O CORPO", "DEIXA?", None]],
   cue={"rowT.0": at("talento", 460), "rowT.1": at("o corpo deixa")})
sh(at("e pra você"), card(type="B.cta", q1="E PRA VOCÊ?", q2="O MUSIALA AINDA PODE VOLTAR A JOGAR COMO ANTES?", opts=["SIM", "NÃO"],
                          ticker="RESPONDE AÍ: SIM OU NÃO   •   ", cue={"tPulse": at("responde"), "tTicker": at("responde")}))
sh(at("também deixa"), clip("20_1", 16.8, .6))                                  # rindo com o Davies
ov(at("também deixa"), at("e se você tá"), type="A.subscribe", cue={"tLike": at("like"), "tSub": at("se inscreve"), "tBell": at("sininho")})
sh(at("e se você tá"), clip("56_1", 28.95, .85))                            # close, respondendo
sh(at("deixa seu hype"), clip("24_2", 26.9))                                # acenando
ov(at("deixa seu hype"), at("então é isso"), type="A.hype", text="DEIXA SEU HYPE", tPress=1.2)
