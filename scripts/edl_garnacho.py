"""Roteiro de cenas (EDL) do vídeo do Garnacho, sincronizado com audio/garnacho_narracao_v2.mp3 — versão 2 (revisão de dezembro de 2026).

Cada cena começa numa frase da narração (at("frase") = início da primeira palavra, pelo Whisper com tempo por palavra:
transcripts/garnacho_final_words.json) e vai até o começo da cena seguinte.

Tipos de cena:
  clip(corte, ss, slow=1)       trecho de footage/cuts/<corte>.mp4 a partir de ss (o montador procura a janela sem corte
                                interno mais próxima); slow < 1 = câmera lenta
  img(arquivo, fx, fy, z0, z1)  foto com Ken Burns; fit="blur" = foto vertical inteira sobre fundo desfocado
  card(params)                  card em tela cheia (mg/cards.html), dura a cena toda
  split(painéis)                painéis verticais lado a lado, cada um entrando quando a pessoa é citada
  insta(...)                    print de rede social com zoom no comentário e marca-texto (mg/insta.html)
Sobreposições (OVER): cards com fundo transparente por cima das cenas, de t0 a t1.
Os tempos em "cue" são absolutos (segundos da narração) e viram relativos ao início do card.

Regras desta revisão (CLAUDE.md): Garnacho na tela desde o 1º segundo; highlight/scenepack no máximo 4 s por uso e 2 usos por
fonte; fotos no máximo 5%; pessoa citada aparece em vídeo (entrevista) e só quando o nome é falado; cards sem número de camisa.
"""
import json, re, unicodedata, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_words = [w for s in json.load(open(os.path.join(ROOT, "transcripts/garnacho_final_words.json"))) for w in s["words"]]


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


AUDIO = "audio/garnacho_narracao_v2.mp3"
TOTAL = 552.3
T_FINAL = 343.38  # "Final da Liga Europa, contra o Tottenham": o VAD do Whisper pulou; tempo da transcrição isolada do trecho
# pausas longas (para anúncio): batida grave e câmera lenta
PAUSES = [at("ele não copiou", 140, end=True), at("não ouve", 330, end=True), at("na prorrogação", 450, end=True)]

# recortes contra logo/placar/texto (x0, y0, x1, y1 em fração do quadro; mesma proporção nos dois eixos = sem distorção)
_TR, _TL, _BR, _BL, _C = (0, .12, .88, 1), (.12, .12, 1, 1), (0, 0, .88, .88), (.12, 0, 1, .88), (.1, .1, .9, .9)
WATERMARK_CROP = {"21_1": (0.08, 0.13, 0.92, 0.97), "22_1": (0.08, 0.12, 0.92, 0.96), "22_2": (0.08, 0.12, 0.92, 0.96),
                  "23_1": (0.06, 0.08, 0.94, 0.96), "10_2": (0.04, 0.04, 0.96, 0.96), "13_1": (0.04, 0.04, 0.96, 0.96),
                  "05_1": (0.0, 0.0, 0.92, 0.92), "19_1": (0.12, 0.12, 0.88, 0.88), "14_1": (0.08, 0.08, 0.92, 0.92),
                  "15_1": (0.1, 0.1, 0.9, 0.9), "16_1": (0.1, 0.1, 0.9, 0.9), "03_1": (0.06, 0.06, 0.94, 0.94), "09_1": (.06, .06, .94, .94), "12_1": (.04, .04, .96, .96),
                  # revisão 3 (conferir nos cantos ampliados quando os cortes chegarem)
                  "27_1": _C, "29_1": _C, "30_1": (.19, .19, .81, .81), "31_1": (.30, .19, .96, .85), "32_1": (.05, 0, .95, .9), "33_1": (.24, .12, 1, .88), "35_1": _C, "36_1": _C,
                  "40_1": (.1, .06, .9, .86), "40_2": (.1, .06, .9, .86), "42_1": (0, .2, .8, 1), "46_1": (.12, .14, .86, .88), "47_1": (0, .14, .86, 1),
                  "48_1": (.17, .05, .83, .71), "50_1": _TR, "51_1": _TR, "55_1": _TR, "57_1": _TR, "58_1": (.06, .04, .86, .84), "66_1": _TL,
                  "60_1": _BL, "63_1": _BL, "68_1": _C, "69_1": _C, "70_1": _C, "71_1": _C, "72_1": _TR, "73_1": _BL, "74_1": _TL, "75_1": _C, "77_1": _C, "64_1": _TL, "65_1": _TR, "67_1": _TL, "39_1": (.06, .06, .94, .94)}
# trechos proibidos dentro de cada corte (texto na tela, cinegrafista na frente etc.)
EXCLUDE = {"05_1": [(0, 2.2)], "01_1": [(0, 21)], "01_2": [(26, 34)], "23_1": [(0, 7.2), (219, 240)],
           "28_1": [(5, 99)],          # depois de 0:05 o vídeo vira o Cristiano
           "35_1": [(29, 45)],         # faixa de nome em ~0:30–0:40
           "27_1": [(31, 36)],         # placar no canto em ~0:33
           # conferidos nos cortes baixados (revisão 3)
           "29_1": [(0, 8)], "30_1": [(0, 8), (42, 99)], "33_1": [(5.5, 99)], "36_1": [(0, 4), (9.5, 12.5)],
           "38_1": [(0, 10)], "44_1": [(0, 6)], "46_1": [(75, 999)], "50_1": [(0, 25), (60, 85)], "51_1": [(196, 999)],
           "53_1": [(7, 26)], "56_1": [(110, 999)], "64_1": [(70, 99)], "65_1": [(0, 16)], "68_1": [(9.5, 99)],
           "71_1": [(3.3, 99)], "12_1": [(17, 99)], "09_1": [(0, 7.7), (10.7, 35), (38.8, 99)], "74_1": [(66, 999)], "42_1": [(62, 999)]}
# fonte (vídeo do YouTube) e risco de cada corte, para conferir os limites de direitos autorais
SOURCE = {"21_1": "QRDxK2c6X7o", "22_1": "7nstavtGBdA", "22_2": "7nstavtGBdA", "23_1": "XQERmwj6uNQ", "39_1": "Vpf6UgMmG08",
          "02_1": "zaPb7paWcgs", "02_2": "zaPb7paWcgs", "02_3": "zaPb7paWcgs",
          "04_1": "K_GBAVduhO4", "10_2": "sx9fa8XOLN4", "13_1": "y7cB5E2jIys",
          "24_1": "0r77NrVZTqU", "25_1": "4mcG67hfEXU", "26_1": "iqN5i6ZMRWw", "27_1": "yRHycKWMdmE", "28_1": "LBUJeuhPUxo",
          "29_1": "2BHceUGqp64", "30_1": "4p7oYd72Hmg", "31_1": "S-ZYzEUZoRs", "32_1": "wVYZVwqeDNw", "33_1": "h2uofQjN_zE",
          "34_1": "an6xpMVCLm0", "35_1": "MxU2ml56fCc", "36_1": "wWlhS-z5VOI", "37_1": "dtGFyBg2KAw",
          "40_1": "RWVCOQ_vxF8", "40_2": "RWVCOQ_vxF8", "42_1": "4H2kKnOYPuA", "46_1": "7Oi7E5spPRU", "47_1": "MUn8eKpfpOM",
          "43_1": "1ICnRLK4740", "44_1": "RtAi9UsJ9Zw", "45_1": "qexN22FNbz8",
          "48_1": "7sdFeqzwMoY", "49_1": "-AvTCYYs9t8", "50_1": "4W6yudcMVfE", "51_1": "55U2mLxARC4", "52_1": "qkUG5G7Mx4o",
          "53_1": "m1xLo6hbYxU", "54_1": "xozoXqLXolM", "55_1": "pwIIN4oeGzw", "56_1": "HySUP9VhwD4", "57_1": "9212nxRqB-4",
          "58_1": "RaNSQfZcZ9U", "59_1": "DCXIWtj9x1s", "60_1": "VA43HriKq7I", "61_1": "tXceGR7Bpto", "62_1": "DRPRQmq9_bA",
          "63_1": "1L_R0MB2W5A", "64_1": "XKgt1N146mM", "65_1": "3LserxF6R6U", "66_1": "zd-v1YO0eQA", "67_1": "ciOfU8f1V-I",
          "68_1": "EqPHFn2clCY", "69_1": "49Cb5Y3qbBU", "70_1": "EYyCBmu-ccY", "71_1": "6QSBOEyAnQo", "72_1": "0SGx5LD3LEw",
          "73_1": "2obgeqA1hpU", "74_1": "cpaCxrfi7zk", "75_1": "E93xfxbtCKw", "76_1": "SC1j-r2_f_k", "77_1": "WjUGNU_de3s",
          "11_1": "epb1F9i-4pk", "12_1": "gkOpkrF5JOE", "09_1": "qmPDN_imLAQ"}
TIER = {s: "yellow" for s in SOURCE.values()}
TIER.update({"QRDxK2c6X7o": "red", "7nstavtGBdA": "red", "XQERmwj6uNQ": "red", "Vpf6UgMmG08": "red"})
TIER["cpaCxrfi7zk"] = "green"  # 74_1: filmado da arquibancada por torcedor (não é transmissão)
# entrevistas e coletivas (Garnacho e pessoas citadas): não são highlight, ficam fora do limite de 4 s e de 2 usos
for c in ["02_1", "02_2", "02_3", "43_1", "44_1", "45_1", "76_1"] + [f"{i}_1" for i in range(48, 68)]: TIER[SOURCE[c]] = "interview"
# não são highlight de jogo (treino, comemoração da Copa América): passam de 4 s, mas seguem com 2 usos por fonte
INTERVIEW = {"42_1", "46_1", "47_1"}
# o gol de bicicleta é o lance-chave do vídeo: teaser (0:18), o gol (2:38) e a comemoração (2:41)
SOURCE_MAX = {"7nstavtGBdA": 3}
SUPPORT = {"17_1", "18_1", "20_1", "01_1", "01_2", "argentina_copa2024_01.jpg", "amorim_utd_01.png"}
SUPPORT_LONG_OK = {"17_1", "18_1", "20_1", "01_1", "01_2"}  # apoios aprovados com mais de 3 s
PLAYER = ("Garnacho", "garnacho"); NOT_PLAYER = {"06_1", "07_1", "08_1"}


def clip(cut, ss, slow=1.0, **o): return dict(k="clip", cut=cut, ss=ss, slow=slow, **o)
def img(f, fx=.5, fy=.5, z0=1.0, z1=1.12, **o): return dict(k="img", f=f, fx=fx, fy=fy, z0=z0, z1=z1, **o)
def card(**p): return dict(k="card", p=p)
def split(*panels): return dict(k="split", panels=[dict(cut=c, ss=s, t=t) for c, s, t in panels])


S = []    # (início, cena)
OVER = []  # dict(t0, t1, p)


def sh(t, x): S.append((t, x))
def ov(t0, t1, **p): OVER.append(dict(t0=t0, t1=t1, p=dict(p, overlay=True)))


# Freeclips do Garnacho no United (scenepacks 🟡): cada fonte entra no máximo 2 vezes, em momentos diferentes do arquivo.
# g(t) pega a próxima fonte com uso livre; quando acabam, cai nas entrevistas/coletivas dele (sem limite de usos).
_LEN = {"24_1": 9, "25_1": 10, "26_1": 249, "27_1": 49, "29_1": 50, "30_1": 54, "31_1": 24, "32_1": 56, "33_1": 5.5,
        "34_1": 16, "35_1": 28, "36_1": 16, "10_2": 20, "13_1": 9,
        "68_1": 9, "69_1": 44, "70_1": 66, "71_1": 8, "72_1": 11, "75_1": 7, "77_1": 50, "11_1": 36, "12_1": 17}
_POOL = ["29_1", "30_1", "26_1", "32_1", "35_1", "36_1", "33_1", "68_1", "69_1", "70_1", "77_1", "11_1", "27_1", "31_1"]  # 24_1 saiu (montagem com corte a cada 1 s); 34_1 e 12_1 entram a dedo
_POOL_CHE = ["75_1"]
_FALLBACK = [("45_1", 20, 230), ("43_1", 10, 90), ("44_1", 8, 50)]
_FALLBACK_UTD = ("76_1", 6, 70)  # coletiva dele em Bilbao (United, maio de 2025)
_used = {}


def _take(cut):
    n = _used.get(cut, 0); _used[cut] = n + 1
    return round(_LEN.get(cut, 20) * (.2 if n == 0 else .62), 1)


def gs(t, cut, ss, slow=1.0):
    """Freeclip num momento exato do arquivo, contando o uso da fonte."""
    _used[cut] = _used.get(cut, 0) + 1; sh(t, clip(cut, ss, slow))


def gx(t, cut, slow=1.0):
    """Freeclip escolhido a dedo (conteúdo específico), contando o uso da fonte."""
    sh(t, clip(cut, _take(cut), slow))


_fb = [0, 0, 0]; _fb_utd = [0]
def g(t, slow=1.0, era="utd"):
    pool = _POOL if era == "utd" else _POOL_CHE
    for c in sorted(pool, key=lambda c: (_used.get(c, 0), pool.index(c))):
        if _used.get(c, 0) < 2: return gx(t, c, slow)
    if era == "utd":
        c, s0, ln = _FALLBACK_UTD; sh(t, clip(c, s0 + (_fb_utd[0] * 23) % (ln - s0), slow)); _fb_utd[0] += 1; return
    i = min(range(3), key=lambda j: _fb[j]); c, s0, ln = _FALLBACK[i]
    sh(t, clip(c, s0 + (_fb[i] * 37) % (ln - s0), slow)); _fb[i] += 1


# ---------------- BLOCO 1 — O BANCO VAZIO ----------------
gs(0.0, "30_1", 11.4)                                                      # já começa com o Garnacho em campo (só a cena da camisa 49)
sh(at("o técnico relaciona"), clip("66_1", 20))                            # Emery na coletiva
sh(at("dois goleiros") + 1.1, clip("37_1", 2.7, .8))                        # Garnacho entrando pelo Villa (close)
ov(at("dois goleiros"), at("mesmo com uma cadeira") - .2, type="A.status", rows=[["GOLEIROS RESERVAS", "2", ""], ["CADEIRA VAZIA", "1", "x"]],
   cue={"rowT.0": at("dois goleiros"), "rowT.1": at("cadeira vazia")})
g(at("mesmo com uma cadeira"))
gs(at("mesmo com uma cadeira") + 2.7, "26_1", 52.25, .78)                 # só o lance (sem os fragmentos de comemoração antes e depois)
ov(at("40 milhões") - .2, at("esse ponta"), type="B.mini", head="CUSTOU CERCA DE", n=40, label="MILHÕES DE LIBRAS")
g(at("esse ponta"))
sh(at("o gol mais bonito") - .35, clip("22_2", 20.45, .5))                  # bicicleta, ângulo de cima (🔴 uso 1 de 2)
gs(at("o nome dele"), "27_1", 6.2)                                         # close do Garnacho em Old Trafford
ov(at("alejandro"), at("alejandro") + 3.6, type="A.lower", name="ALEJANDRO GARNACHO", sub="PONTA • 22 ANOS")
sh(at("ele talvez"), clip("46_1", 9.2))                                    # seleção argentina treinando, Messi na frente
gx(at("uma coisa que no país"), "04_1")                                    # com o Cristiano (🟡 uso 1 de 2)
g(at("e o garnatio pagou"))
g(at("só que essa queda"))
g(at("só que essa queda") + 2.25)
ov(at("só que essa queda"), at("a maior referência") + .3, type="A.frase", label="NÃO COMEÇA COM UMA BRIGA", text="COMEÇA COM UM AVISO",
   noBar=True, cue={"t2": at("começa com um aviso")})
g(at("a maior referência"))
sh(at("o cristiano ronaldo"), clip("52_1", .3))                             # Cristiano sério, close
gx(at("mas o garnatio fez"), "13_1", .85)                                  # close comemorando

# ---------------- BLOCO 2 — O MENINO QUE QUERIA SER O CRISTIANO ----------------
sh(at("vamos entender"), card(type="B.title", num="CAPÍTULO 1", name="O MENINO", sub="QUE QUERIA SER O CRISTIANO", nameSize=280))
gx(at("madrid"), "31_1")                                                   # Garnacho garoto, camisa 49
ov(at("madrid"), at("jogou no"), type="A.lower", num="2004", name="NASCIDO EM MADRI", sub="PAI ESPANHOL • MÃE ARGENTINA")
g(at("jogou no"))
g(at("mas o sonho"))
sh(at("próximo cristiano"), clip("54_1", 6))                               # Cristiano jovem pelo United
sh(at("com 16"), clip("05_1", 3))                                          # aquecendo na beira do campo (torcedor)
ov(at("com 16"), at("com 17") - .3, type="A.age", n=16)
sh(at("com 17"), clip("03_1", 1))                                          # a estreia (mantido)
ov(at("com 17"), at("o cristiano marcou") - .3, type="A.age", n=17, sub="ESTREIA")
sh(at("o cristiano marcou") - .22, clip("49_1", 30))                        # Cristiano, entrevista à Sky
gx(at("com 18"), "31_1")
gx(at("liga a europa"), "71_1")                                            # close na Real Sociedad, o Cristiano atrás
ov(at("liga a europa"), at("liga a europa") + 6.2, type="B.scores", title="LIGA EUROPA • NOVEMBRO DE 2022",
   rows=[["REAL SOCIEDAD", 0, 1, "UNITED"]], rowT=[.1])
sh(at("o cristiano dá o passe"), clip("21_1", .1, .75))                     # o passe e o 1º gol (🔴 uso 1 de 2)
gs(at("o cristiano dá o passe") + 3.1, "34_1", .2)                              # gol e "siuu" em Old Trafford
g(at("e escreve nas redes") - .1)
ov(at("obrigado") - .3, at("ídolo", 86, end=True) + 1.0, type="A.frase", label="NAS REDES:", text="“OBRIGADO, ÍDOLO”", cue={"t2": at("obrigado")})
gx(at("só que depois desse"), "72_1")                                     # com o Bruno em campo
sh(at("o bruno fernandes"), clip("59_1", 10))                               # Bruno à Sky
ov(at("no começo da temporada"), at("e duas semanas") + .9, type="A.frase", label="BRUNO FERNANDES:", text="“A ATITUDE NÃO ERA DAS MELHORES”")
gx(at("no começo da temporada") + 2.3, "10_2")
sh(at("cr7 diz"), clip("49_1", 120))
ov(at("cr7 diz"), at("o cristiano dá uma entrevista") - .1, type="B.mini", big="CR7", label="FALOU SOBRE ELE")

# ---------------- BLOCO 3 — O AVISO ----------------
sh(at("o cristiano dá uma entrevista"), clip("48_1", 10))                   # entrevista ao Piers Morgan (sem lower: passava rápido demais)
sh(at("fala mal"), clip("50_1", 10))
ov(at("fala mal"), at("diz que os garotos") + 1.6, type="B.checklist", rows=[["O CLUBE", "CRITICADO", False], ["O TÉCNICO", "CRITICADO", False], ["OS JOVENS", "CRITICADOS", False]],
   cue={"rowT.0": at("do clube"), "rowT.1": at("do técnico"), "rowT.2": at("e dos jovens")})
sh(at("diz que os garotos"), clip("51_1", 15))                               # UR · Cristiano
sh(at("que eles escutam"), clip("53_1", 6))
ov(at("que eles escutam"), at("quando perguntam") + .9, type="A.frase", label="CRISTIANO, SOBRE OS JOVENS:", text="“ENTRA POR UM OUVIDO E SAI PELO OUTRO”",
   cue={"t2": at("mas entram")})
sh(at("quando perguntam"), clip("48_1", 120))
sh(at("dalô"), split(("55_1", 40, at("dalô")), ("56_1", 30, at("lisandro")), ("58_1", 8, at("kazemiro")), ("27_1", 8, at("o garnatio não está"))))
ov(at("dalô"), at("dias depois o united"), type="B.checklist",
   rows=[["DALOT", "ELOGIADO", True], ["LISANDRO", "ELOGIADO", True], ["CASEMIRO", "ELOGIADO", True], ["GARNACHO", "FORA DA LISTA", False]],
   fill=True, cue={"rowT.0": at("dalô"), "rowT.1": at("lisandro"), "rowT.2": at("kazemiro"), "rowT.3": at("o garnatio não está")})
sh(at("dias depois o united"), clip("49_1", 300))
g(at("19 dias depois"))
ov(at("19 dias depois"), at("o garnatio continua") - .2, type="B.mini", n=19, label="DIAS", square=True, side="l")
sh(at("cr7 vai embora") - .3, clip("52_1", 2.2))
gs(at("o garnatio continua"), "34_1", 6.4)                                      # copiando a comemoração
gx(at("mas o que ia decidir"), "10_2")
gx(at("e esse ele não copiou"), "13_1", .6)
ov(at("e esse ele não copiou"), at("sem o cristiano"), type="A.frase", label="E ESSE…", text="ELE NÃO COPIOU", cue={"t2": at("ele não copiou")})

# ---------------- BLOCO 4 — O HERÓI DE OLD TRAFFORD ----------------
sh(at("sem o cristiano"), card(type="B.title", num="CAPÍTULO 2", name="O HERÓI", sub="DE OLD TRAFFORD", nameSize=280))
g(at("um ano depois"))
sh(at("acerta uma bicicleta") - .1, clip("22_2", 6.6, .8, crop=(.22, .05, .82, .65)))  # a bicicleta, câmera principal com zoom na área (🔴 uso 2 de 3)
sh(at("corre para a torcida") + .2, clip("22_1", 31.0, .85))                # comemorando com a torcida, close (🔴 uso 3 de 3)
sh(at("o gol ganhou"), card(type="B.title", num="PRÊMIO DA FIFA", name="PUSKÁS", sub="O GOL MAIS BONITO DO ANO", nameSize=300))
g(at("só que no mês seguinte"))
g(at("aparece a palavra") + .4)
sh(at("além da do united"), clip("67_1", 30))                               # Scholes
ov(at("pós", 170), at("o garnatio é egoísta") + .2, type="A.lower", name="PAUL SCHOLES", sub="LENDA DO UNITED")
sh(at("o garnatio é egoísta"), clip("38_1", 8))                              # comemora sozinho com a torcida (torcedor, perto)
sh(at("o garnatio responde"), clip("39_1", 15.3))                           # close na final (🔴 uso 1 de 2)
ov(at("final da copa da inglaterra"), at("com 19") - .3, type="B.scores", title="FINAL DA COPA DA INGLATERRA • 2024",
   rows=[["MAN. UNITED", 2, 1, "MAN. CITY"]], rowT=[.1])
sh(at("o garnatio responde") + 2.72, clip("23_1", 15.2, .8))                 # close na final (🔴 uso 1 de 2)
sh(at("ele abre o placar") - .04, clip("39_1", 8.3, .7))                     # O GOL (🔴 uso 2 de 2)
sh(at("com 19"), clip("23_1", 30, .8))                                      # close (🔴 uso 2 de 2)
ov(at("com 19"), at("a marcar numa final") + .3, type="A.age", n=19)
g(at("a marcar numa final"))
sh(at("o cristiano ronaldo", 192) + .68, clip("54_1", 20))                  # Cristiano jovem
sh(at("ao lado do messi") - 1.5, clip("42_1", 20.6))                        # no banco da Argentina, ao lado do Messi
g(at("e no país do messi imitar"))
g(at("e no país do messi imitar") + 2.3)
ov(at("e no país do messi imitar"), at("o garnatio já tinha") + .8, type="A.frase", text="IMITAR O CRISTIANO TEM PREÇO", noBar=True,
   cue={"t2": at("imitar o cristiano")})

# ---------------- BLOCO 5 — NO PAÍS DO MESSI ----------------
t = at("o garnatio já tinha") + .8
sh(t, card(type="A.vs", ltop="NA BASE", lbig="ESPANHA", lsub="JOGOU PELA SUB-18", rtop="ESCOLHEU", rbig="ARGENTINA",
           rsub="A SELEÇÃO DA MÃE", stamp="ESCOLHA", stampSide="r", stampMark="ok", stampW=440,
           cue={"tR": at("mas escolheu"), "tStamp": at("mas escolheu") + 1.2}))
g(at("argentina", 209, end=True) + 1.1)                                     # segura o card 1 s depois de "escolheu a Argentina"
sh(at("só que na argentina"), clip("46_1", .3))                            # seleção argentina no treino
sh(at("o de maria"), clip("64_1", 10))                                     # Di María
ov(at("o de maria"), at("e o garnatio ainda comenta") + .9, type="A.frase", label="DI MARÍA, PARCEIRO DO MESSI:", text="“NÃO COMEMORARIA COMO O CRISTIANO”",
   cue={"t2": at("no lugar dele")})
gs(at("no lugar dele"), "68_1", 4.65, .8)                                 # close olhando para a torcida
sh(at("e o garnatio ainda comenta") + .85, dict(k="insta", img="print_comentario_vini_limpo.png", box=[.2, .82, .8, .95],
                                                lines=[[.338, .888, .668, .922]], tZoom=.3, tHl=at("melhor jogador"), hlDur=1.6))
ov(at("pra quem joga"), at("pega mal", end=True) + 1.0, type="A.frase", text="“PRA QUEM JOGA COM O MESSI, PEGA MAL”", noBar=True)
g(at("pega mal", end=True) + 1.0)
sh(at("a argentina é campeã"), img("argentina_copa2024_01.jpg", .5, .45, 1.05, 1.18))
sh(at("e depois da final") + .16, clip("42_1", 55.4, .85))                   # o Messi de braços abertos, o Garnacho atrás
sh(at("ele precisa postar"), img("print_foto_messi_post.png", .5, .45, 1.0, 1.1, fit="blur"))
g(at("ele realizou"))
gx(at("mas nunca deixou"), "04_1")                                         # com o Cristiano (🟡 uso 2 de 2)
sh(at("e de volta a manchester"), card(type="B.title", num="CAPÍTULO 3", name="O TÉCNICO", sub="QUE NÃO ACEITA NADA DISSO", nameSize=260))

# ---------------- BLOCO 6 — O TÉCNICO QUE NÃO DEIXOU PASSAR ----------------
g(at("antes disso"))
sh(at("contra o leicester"), clip("14_1", .3))                              # o golaço sem comemoração (torcedor)
sh(at("o bruno explica"), clip("60_1", 20))                                 # Bruno
ov(at("o bruno explica"), at("20 anos", 273) + .3, type="A.frase", label="BRUNO EXPLICA:", text="ELE PERDEU A CONFIANÇA DE PARTE DA TORCIDA",
   cue={"t2": at("ele sente")})
g(at("com 20"))
g(at("com 20") + 2.3)
ov(at("20 anos", 273) + .3, at("aí chega o ruben") - .2, type="A.age", n=20)
sh(at("aí chega o ruben"), img("amorim_utd_01.png", .5, .4, 1.05, 1.2))
ov(at("aí chega o ruben"), at("fora do clássico") - .3, type="A.lower", name="RÚBEN AMORIM", sub="NOVO TÉCNICO DO UNITED")
sh(at("aí chega o ruben") + 2.1, clip("61_1", 10))                          # Amorim na coletiva
ov(at("fora do clássico"), at("dois meses depois") - .2, type="B.scores", title="CLÁSSICO • DEZEMBRO DE 2024", rows=[["MAN. CITY", 1, 2, "MAN. UNITED"]], rowT=[.1])
gs(at("dois meses depois"), "12_1", .2)                                   # com o Bruno no aquecimento (close)
sh(at("contra o ipswich") + .6, clip("05_1", 6.9))                         # aquecendo de colete (torcedor, perto), outro trecho
ov(at("contra o ipswich"), at("o amorim precisa") + 1.4, type="B.scores", title="PREMIER LEAGUE • FEVEREIRO DE 2025", rows=[["MAN. UNITED", 3, 2, "IPSWICH"]], rowT=[.1])
sh(at("o amorim precisa"), clip("15_1", 1.5))                              # substituição (torcedor)
sh(at("tira o garnatio"), clip("41_1", 30))                                # Ipswich: direto pro túnel (torcedor)
sh(at("o cristiano tinha"), clip("17_1", .2))                               # Cristiano saindo antes do fim (torcedor)
sh(at("saiu antes") + .8, clip("53_1", 29.1, .85))
sh(at("o garnatio copiou a bicicleta"), card(type="B.checklist", title="O QUE O GARNACHO COPIOU", rows=[["A BICICLETA", "COPIOU", True], ["O PULO", "COPIOU", True], ["A SAÍDA", "COPIOU", True]],
                                             cue={"rowT.0": at("copiou a bicicleta"), "rowT.1": at("copiou o pulo"), "rowT.2": at("copiava a saída")}))
sh(at("a punição"), clip("62_1", 30))                                       # Amorim sobre o jantar
ov(at("a punição"), at("pagar um jantar", end=True) + 1.9, type="A.frase", label="A PUNIÇÃO:", text="PAGAR UM JANTAR PRO ELENCO INTEIRO", cue={"t2": at("pagar um jantar")})
gs(at("e aqui vem") + 1.0, "12_1", 4.9)                                     # bastidores, de moletom no corredor
sh(at("segundo o jornal"), card(type="B.checklist", title="SEGUNDO O THE SUN:",
                                rows=[["BRUNO FERNANDES", "LÍDER", True], ["CASEMIRO", "LÍDER", True], ["HARRY MAGUIRE", "LÍDER", True], ["GARNACHO", "CHAMADO", False]],
                                cue={"rowT.0": at("bruno fernandes", 317), "rowT.1": at("kazemiro", 318), "rowT.2": at("harry maguire"), "rowT.3": at("chamam o garnatio")}))
sh(at("o motivo"), clip("38_1", 16))                                       # comemorando sozinho em cima da placa (torcedor)
ov(at("o motivo"), at("pede mais de uma vez") + 1.0, type="A.frase", label="O MOTIVO:", text="CENTRADO DEMAIS NELE MESMO", cue={"t2": at("um comportamento")})
sh(at("pede mais de uma vez"), clip("74_1", 27, .7))                         # o Casemiro (18) ao lado do Garnacho (torcedor)
sh(at("kazemiro um dos"), clip("58_1", 17.8))                                # close do Casemiro (vídeo do clube, recorte da legenda e do logo)
ov(at("kazemiro um dos"), at("kazemiro um dos") + 2.85, type="A.lower", name="CASEMIRO", sub="UM DOS ELOGIADOS PELO CR7")
sh(at("kazemiro um dos") + 2.85, clip("76_1", 34))                         # ele na coletiva
gs(at("agora era ele") + 3.0, "09_1", 35.2, .7)                                            # "e o Garnacho não ouve" + pausa: câmera lenta

# ---------------- BLOCO 7 — A FINAL ----------------
sh(T_FINAL, card(type="B.title", num="CAPÍTULO 4", name="FINAL", sub="UNITED X TOTTENHAM • MAIO DE 2025", nameSize=300))
sh(T_FINAL + 5.2, clip("18_1", 3))                                          # torcida em Bilbao (apoio)
sh(at("o garnatio jogou todas"), clip("14_1", 4.9))                          # em campo em Old Trafford (torcedor), outro trecho
sh(at("mas começa no banco"), clip("41_1", 12))                              # caminhando na lateral (torcedor), outro trecho
ov(at("o united perde"), at("o united perde") + 5.0, type="B.scores", title="FINAL DA LIGA EUROPA 2024/25", rows=[["TOTTENHAM", 1, 0, "MAN. UNITED"]], rowT=[.1])
sh(at("o united perde"), clip("76_1", 15))                                  # ele em Bilbao, no painel da Liga Europa, até o desabafo
ov(at("a temporada foi"), at("na mesma noite") + .6, type="A.frase", label="O DESABAFO:", text="“A TEMPORADA FOI UMA P#&@%”")
sh(at("na mesma noite"), clip("38_1", 43))                                  # voltando da comemoração com a 17 (torcedor)
sh(at("na mesma noite") + 2.2, clip("18_1", 20))                          # torcida do United em Bilbao, à noite (apoio)
sh(at("dias depois segundo"), clip("61_1", 90))                             # Amorim
sh(at("é melhor você"), clip("43_1", 58))
ov(at("é melhor você"), at("o garnatio é separado") + 1.0, type="A.frase", label="AMORIM, SEGUNDO O DAILY MAIL:", text="“É MELHOR VOCÊ ORAR…”")
sh(at("o garnatio é separado"), clip("16_1", 3))                          # saindo sozinho pela lateral (torcedor)
sh(at("em 1 ano vai"), card(type="A.vs", ltop="MAIO DE 2024", lbig="HERÓI", lsub="DE WEMBLEY", rtop="MAIO DE 2025", rbig="ENCOSTADO", rsub="FORA DO GRUPO",
                            stamp="EM 1 ANO", stampSide="c", stampMark="x", stampW=440, cue={"tR": at("pro grupo"), "tStamp": at("encostados")}))
g(at("no fim da janela") + 1.0, era="che")
sh(at("no fim da janela") + 3.7, clip("44_1", 12))
ov(at("40 milhões", 380) - .2, at("era a chance"), type="B.mini", head="O CHELSEA PAGA CERCA DE", n=40, label="MILHÕES DE LIBRAS", sub="CONTRATO DE 7 ANOS")
sh(at("era a chance"), clip("19_1", 9.0))                                  # pelo Chelsea (torcedor), trecho do meio
g(at("era a chance") + 2.4, era="che")

# ---------------- BLOCO 8 — A MESMA CABEÇA EM LONDRES ----------------
g(at("três meses depois"), era="che")
sh(at("em zumaresca") - .2, clip("65_1", 20))                               # Maresca na coletiva
ov(at("em zumaresca") - .2, at("o garnatio veio", 400), type="A.lower", name="ENZO MARESCA", sub="TÉCNICO DO CHELSEA")
ov(at("o garnatio veio", 400), at("e aí chega o jogo") + 1.0, type="A.frase", label="MARESCA:", text="“NO ANTIGO CLUBE, NÃO TREINAVA 100%”")
sh(at("e aí chega o jogo"), clip("19_1", 14.5))                             # pelo Chelsea (torcedor)
sh(at("ele entra aos"), card(type="B.counter", head="CHELSEA X MAN. UNITED • ABRIL DE 2026", n=15, label="BOLAS PERDIDAS", sub="ENTROU AOS 16 MINUTOS",
                             banner="CHELSEA 0 X 1 UNITED", cue={"tNum": at("15 vezes"), "tBanner": at("o chelsea perde por")}))
g(at("segundo o the sun no intervalo"), era="che")
ov(at("segundo o the sun no intervalo"), at("em campo o cole"), type="A.frase", label="SEGUNDO O THE SUN, NO INTERVALO:", text="COMPANHEIROS PARTEM PRA CIMA DELE",
   cue={"t2": at("alguns companheiros")})
sh(at("em campo o cole"), clip("63_1", 20))                                 # Palmer em entrevista
sh(at("no united foram"), card(type="A.vs", ltop="NO UNITED", lbig="LÍDERES", lsub="BRUNO, CASEMIRO E MAGUIRE", rtop="NO CHELSEA", rbig="COMPANHEIROS",
                               rsub="DE NOVO", stamp="O PROBLEMA, NÃO", stampSide="c", stampMark="x", stampW=620,
                               cue={"tR": at("no chelsea de novo"), "tStamp": at("o problema")}))
sh(at("no mesmo mês") + 1.0, clip("43_1", 30))                              # a entrevista em que ele admite
ov(at("comecei a fazer"), at("a temporada termina") - .1, type="A.frase", label="GARNACHO:", text="“COMECEI A FAZER UMAS COISAS ERRADAS”",
   cue={"t1": .1, "t2": .2})
sh(at("a temporada termina"), clip("19_1", 4))
ov(at("um gol em"), at("e aí sai a lista"), type="B.mini", head="PREMIER LEAGUE 2025/26", n=1, label="GOL EM 24 JOGOS", side="l")

# ---------------- BLOCO 9 — A COPA QUE ELE VIU DE CASA ----------------
sh(at("e aí sai a lista"), card(type="A.status", head="LISTA DA ARGENTINA", rows=[["COPA DO MUNDO", "2026", ""], ["GARNACHO", "FORA", "x"]],
                                cue={"rowT.0": at("da copa do mundo"), "rowT.1": at("o nome do garnatio")}))
sh(at("a argentina vai até") + 1.0, clip("20_1", 0, .8))                     # silhueta de torcida (apoio)
g(at("o país onde ele nasceu"), era="che")
sh(at("e a espanha vence"), img("espanha_copa2026_03.jpg", .5, .45, 1.05, 1.18))

# ---------------- BLOCO 10 — DE VOLTA AO COMEÇO ----------------
sh(at("com 22"), clip("02_1", 7.0, .9))                                    # assinatura com o Villa
ov(at("com 22"), at("7 jogos depois") - .2, type="A.age", n=22, sub="EMPRESTADO AO ASTON VILLA")
sh(at("7 jogos depois"), card(type="B.vs", title="PELO ASTON VILLA", l="JOGOS", r="COMO TITULAR", ln=7, rn=0, ls="SÓ SAINDO DO BANCO", rs="MENOS DE 100 MINUTOS",
                              cue={}))
# 7:50–8:00 aprovado pelo Rafa ("tudo perfeito"): mantido como estava
sh(at("e aí a gente volta"), clip("01_1", 23))                             # Rams Park (apoio)
sh(at("2 goleiros reservas"), card(type="A.status", head="O BANCO EM ISTAMBUL", rows=[["GOLEIROS RESERVAS", "2", ""], ["CADEIRA VAZIA", "1", "x"]],
                                   cue={"rowT.0": at("2 goleiros reservas"), "rowT.1": at("uma cadeira vazia", 470)}))
sh(at("e o técnico naiemery"), img("emery_01.jpg", .5, .4, 1.1, 1.25))
sh(at("os melhores pra estar"), clip("02_1", 27.8, .9))                    # abraço com o Emery
ov(at("os melhores pra estar"), at("hoje segundo"), type="A.frase", label="UNAI EMERY:", text="“OS MELHORES SÃO OS QUE VIERAM”")
sh(at("hoje segundo"), card(type="B.checklist", title="O FUTURO DO GARNACHO",
                            rows=[["ASTON VILLA", "NÃO QUER COMPRAR", False], ["CHELSEA", "NÃO QUER DE VOLTA", False]],
                            cue={"rowT.0": at("o aston villa quer"), "rowT.1": at("o chelsea não quer")}))
sh(at("e segundo a imprensa espanhola"), clip("02_2", 6))
sh(at("o retaf"), card(type="B.title", num="UM CLUBE PERGUNTOU POR ELE", name="GETAFE", sub="ONDE ELE COMEÇOU, AINDA CRIANÇA", nameSize=300))
sh(at("e então ele destruiu"), clip("44_1", 20, .8))
sh(at("tem os dois lados"), card(type="A.vs", title="OS DOIS LADOS", ltop="A FAVOR", lbig="18 ANOS", lsub="ESTRELA NUM UNITED EM CRISE", rtop="CONTRA",
                                 rbig="REPORTAGENS", rsub="QUE O LADO DELE NUNCA CONFIRMOU", stamp="",
                                 cue={"tTitle": at("tem os dois lados"), "tL": at("ele virou estrela"), "tR": at("e muita coisa")}))
sh(at("cristiano avisou"), clip("51_1", 140))                              # UR · Cristiano
ov(at("os garotos escutam"), at("o garnatio copiou a comemoração"), type="A.frase", label="O AVISO DO CRISTIANO:", text="“ESCUTAM POR UM OUVIDO E DEIXAM SAIR PELO OUTRO”")
sh(at("o garnatio copiou a comemoração"), card(type="B.checklist", title="O QUE O GARNACHO COPIOU",
                                               rows=[["A COMEMORAÇÃO", "COPIOU", True], ["O PULO", "COPIOU", True], ["A SAÍDA PELO TÚNEL", "COPIOU", True], ["20 ANOS NA ELITE", "NÃO COPIOU", False]],
                                               cue={"rowT.0": at("a comemoração", 510), "rowT.1": at("o pulo", 515), "rowT.2": at("até a saída"), "rowT.3": at("só não copiou")}))
sh(at("ele tem só"), clip("02_3", 6))                                      # Garnacho comemorando pelo Villa
sh(at("ainda dá tempo") + .8, clip("45_1", 150))
sh(at("mas dessa vez"), clip("02_1", 18))                                  # no Villa, close
ov(at("mas dessa vez"), at("e pra você"), type="A.frase", label="DESSA VEZ", text="VAI TER QUE ESCUTAR", cue={"t2": at("vai ter que")})
sh(at("e pra você"), card(type="B.cta", q1="E PRA VOCÊ?", q2="O GARNACHO AINDA VIRA CRAQUE OU JÁ ERA?", opts=["VIRA", "JÁ ERA"],
                          ticker="COMENTA AÍ: VIRA OU JÁ ERA   •   ", cue={"tPulse": at("comenta aqui"), "tTicker": at("comenta aqui")}))
sh(at("deixa seu like"), clip("43_1", 70))
ov(at("deixa seu like"), at("e se você tá vendo"), type="A.subscribe",
   cue={"tLike": at("like", 530), "tSub": at("se inscreve"), "tBell": at("sininho")})
sh(at("e se você tá vendo"), clip("44_1", 40))
sh(at("deixa seu hype") - .4, clip("45_1", 60))
ov(at("deixa seu hype"), at("então é isso"), type="A.hype", text="DEIXA SEU HYPE", tPress=1.2)
sh(at("então é isso"), clip("01_2", 19, .8))
