"""Roteiro de cenas (EDL) do vídeo do Garnacho, sincronizado com audio/garnacho_narracao_v2.mp3.

Cada cena começa numa frase da narração (at("frase") = início da primeira palavra, pelo Whisper com tempo por palavra:
transcripts/garnacho_final_words.json) e vai até o começo da cena seguinte.

Tipos de cena:
  clip(corte, ss, slow=1)       trecho de footage/cuts/<corte>.mp4 a partir de ss (o montador procura a janela sem corte
                                interno mais próxima); slow < 1 = câmera lenta
  img(arquivo, fx, fy, z0, z1)  foto com Ken Burns (zoom z0 -> z1 centrado em fx, fy; pan opcional até px, py);
                                fit="blur" = foto vertical inteira sobre fundo desfocado
  card(params)                  card em tela cheia (mg/cards.html), dura a cena toda
Sobreposições (OVER): cards com fundo transparente por cima das cenas, de t0 a t1.
Os tempos em "cue" são absolutos (segundos da narração) e viram relativos ao início do card.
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
# pausas longas (para anúncio): batida grave e câmera lenta
PAUSES = [at("ele não copiou", 140, end=True), at("não ouve", 330, end=True), at("na prorrogação", 450, end=True)]

# recortes contra logo/placar de transmissão (x0, y0, x1, y1 em fração do quadro)
WATERMARK_CROP = {"21_1": (0.08, 0.13, 0.92, 0.97), "22_1": (0.08, 0.12, 0.92, 0.96), "22_2": (0.08, 0.12, 0.92, 0.96),
                  "23_1": (0.06, 0.08, 0.94, 0.96), "10_2": (0.04, 0.04, 0.96, 0.96), "13_1": (0.04, 0.04, 0.96, 0.96),
                  "05_1": (0.0, 0.0, 0.92, 0.92), "19_1": (0.12, 0.12, 0.88, 0.88), "14_1": (0.08, 0.08, 0.92, 0.92),
                  "15_1": (0.1, 0.1, 0.9, 0.9), "16_1": (0.1, 0.1, 0.9, 0.9), "03_1": (0.06, 0.06, 0.94, 0.94)}
# trechos proibidos dentro de cada corte (texto na tela, cinegrafista na frente etc.)
EXCLUDE = {"05_1": [(0, 2.2)], "01_1": [(0, 21)], "01_2": [(26, 34)], "23_1": [(0, 7.2), (219, 240)]}
# fonte (vídeo do YouTube) e risco de cada corte, para conferir os limites de direitos autorais
SOURCE = {"21_1": "QRDxK2c6X7o", "22_1": "7nstavtGBdA", "22_2": "7nstavtGBdA", "23_1": "XQERmwj6uNQ",
          "02_1": "zaPb7paWcgs", "02_2": "zaPb7paWcgs", "02_3": "zaPb7paWcgs",
          "04_1": "K_GBAVduhO4", "10_2": "sx9fa8XOLN4", "13_1": "y7cB5E2jIys"}
TIER = {"QRDxK2c6X7o": "red", "7nstavtGBdA": "red", "XQERmwj6uNQ": "red",
        "zaPb7paWcgs": "yellow", "K_GBAVduhO4": "yellow", "sx9fa8XOLN4": "yellow", "y7cB5E2jIys": "yellow"}
SUPPORT = {"ronaldo_01.jpg", "ronaldo_03.jpg", "bruno_01.jpg", "piers_01.jpg", "scholes_01.jpg", "dimaria_01.jpg",
           "amorim_01.jpg", "casemiro_01.jpg", "maresca_01.jpg", "emery_01.jpg", "17_1", "01_1", "01_2", "18_1", "20_1"}


def clip(cut, ss, slow=1.0, **o): return dict(k="clip", cut=cut, ss=ss, slow=slow, **o)
def img(f, fx=.5, fy=.5, z0=1.0, z1=1.12, **o): return dict(k="img", f=f, fx=fx, fy=fy, z0=z0, z1=z1, **o)
def card(**p): return dict(k="card", p=p)


S = []    # (início, cena)
OVER = []  # dict(t0, t1, p)


def sh(t, x): S.append((t, x))
def ov(t0, t1, **p): OVER.append(dict(t0=t0, t1=t1, p=dict(p, overlay=True)))


# ---------------- BLOCO 1 — O BANCO VAZIO ----------------
sh(0.0, clip("01_2", 8, .8))                                               # Rams Park vermelho (apoio)
t = at("o técnico relaciona")
sh(t, card(type="A.status", head="O BANCO EM ISTAMBUL", rows=[["GOLEIROS RESERVAS", "2", ""], ["CADEIRA VAZIA", "1", "x"]],
           cue={"rowT.0": at("dois goleiros"), "rowT.1": at("cadeira vazia")}))
t = at("mesmo com uma cadeira")
sh(t, img("garnacho_extra_07.jpg", fit="blur", z0=1.0, z1=1.08))
ov(at("40 milhões") - .2, at("esse ponta"), type="B.mini", head="CUSTOU CERCA DE", n=40, label="MILHÕES DE LIBRAS")
sh(at("esse ponta"), img("garnacho_extra_03.png", .72, .55, 1.15, 1.35))
sh(at("o gol mais bonito") - .35, clip("22_2", 20.45, .5))                  # bicicleta, ângulo de cima (🔴 uso 1 de 2)
sh(at("o nome dele"), clip("10_2", 10.4, .8))                              # costas "GARNACHO 17" (🟡 uso 1 de 2)
ov(at("alejandro"), at("alejandro") + 3.6, type="A.lower", num="17", name="ALEJANDRO GARNACHO", sub="PONTA • 22 ANOS")
sh(at("ele talvez"), img("garnacho_arg_02.jpg", .56, .5, 1.5, 1.75))
sh(at("uma coisa que no país"), clip("04_1", 3.4, .8))                      # com o Cristiano (🟡 uso 1 de 2)
sh(at("e o garnatio pagou"), clip("15_1", 7.5))
sh(at("só que essa queda"), clip("08_1", 12))
ov(at("só que essa queda"), at("a maior referência"), type="A.frase", label="NÃO COMEÇA COM UMA BRIGA", text="COMEÇA COM UM AVISO",
   cue={"t2": at("começa com um aviso")})
sh(at("a maior referência"), img("ronaldo_03.jpg", .5, .42, 1.35, 1.55))
sh(at("avisou antes") - .95, img("garnacho_utd_01.jpg", .2, .33, 1.7, 1.85))
sh(at("mas o garnatio fez"), clip("13_1", .3, .85))                         # close comemorando (🟡 uso 1 de 2)

# ---------------- BLOCO 2 — O MENINO QUE QUERIA SER O CRISTIANO ----------------
sh(at("vamos entender"), card(type="B.title", num="CAPÍTULO 1", name="O MENINO", sub="QUE QUERIA SER O CRISTIANO", nameSize=280))
sh(at("garnatio nasceu"), img("garnacho_extra_06.jpg", fit="blur", z0=1.0, z1=1.08))
ov(at("madrid"), at("jogou no"), type="A.lower", num="2004", name="MADRI", sub="PAI ESPANHOL • MÃE ARGENTINA")
sh(at("jogou no"), img("garnacho_extra_04.png", .72, .55, 1.2, 1.4))
sh(at("mas o sonho"), img("ronaldo_01.jpg", .5, .45, 1.15, 1.3))
sh(at("próximo cristiano") - .4, img("garnacho_extra_02.png", .5, .5, 1.25, 1.1))
sh(at("com 16 anos"), clip("06_1", 13))
ov(at("16 anos"), at("com 17"), type="B.mini", head="COM 16 ANOS", big="UNITED", label="SAI DA ESPANHA", side="l")
sh(at("com 17"), clip("03_1", 1))
ov(at("estreia"), at("com 18"), type="A.lower", num="17", name="ESTREIA", sub="NO MESMO JOGO, GOL DO CRISTIANO")
sh(at("com 18"), img("garnacho_extra_01.png", .32, .55, 1.3, 1.5))
sh(at("liga a europa"), card(type="B.scores", title="LIGA EUROPA • NOVEMBRO DE 2022",
                             rows=[["REAL SOCIEDAD", 0, 1, "UNITED", "PASSE DO CRISTIANO, GOL DO GARNACHO"]], rowT=[.3]))
sh(at("e o garnatio faz o primeiro"), clip("21_1", .1, .75))               # 1º gol (🔴 uso 1 de 2)
sh(at("comemora imitando"), clip("04_1", .3, .8))                          # com o Cristiano (🟡 uso 2 de 2)
sh(at("escreve nas redes") - .6, img("garnacho_extra_03.png", .45, .5, 1.3, 1.15))
ov(at("obrigado") - .3, at("só que depois desse") + .2, type="A.frase", label="NAS REDES:", text="“OBRIGADO, ÍDOLO”", cue={"t2": at("obrigado")})
sh(at("só que depois desse"), img("bruno_01.jpg", .5, .4, 1.1, 1.25))
sh(at("no começo da temporada") - 1.4, clip("05_1", 2.4))
ov(at("no começo da temporada"), at("e duas semanas"), type="A.frase", label="BRUNO FERNANDES:", text="“A ATITUDE NÃO ERA DAS MELHORES”")
sh(at("e duas semanas"), clip("07_1", 1))
ov(at("cr7 diz"), at("o cristiano dá uma entrevista"), type="B.mini", head="2 SEMANAS DEPOIS", big="CR7", label="UMA FRASE QUE VAI PERSEGUI-LO")

# ---------------- BLOCO 3 — O AVISO ----------------
sh(at("o cristiano dá uma entrevista"), img("ronaldo_03.jpg", .5, .48, 1.15, 1.3))
sh(at("ao jornalista"), img("piers_01.jpg", .3, .4, 1.4, 1.55))
ov(at("piers"), at("fala mal"), type="A.lower", num="TV", name="PIERS MORGAN", sub="ENTREVISTA • NOVEMBRO DE 2022")
sh(at("fala mal"), card(type="B.checklist", title="O CRISTIANO FALA MAL DE", rows=[["O CLUBE", "CRITICADO", False], ["O TÉCNICO", "CRITICADO", False], ["OS JOVENS", "CRITICADOS", False]],
                        cue={"rowT.0": at("do clube"), "rowT.1": at("do técnico"), "rowT.2": at("e dos jovens")}))
sh(at("diz que os garotos"), img("garnacho_extra_07.jpg", fit="blur", z0=1.1, z1=1.0))
sh(at("que eles escutam"), clip("16_1", 3))
ov(at("que eles escutam"), at("quando perguntam"), type="A.frase", label="CRISTIANO, SOBRE OS JOVENS:", text="“ENTRA POR UM OUVIDO E SAI PELO OUTRO”",
   cue={"t2": at("mas entram")})
sh(at("quando perguntam"), clip("06_1", 24))
sh(at("dalô"), card(type="B.checklist", title="OS JOVENS QUE O CRISTIANO ADMIRA",
                    rows=[["DALOT", "ELOGIADO", True], ["LISANDRO MARTÍNEZ", "ELOGIADO", True], ["CASEMIRO", "ELOGIADO", True], ["GARNACHO", "FORA DA LISTA", False]],
                    cue={"rowT.0": at("dalô"), "rowT.1": at("lisandro"), "rowT.2": at("kazemiro"), "rowT.3": at("o garnatio não está")}))
sh(at("dias depois o united"), img("garnacho_extra_04.png", .78, .5, 1.5, 1.3))
sh(at("19 dias depois"), clip("17_1", .2))                                  # Cristiano indo pro túnel (apoio)
ov(at("19 dias"), at("o garnatio continua"), type="B.mini", head="DO PASSE AO ADEUS", n=19, label="DIAS")
sh(at("o garnatio continua"), clip("10_2", 1.0, .85))                      # passos e meião (🟡 uso 2 de 2)
sh(at("mas o que ia decidir"), img("garnacho_extra_06.jpg", .5, .22, 1.0, 1.15))
sh(at("e esse ele não copiou"), clip("15_1", 13, .6))
ov(at("e esse ele não copiou"), at("sem o cristiano"), type="A.frase", label="E ESSE…", text="ELE NÃO COPIOU", cue={"t2": at("ele não copiou")})

# ---------------- BLOCO 4 — O HERÓI DE OLD TRAFFORD ----------------
sh(at("sem o cristiano"), card(type="A.title", num="2", name="O HERÓI", sub="DE OLD TRAFFORD", nameSize=230, noOut=False))
sh(at("e o garnatio quer") - .5, img("garnacho_extra_01.png", .55, .5, 1.1, 1.3))
sh(at("um ano depois"), img("garnacho_utd_01.jpg", .18, .35, 1.5, 1.7))
sh(at("acerta uma bicicleta") - .2, clip("22_1", 25.3, .6))                # bicicleta (🔴 uso 2 de 2)
sh(at("corre para a torcida"), img("garnacho_extra_02.png", .45, .45, 1.1, 1.35))
sh(at("o gol ganhou"), card(type="B.title", num="PRÊMIO DA FIFA", name="PUSKÁS", sub="O GOL MAIS BONITO DO ANO", nameSize=300))
sh(at("só que no mês seguinte"), clip("16_1", 10))
sh(at("além da do united"), img("scholes_01.jpg", .45, .45, 1.2, 1.35))
ov(at("além da do united"), at("diz que o garnatio"), type="A.lower", num="18", name="PAUL SCHOLES", sub="LENDA DO UNITED")
sh(at("diz que o garnatio"), clip("03_1", 7.5))
ov(at("egoísta") - .1, at("o garnatio responde"), type="B.mini", head="PAUL SCHOLES", big="EGOÍSTA", label="SÓ PENSA NO PRÓPRIO GOL")
sh(at("o garnatio responde") - .12, clip("23_1", 15.2, .7))                      # close na final (🔴 uso 1 de 2)
sh(at("final da copa da inglaterra"), card(type="B.scores", title="FINAL DA COPA DA INGLATERRA • 2024",
                                            rows=[["MAN. UNITED", 2, 1, "MAN. CITY", "O GARNACHO ABRE O PLACAR"]], rowT=[.4]))
sh(at("ele abre o placar") - .5, clip("23_1", 10.4, .8))                   # o gol (🔴 uso 2 de 2)
sh(at("o united vence") + .2, img("garnacho_extra_07.jpg", fit="blur", z0=1.0, z1=1.1))
ov(at("com 19 anos"), at("a marcar numa final") + 1.5, type="A.lower", num="19", name="1º ADOLESCENTE", sub="A MARCAR NUMA FINAL DESDE O CR7")
sh(at("a marcar numa final"), img("garnacho_extra_03.png", .6, .5, 1.3, 1.15))
sh(at("desde o cristiano"), img("ronaldo_03.jpg", .5, .35, 1.6, 1.8))
sh(at("só que semanas depois"), img("garnacho_arg_03.jpg", .5, .55, 1.2, 1.45))
sh(at("e no país do messi imitar"), clip("13_1", 2.0, .75))               # (🟡 uso 2 de 2)
ov(at("e no país do messi imitar"), at("o garnatio já tinha"), type="B.mini", head="NO PAÍS DO MESSI", big="CR7?", label="IMITAR O CRISTIANO TEM PREÇO")

# ---------------- BLOCO 5 — NO PAÍS DO MESSI ----------------
sh(at("o garnatio já tinha"), card(type="A.vs", ltop="NA BASE", lbig="ESPANHA", lsub="JOGOU PELA SUB-18", rtop="ESCOLHEU", rbig="ARGENTINA",
                                   rsub="A SELEÇÃO DA MÃE", stamp="ESCOLHA", stampSide="r", stampMark="ok", stampW=440,
                                   cue={"tR": at("mas escolheu"), "tStamp": at("mas escolheu") + 1.2}))
sh(at("e ele quer que a argentina"), clip("07_1", 8))
sh(at("só que na argentina"), clip("20_1", 4, .8))
sh(at("o de maria"), img("dimaria_01.jpg", .5, .4, 1.3, 1.45))
sh(at("dá um conselho"), img("garnacho_utd_01.jpg", .2, .33, 1.75, 1.55))
ov(at("o de maria"), at("e o garnatio ainda comenta"), type="A.frase", label="DI MARÍA, PARCEIRO DO MESSI:", text="“NÃO COMEMORARIA COMO O CRISTIANO”",
   cue={"t2": at("no lugar dele")})
sh(at("e o garnatio ainda comenta"), card(type="B.alert", head="COMENTÁRIO NO POST DO VINI JR.", big="VINI JR.", sub="“MELHOR JOGADOR DO MUNDO”",
                                         banner="PRA QUEM JOGA COM O MESSI, PEGA MAL",
                                         cue={"tSub": at("melhor jogador"), "tBanner": at("pra quem joga")}))
sh(at("na copa américa ele"), img("garnacho_arg_02.jpg", .5, .45, 1.3, 1.45))
sh(at("a argentina é campeã") - .2, card(type="A.title", num="24", name="CAMPEÃ", sub="ARGENTINA • COPA AMÉRICA 2024", nameSize=230))
sh(at("e depois da final"), img("garnacho_extra_06.jpg", fit="blur", z0=1.08, z1=1.0))
sh(at("ele precisa postar"), img("garnacho_extra_01.png", .4, .5, 1.6, 1.4))
ov(at("uma foto") - .2, at("ele realizou"), type="B.mini", head="A RESPOSTA", big="FOTO", label="ABRAÇADO COM O CAMISA 10")
sh(at("ele realizou"), img("garnacho_extra_04.png", .7, .5, 1.3, 1.5))
sh(at("o ídolo de verdade") - .3, img("ronaldo_01.jpg", .5, .4, 1.3, 1.15))
sh(at("e de volta a manchester"), card(type="A.title", num="3", name="O TÉCNICO", sub="QUE NÃO ACEITA NADA DISSO", nameSize=210))

# ---------------- BLOCO 6 — O TÉCNICO QUE NÃO DEIXOU PASSAR ----------------
sh(at("antes disso"), clip("08_1", 15))
sh(at("contra o leicester"), clip("14_1", .3))
sh(at("o bruno explica"), img("bruno_01.jpg", .5, .35, 1.3, 1.45))
sh(at("ele sente que perdeu") + .9, clip("16_1", 13))
ov(at("ele sente que perdeu"), at("com 20 anos") + .5, type="B.mini", head="BRUNO EXPLICA", big="TORCIDA", label="PERDEU A CONFIANÇA DE PARTE DELA")
sh(at("aí chega o ruben"), img("amorim_01.jpg", .62, .45, 1.5, 1.7))
ov(at("aí chega o ruben"), at("no primeiro mês") + 1.0, type="A.lower", num="NOV", name="RÚBEN AMORIM", sub="NOVO TÉCNICO DO UNITED")
sh(at("no primeiro mês") + 1.0, card(type="B.scores", title="CLÁSSICO • DEZEMBRO DE 2024", rows=[["MAN. CITY", 1, 2, "MAN. UNITED", "O GARNACHO FICA DE FORA"]],
                                     cue={"rowT.0": at("fora do clássico")}))
sh(at("dois meses depois"), clip("06_1", 2))
ov(at("contra o ipswich"), at("o amorim precisa"), type="A.lower", num="10", name="UNITED X IPSWICH", sub="UM EXPULSO • FEVEREIRO DE 2025")
sh(at("o amorim precisa"), clip("15_1", 1.5))
sh(at("o garnatio passa reto"), clip("05_1", 4.4, .85))
sh(at("dois anos antes", 290), clip("17_1", .2))                                # Cristiano saindo antes do fim (apoio)
sh(at("saiu antes") + .45, img("ronaldo_03.jpg", .5, .45, 1.2, 1.4))
sh(at("o garnatio copiou a bicicleta"), card(type="B.checklist", title="O QUE O GARNACHO COPIOU", rows=[["A BICICLETA", "COPIOU", True], ["O PULO", "COPIOU", True], ["A SAÍDA", "COPIOU", True]],
                                             cue={"rowT.0": at("copiou a bicicleta"), "rowT.1": at("copiou o pulo"), "rowT.2": at("copiava a saída")}))
sh(at("a punição"), img("garnacho_utd_01.jpg", .22, .38, 1.35, 1.55))
ov(at("a punição"), at("e aqui vem"), type="A.frase", label="A PUNIÇÃO:", text="PAGAR UM JANTAR PRO ELENCO INTEIRO", cue={"t2": at("pagar um jantar")})
sh(at("e aqui vem"), clip("07_1", 1, .8))
sh(at("segundo o jornal"), card(type="B.checklist", title="SEGUNDO O THE SUN: OS LÍDERES DO VESTIÁRIO",
                                rows=[["BRUNO FERNANDES", "LÍDER", True], ["CASEMIRO", "LÍDER", True], ["HARRY MAGUIRE", "LÍDER", True], ["GARNACHO", "CHAMADO", False]],
                                cue={"rowT.0": at("bruno fernandes", 317), "rowT.1": at("kazemiro", 318), "rowT.2": at("harry maguire"), "rowT.3": at("chamam o garnatio")}))
sh(at("o motivo"), img("garnacho_extra_06.jpg", .5, .22, 1.15, 1.0))
ov(at("o motivo"), at("pede mais de uma vez"), type="A.frase", label="O MOTIVO:", text="CENTRADO DEMAIS NELE MESMO", cue={"t2": at("um comportamento")})
sh(at("pede mais de uma vez"), clip("06_1", 19))
sh(at("kazemiro um dos"), img("casemiro_01.jpg", .5, .35, 1.1, 1.25))
ov(at("kazemiro um dos"), at("agora era ele") - 1.0, type="A.lower", num="18", name="CASEMIRO", sub="UM DOS ELOGIADOS PELO CR7")
sh(at("agora era ele") - 1.0, clip("16_1", .5))
sh(at("e o garnatio não ouve"), img("garnacho_extra_07.jpg", fit="blur", z0=1.0, z1=1.12))

# ---------------- BLOCO 7 — A NOITE DE BILBAO ----------------
sh(at("se o united ganha"), card(type="B.title", num="CAPÍTULO 4", name="BILBAO", sub="FINAL DA LIGA EUROPA • MAIO DE 2025", nameSize=300))
sh(at("volta pra champions") - .8, clip("18_1", 3))                        # torcida em Bilbao (apoio)
sh(at("o garnatio jogou todas"), img("garnacho_extra_04.png", .65, .5, 1.15, 1.3))
sh(at("mas começa no banco"), card(type="B.scores", title="FINAL DA LIGA EUROPA • BILBAO", rows=[["TOTTENHAM", 1, 0, "MAN. UNITED", "O GARNACHO ENTRA FALTANDO 20 MINUTOS"]],
                                  cue={"rowT.0": at("o united perde")}))
sh(at("ainda no estádio"), img("garnacho_arg_02.jpg", .55, .5, 1.6, 1.8))
sh(at("a temporada foi") + .6, img("garnacho_extra_03.png", .65, .5, 1.4, 1.2))
ov(at("a temporada foi"), at("na mesma noite"), type="A.frase", label="O DESABAFO:", text="“A TEMPORADA FOI UMA P#&@%”")
sh(at("na mesma noite"), clip("18_1", 24))
ov(at("jogado aos leões") - .2, at("dias depois segundo"), type="B.mini", head="O IRMÃO, NAS REDES", big="AOS LEÕES", label="“JOGADO AOS LEÕES”")
sh(at("dias depois segundo"), img("amorim_01.jpg", .6, .4, 1.3, 1.5))
sh(at("na frente do elenco"), img("garnacho_extra_01.png", .3, .5, 1.5, 1.3))
ov(at("é melhor você"), at("o garnatio é separado"), type="A.frase", label="AMORIM, SEGUNDO O DAILY MAIL:", text="“É MELHOR VOCÊ ORAR…”")
sh(at("o garnatio é separado"), img("garnacho_utd_01.jpg", .17, .4, 1.25, 1.45))
sh(at("em 1 ano vai"), card(type="A.vs", ltop="MAIO DE 2024", lbig="HERÓI", lsub="DE WEMBLEY", rtop="MAIO DE 2025", rbig="ENCOSTADO", rsub="FORA DO GRUPO",
                            stamp="EM 1 ANO", stampSide="c", stampMark="x", stampW=440, cue={"tR": at("pro grupo"), "tStamp": at("encostados")}))
sh(at("no fim da janela"), clip("19_1", 1))
ov(at("40 milhões", 380) - .2, at("era a chance"), type="B.mini", head="O CHELSEA PAGA CERCA DE", n=40, label="MILHÕES DE LIBRAS", sub="CONTRATO DE 7 ANOS")
sh(at("era a chance"), img("garnacho_extra_06.jpg", fit="blur", z0=1.0, z1=1.1))

# ---------------- BLOCO 8 — A MESMA CABEÇA EM LONDRES ----------------
sh(at("três meses depois"), img("maresca_01.jpg", .55, .4, 1.1, 1.25))
ov(at("em zumaresca") - .3, at("o garnatio veio"), type="A.lower", num="CHE", name="ENZO MARESCA", sub="TÉCNICO DO CHELSEA")
sh(at("dá o recado"), img("garnacho_extra_02.png", .48, .5, 1.5, 1.3))
ov(at("o garnatio veio", 400), at("e aí chega o jogo"), type="A.frase", label="MARESCA:", text="“NO ANTIGO CLUBE, NÃO TREINAVA 100%”")
sh(at("e aí chega o jogo"), clip("19_1", 14.5))
sh(at("ele entra aos"), card(type="B.counter", head="CHELSEA X MAN. UNITED • ABRIL DE 2026", n=15, label="BOLAS PERDIDAS", sub="ENTROU AOS 16 MINUTOS",
                             banner="CHELSEA 0 X 1 UNITED", cue={"tBanner": at("o chelsea perde por")}))
sh(at("segundo o the sun no intervalo"), img("garnacho_extra_07.jpg", .5, .2, 1.1, 1.25))
ov(at("segundo o the sun no intervalo"), at("em campo o cole"), type="A.frase", label="SEGUNDO O THE SUN, NO INTERVALO:", text="COMPANHEIROS PARTEM PRA CIMA DELE",
   cue={"t2": at("alguns companheiros")})
sh(at("em campo o cole"), card(type="B.alert", head="EM CAMPO", big="PALMER", sub="VISTO DANDO BRONCA NO GARNACHO", tSub=1.0))
sh(at("no united foram"), card(type="A.vs", ltop="NO UNITED", lbig="LÍDERES", lsub="BRUNO, CASEMIRO E MAGUIRE", rtop="NO CHELSEA", rbig="COMPANHEIROS",
                               rsub="DE NOVO", stamp="O PROBLEMA, NÃO", stampSide="c", stampMark="x", stampW=620,
                               cue={"tR": at("no chelsea de novo"), "tStamp": at("o problema")}))
sh(at("no mesmo mês"), img("garnacho_extra_04.png", .7, .45, 1.6, 1.4))
sh(at("comecei a fazer"), img("garnacho_arg_02.jpg", .55, .5, 1.5, 1.7))
ov(at("comecei a fazer"), at("a temporada termina"), type="A.frase", label="GARNACHO, À SKY:", text="“COMECEI A FAZER UMAS COISAS ERRADAS”",
   cue={"t1": at("comecei a fazer") - .1, "t2": at("comecei a fazer")})
sh(at("a temporada termina"), img("garnacho_extra_03.png", .7, .55, 1.15, 1.35))
ov(at("um gol em"), at("e aí sai a lista"), type="B.mini", head="PREMIER LEAGUE 2025/26", n=1, label="GOL EM 24 JOGOS", side="l")

# ---------------- BLOCO 9 — A COPA QUE ELE VIU DE CASA ----------------
sh(at("e aí sai a lista"), card(type="A.status", head="LISTA DA ARGENTINA", rows=[["COPA DO MUNDO", "2026", ""], ["GARNACHO", "FORA", "x"]],
                                cue={"rowT.0": at("da copa do mundo"), "rowT.1": at("o nome do garnatio")}))
sh(at("a argentina vai até"), clip("20_1", 0, .8))
sh(at("o país onde ele nasceu"), img("garnacho_arg_03.jpg", .3, .62, 1.3, 1.5))
sh(at("e a espanha vence"), card(type="B.alert", head="FINAL DA COPA DO MUNDO 2026", big="ESPANHA", sub="CAMPEÃ NA PRORROGAÇÃO", tSub=1.2,
                                 banner="O PAÍS ONDE ELE NASCEU", tBanner=2.6))

# ---------------- BLOCO 10 — DE VOLTA AO COMEÇO ----------------
sh(at("com 22 anos"), clip("02_1", 7.0, .9))                               # assinatura com o Villa (🟡 uso 1 de 2)
ov(at("aston villa", 460), at("7 jogos depois"), type="A.lower", num="22", name="ASTON VILLA", sub="EMPRESTADO PELO CHELSEA")
sh(at("7 jogos depois"), card(type="B.vs", title="PELO ASTON VILLA", l="JOGOS", r="COMO TITULAR", ln=7, rn=0, ls="SÓ SAINDO DO BANCO", rs="MENOS DE 100 MINUTOS",
                              cue={}))
sh(at("e aí a gente volta"), clip("01_1", 23))                             # Rams Park (apoio)
sh(at("2 goleiros reservas"), card(type="A.status", head="O BANCO EM ISTAMBUL", rows=[["GOLEIROS RESERVAS", "2", ""], ["CADEIRA VAZIA", "1", "x"]],
                                   cue={"rowT.0": at("2 goleiros reservas"), "rowT.1": at("uma cadeira vazia", 470)}))
sh(at("e o técnico naiemery"), img("emery_01.jpg", .5, .4, 1.1, 1.25))
sh(at("os melhores pra estar"), clip("02_1", 27.8, .9))                    # abraço com o Emery (🟡 uso 2 de 2)
ov(at("os melhores pra estar"), at("hoje segundo"), type="A.frase", label="UNAI EMERY:", text="“OS MELHORES SÃO OS QUE VIERAM”")
sh(at("hoje segundo"), card(type="B.checklist", title="O FUTURO DO GARNACHO",
                            rows=[["ASTON VILLA", "NÃO QUER COMPRAR", False], ["CHELSEA", "NÃO QUER DE VOLTA", False]],
                            cue={"rowT.0": at("o aston villa quer"), "rowT.1": at("o chelsea não quer")}))
sh(at("e segundo a imprensa espanhola"), img("garnacho_extra_01.png", .35, .5, 1.25, 1.45))
sh(at("o retaf"), card(type="B.title", num="UM CLUBE PERGUNTOU POR ELE", name="GETAFE", sub="ONDE ELE COMEÇOU, AINDA CRIANÇA", nameSize=300))
sh(at("e então ele destruiu"), img("garnacho_extra_07.jpg", fit="blur", z0=1.12, z1=1.0))
sh(at("tem os dois lados"), card(type="A.vs", title="OS DOIS LADOS", ltop="A FAVOR DELE", lbig="18 ANOS", lsub="ESTRELA NUM UNITED EM CRISE", rtop="MAS",
                                 rbig="REPORTAGENS", rsub="O LADO DELE NUNCA CONFIRMOU", stamp="",
                                 cue={"tR": at("e muita coisa")}))
sh(at("mas o cristiano avisou"), img("ronaldo_03.jpg", .5, .4, 1.4, 1.6))
sh(at("os garotos escutam") + .8, img("garnacho_extra_04.png", .72, .5, 1.3, 1.5))
ov(at("os garotos escutam"), at("o garnatio copiou a comemoração"), type="A.frase", label="O AVISO DO CRISTIANO:", text="“ESCUTAM POR UM OUVIDO E DEIXAM SAIR PELO OUTRO”")
sh(at("o garnatio copiou a comemoração"), card(type="B.checklist", title="O QUE O GARNACHO COPIOU",
                                               rows=[["A COMEMORAÇÃO", "COPIOU", True], ["O PULO", "COPIOU", True], ["A SAÍDA PELO TÚNEL", "COPIOU", True], ["20 ANOS NA ELITE", "NÃO COPIOU", False]],
                                               cue={"rowT.0": at("a comemoração", 510), "rowT.1": at("o pulo", 515), "rowT.2": at("até a saída"), "rowT.3": at("só não copiou")}))
sh(at("ele tem só"), img("garnacho_extra_02.png", .5, .5, 1.1, 1.3))
sh(at("ainda dá tempo") + .1, img("garnacho_arg_03.jpg", .3, .6, 1.25, 1.1))
ov(at("mas dessa vez"), at("e pra você"), type="A.frase", label="DESSA VEZ", text="VAI TER QUE ESCUTAR", cue={"t2": at("vai ter que")})
sh(at("e pra você"), card(type="B.cta", q1="E PRA VOCÊ?", q2="O GARNACHO AINDA VIRA CRAQUE OU JÁ ERA?", opts=["VIRA", "JÁ ERA"],
                          ticker="COMENTA AÍ: VIRA OU JÁ ERA   •   ", cue={"tPulse": at("comenta aqui"), "tTicker": at("comenta aqui")}))
sh(at("deixa seu like"), img("garnacho_extra_06.jpg", fit="blur", z0=1.0, z1=1.1))
ov(at("deixa seu like"), at("e se você tá vendo"), type="A.subscribe",
   cue={"tLike": at("like"), "tSub": at("se inscreve"), "tBell": at("sininho")})
sh(at("e se você tá vendo"), clip("06_1", 7))
sh(at("então é isso"), clip("01_2", 19, .8))
