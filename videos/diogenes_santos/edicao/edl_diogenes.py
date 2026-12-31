"""Roteiro de cenas (EDL) do vídeo do Diógenes (Santos), sincronizado com narracao_diogenes_final_109x_v2 (9:26; sem "Uma das defesas mais espetaculares do campeonato", a pedido do Rafa).

Vídeo-homenagem: nada do acidente, sem falhas dele, sem música até o Rafa pedir. Este vídeo não vai para o main.
Cada cena começa numa palavra da narração: at("frase", depois) = início da primeira palavra (Whisper com tempo por palavra).
Recortes: crops.json (gerado por autocrop.py: tira o logo sem cortar rosto). Cortes derivados dos vídeos verticais, já em 16:9
e acompanhando o rosto ou a bola: 07a 07b 09a 09b 28a 30a 30b 30c 47a-47d 48a-48e 49a 49b (reframe.py e pan.py); 27a, 27b e 50a sem o logo; 01f1-01f4 (fotos), 19a, 24a e 41a (prep.py).
"""
import json, re, unicodedata, os

ROOT = os.getcwd()
_words = [w for s in json.load(open("diogenes_final_words_v2.json")) for w in s["words"]]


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


AUDIO = "narracao_diogenes_final_109x_v2.wav"
PLAYER = ("Diógenes", "diogenes")
PAUSES = []; GRADE = []
WATERMARK_CROP = {}
EXCLUDE = {"01_1": [(27.27, 31.76), (64.77, 69.26), (95.1, 99.56), (120.6, 127.9), (145.02, 149.34), (171.55, 176.17), (214.46, 218.87),
                    (232.17, 236.56), (251.06, 257.9), (266.98, 271.16), (295.7, 300.09)]}
# cortes falsos da detecção de cena (câmera rápida), conferidos quadro a quadro
SCENE_IGNORE = {"11_1": [(57.0, 61.0)], "41a": [(0, 4)], "56_1": [(53.85, 58.65), (63.4, 68.12), (80.5, 83.0)]}

_id = {"01": "M708zPlvAak", "02": "o8vcUVghch4", "03": "sR2vs_jgVis", "04": "_jj-rrp6ziM", "05": "9dxp-_Ntx-I", "06": "DuEqGeK78vs",
       "07": "5XTYsloS_bg", "08": "C2dX-aHs6a0", "09": "j2x--c0KGnY", "10": "Y2wVjYARfeo", "11": "DRg1BRBWCtQ", "12": "VFQTpiekX8A",
       "13": "KcDxTSLh5xE", "14": "ABsdjO4w4b0", "15": "nhd5V_WB9As", "16": "Bgk3ye6pyqo", "17": "Qw6bus3hKbc", "18": "BmFjojQYnSo",
       "19": "8tVLqkPBqBA", "20": "GEgc0iPCDWs", "21": "KarVVPSVTyA", "22": "qtfjph2nt0g", "23": "zFvEHTQDjKg", "24": "UitvD3xoPTI",
       "25": "4XGDQipU3gg", "26": "UooshKJvSS8", "27": "aGM-xFSsRmU", "28": "E-C60-Cpc1k", "29": "f_RHHm1icHk", "30": "KcgBBkc8w-Y",
       "31": "1P-Jf3byhuY", "32": "J8R4fgFiP08", "33": "b8OVzvDRM2I", "34": "XH2KXyuJOPY", "35": "lUGLdVQpT3k", "36": "cIvS27kaR3g",
       "37": "cTxT3vIjrtU", "38": "hj1-ZBAI9OY", "40": "0n-FfKPSwaQ", "41": "CiO_FsZdSTg", "42": "TKAgp08aqLg", "43": "GhWi16S-3Os",
       "44": "T5sSJVoSR9g", "45": "e93V9EpyMk8", "46": "MeiFfdX7IoI", "47": "HDuiOAkr6_Q", "48": "RZUP4T551KM",
       "39": "WX3d0_ems0I", "49": "ahtHhdCrWgw", "50": "v6_GX8ODEO8", "51": "hvgghe4q8qk", "52": "tCxVCbT1d2Y", "53": "a4vTneFrDC8",
       "54": "dWAL6jWgM9A", "55": "AeejYIJo9VM", "56": "pbSP_knGIRQ", "57": "L9S1ALStuRc", "58": "0Jc5G3-_k-M", "59": "3HpCxKkvjrA",
       "60": "ey5sNnwNdJw", "61": "w1PBqGt4kOk", "62": "U6SPMt1c4U8", "63": "MYAzHexR-BU", "64": "pMEceEmdomc", "65": "opORJqZ8rME", "66": "cnqi4CZRmWc", "67": "M1T-WGVP-mw"}
SOURCE = {f[:-4]: _id.get(f[:2], f[:2]) for f in sorted(os.listdir("footage/cuts")) if f.endswith(".mp4")}
# bastidores e entrevistas (Santos TV, UOL, zona mista) = interview; lances filmados da arquibancada/transmissão = yellow (até 4 s)
TIER = {s: "interview" for s in SOURCE.values()}
for k in ("47", "48", "49", "50", "56", "58", "60", "62", "63"): TIER[_id[k]] = "yellow"
SOURCE_MAX = {_id["47"]: 3, _id["48"]: 3, _id["62"]: 3, _id["63"]: 4}    # os lances-chave citados na narração
INTERVIEW = set()
SUPPORT = {"64_1", "65_1", "66_1", "66_2", "57_1", "22_1_3"}
SUPPORT_LONG_OK = {"22_1_3"}
NOT_PLAYER = {"53_1", "59_1", "61_1"}

_crops = json.load(open("crops.json")) if os.path.exists("crops.json") else {}


def clip(cut, ss, slow=1.0, **o):
    d = dict(k="clip", cut=cut, ss=ss, slow=slow, **o)
    c = _crops.get(f"{cut}@{ss}")
    if c and "crop" not in d: d["crop"] = tuple(c)
    if slow < .92 and "interp" not in d: d["interp"] = True
    return d


def card(**p): return dict(k="card", p=p)


S = []; OVER = []
def sh(t, x): S.append((t, x))
def ov(t0, t1, **p): OVER.append(dict(t0=t0, t1=t1, p=dict(p, overlay=True)))
def chapter(t, n, name, sub, size=280): sh(t, card(type="B.title", num=f"CAPÍTULO {n}", name=name, sub=sub, nameSize=size, cell=8))


# ---------------- ABERTURA ----------------
sh(0.0, clip("09b", .35))                                                    # DIÓGENES 1 na Vila
sh(at("mas eu não me sentiria"), clip("22_1_4", 24.95, .72))                   # abraçando os companheiros no Morumbis
sh(at("então resolvi"), clip("04_1", 2.98, .88))                              # sorrindo no treino
sh(at("eu que sou santista"), clip("23_2", 64.0, .56))                         # braços abertos para a torcida
sh(at("e se eu posso"), clip("01_1", 226.6))                                  # entrevista à Santos TV, sorriso
sh(at("diógenes vinícius") - .06, card(type="A.perfil", l1="DIÓGENES VINÍCIUS", l2="DA SILVA", tag="25 ANOS • 1,90 M • GOLEIRO DO SANTOS",
   a=os.path.join(ROOT, "perfil"), na=168, cue={"tS": at("25 anos")}))

# ---------------- CAPÍTULO 1 — O COMEÇO ----------------
chapter(at("goleiro do santos", end=True) + .1, 1, "O INÍCIO", "ITAPECERICA DA SERRA • GRANDE SÃO PAULO")
t = at("e começa a jogar bola"); u = at("ele começa no futebol") + .15
sh(t, clip("01f1", 0.0)); ov(t + .05, u - .03, type="A.lower", name="CAPÃO REDONDO", sub="NA ESCOLINHA DO TIO")   # foto de criança
v = at("bom de cabeça"); w = at("sempre o mais alto") + .5
sh(u, clip("12_1", 54.0))
ov(u + .05, w - .03, type="B.mini", head="COMEÇOU COMO", big="ZAGUEIRO", cue={"tNum": at("zagueiro", u)})
x = at("aí chega a copa danone")
sh(w, clip("02_1", 1.0))
y = at("dia de jogo") + .65
sh(x, clip("01f2", 0.0)); ov(x + .2, y - .03, type="A.lower", name="COPA DANONE", sub="TORNEIO DE CRIANÇAS", tf={"s": .8, "x": -30})     # foto do time
z = at("alguém tem que ir"); a = at("no começo ele não gosta")
sh(y, clip("03_1", 36.0)); sh(z, clip("12_1", 33.12, .67))
ov(y + 1.2, a - .03, type="A.status", rows=[["GOLEIRO DO TIME", "NÃO APARECEU", "x"], ["NO GOL", "DIÓGENES", "ok"]],
   cue={"rowT.0": at("e o goleiro do time"), "rowT.1": at("e quem vai")})
sh(a, clip("01_1", 176.62)); b = at("e se jogar ali")
sh(b, clip("14b", .15))
c = at("só que anos depois"); sh(c, clip("12_1", 51.0))
d = at("que sempre teve"); sh(d, clip("01_1", 198.2))
ov(d, d + 3.55, type="A.frase", label="DIÓGENES, À SANTOS TV:", text="“SEMPRE TIVE CORAGEM DE SE JOGAR NA BOLA”")
sh(d + 3.55, clip("01f3", 0.0))                                        # foto com o tio
e = at("no fim o diógenes se apaixona"); sh(e, clip("04_1", 9.0))
f = at("sempre que faltava"); sh(f, clip("03_1", 48.5))
g = at("o diógenes então começa"); sh(g, clip("01_1", 208.8))
h = at("ele faz um teste"); sh(h, clip("02_1_2", 8.0))
i = at("e ele é recusado"); j = at("mas ele não desiste"); sh(i, clip("01_1_2", 101.22))
ov(i, j - .03, type="B.checklist", rows=[["CORINTHIANS", "NÃO", False], ["PALMEIRAS", "NÃO", False], ["SANTOS", "NÃO", False]],
   cue={"rowT.0": i + .1, "rowT.1": i + .7, "rowT.2": at("inclusive no santos") + .1})
sh(j, clip("16_1_4", 149.0))
k = at("de lá ele se muda"); sh(k, clip("01_1", 272.0))
l = at("e ganha títulos"); sh(l, clip("41a", .3, .8))
m = at("depois vai para o avaí"); sh(m, clip("14a", .2))
n = at("com 19 anos")
ov(at("ele entra para a categoria"), n - .03, type="B.timeline", title="A CAMINHADA NA BASE", pos=[.035, .5, .965], tf={"s": .86, "x": 134},
   points=[["TABOÃO DA SERRA", "SÃO PAULO"], ["INTERNACIONAL", "RIO GRANDE DO SUL"], ["AVAÍ", "SANTA CATARINA"]],
   cue={"ptT.0": at("taboão da serra"), "ptT.1": at("internacional"), "ptT.2": at("avaí")})
o = at("e quem abre a porta") + .15; sh(n, clip("12_1", 55.0))
ov(n + .05, o - .03, type="A.age", n=19, sub="DE VOLTA PARA PERTO DE CASA")
sh(o, clip("01_1", 6.0))                                                     # os três goleiros no treino do Santos
p = at("com 20 anos"); q = at("tem o joão paulo") - .35; sh(p, clip("11_1", 57.15))
ov(p + .05, q - .03, type="A.age", n=20, sub="NO ELENCO PROFISSIONAL", tf={"x": 1090, "y": -630})
r = at("e mais quatro goleiros"); sh(q, clip("65_1", 67.8))
ov(q + .1, r - .03, type="A.lower", name="JOÃO PAULO", sub="DONO DA POSIÇÃO")
s = at("o diógenes até chega"); sh(r, clip("38_1", 11.25))
ov(r + .1, s - .03, type="B.mini", head="NA FRENTE DELE, MAIS", n=4, label="GOLEIROS RESERVAS")
t = at("jogo profissional") - .1; sh(s, clip("43_1", 21.6, .95, crop=(.14, .07, 1, .93))); sh(t, clip("37_1", 25.75, .84))
u = at("então ele faz"); sh(u, clip("02_2", 9.0))
v = at("ele pede para descer"); sh(v, clip("01_1_2", 25.6))

# ---------------- CAPÍTULO 2 — A COPINHA ----------------
w = at("ele disputa a copinha") - .1; chapter(w, 2, "A COPINHA", "JANEIRO DE 2022"); w += 4
x = at("0 a 0"); sh(w, clip("17_1_2", 19.3))
ov(w + .05, x - .03, type="A.age", n=21, sub="NO MEIO DA COPINHA")
y = at("o diógenes pega a primeira") + .55; sh(x, clip("17_1", 170.5))
ov(x, y - .03, type="B.scores", title="COPINHA • TERCEIRA FASE", rows=[["SANTOS", 0, 0, "FERROVIÁRIA"]])
z = at("e o santos passa para a próxima") + .75; sh(y, clip("01_1", 20.55, .8))        # pênalti defendido contra a Ferroviária
a = at("2 a 1 para o santos") - .1; sh(z, clip("17_1", 77.0, .49))
b = at("o john kennedy chuta"); sh(a, clip("53_1", 33.05, .69))
ov(a + .1, b - .03, type="B.scores", title="COPINHA • OITAVAS DE FINAL", rows=[["SANTOS", 2, 1, "FLUMINENSE"]])
c = at("e o diógenes defende"); sh(b, clip("18_1", 72.68)); sh(c, clip("18_2", 66.3))
d = c + 2.4; sh(d, clip("16_1_4", .3, crop=(.14, 0, 1, .86)))
e = at("quartas de final"); sh(e, clip("16_1_3", 30.1, .75))
f = at("2 a 2 com gol"); g = at("pênaltis de novo"); sh(f, clip("16_1_2", 153.2))
ov(f, g - .03, type="B.scores", title="COPINHA • QUARTAS DE FINAL", rows=[["SANTOS", 2, 2, "MIRASSOL"]])
h = at("pega outro") - .05; i = at("depois do jogo ele resume") + 1.1
sh(g, clip("16_1_3", 62.35, .8)); sh(h, clip("50a", .5, .71))              # as duas defesas contra o Mirassol
ov(h + .15, i - .03, type="A.status", rows=[["PÊNALTIS DEFENDIDOS", "2", "ok"], ["SANTOS", "NA SEMIFINAL", "ok"]], tf={"y": -700}, cue={"rowT.0": h + .25, "rowT.1": at("e o santos passa", h)})
sh(i, clip("01_1_2", 164.45))
j = at("pude aparecer") - .05; k = at("o santos chega até a final") + .7; sh(j, clip("16_1_4", 120.0))
ov(j, k - .03, type="A.frase", label="DIÓGENES, DEPOIS DO JOGO:", text="“PUDE APARECER NOS MOMENTOS DECISIVOS”")
l = at("mas a torcida do santos"); sh(k, clip("01_1", 238.0))
m = at("e aí você pensa"); sh(l, clip("19_1_3", 12.05, .9))
ov(l + .1, m - .03, type="B.mini", head="A TORCIDA JÁ SABIA O NOME:", big="DIÓGENES", cue={"tNum": l + 1.5})
sh(m, clip("01_1_2", 69.6))

# ---------------- CAPÍTULO 3 — QUATRO ANOS ----------------
n = at("ainda não") - .1; chapter(n, 3, "QUATRO ANOS", "ESPERANDO A ESTREIA"); n += 4
o = at("e nada do diógenes") + .75; sh(n, clip("42_1", 17.95))
ov(n + .05, o - .03, type="A.lower", num="2023", name="SÉRIE B", sub="PELA PRIMEIRA VEZ NA HISTÓRIA", tf={"s": .85, "x": 915})
p = at("o goleiro que subiu") + .72; sh(o, clip("04_1", 41.1))
q = at("passa anos esperando"); sh(p, clip("43_1", 29.55, .7, crop=(.14, 0, 1, .86))); sh(q, clip("04_1", 56.1))
r = at("até que chega um jogo"); s = at("o titular gabriel brazão"); sh(r, clip("19a", .05, .72))
ov(r + .85, s - .03, type="A.lower", num="2024", name="ITUANO X SANTOS", sub="SÉRIE B • 28 DE OUTUBRO")
t = at("e o joão paulo machucado") - .15; u = at("quatro anos depois"); sh(s, clip("64_1", 10.5)); sh(t, clip("65_1", 78.2))
ov(s + .1, u - .03, type="A.status", rows=[["BRAZÃO", "SUSPENSO", "x"], ["JOÃO PAULO", "MACHUCADO", "x"]], tf={"s": .86},
   cue={"rowT.0": at("está suspenso"), "rowT.1": at("machucado") - .25})
v = at("ele faz duas defesas"); sh(u, clip("19_1_2", 21.72, .7))
ov(u + .1, v - .03, type="B.mini", head="A ESTREIA VEM", big="4 ANOS", label="DEPOIS DE CHEGAR NO SANTOS")
w = at("por 2 a 0") - .1; sh(v, clip("19_1", 76.95, .9))
x = at("semanas depois"); sh(w, clip("19_1_2", 162.35))
ov(w + .1, x - .03, type="B.scores", title="SÉRIE B • 28/10/2024", rows=[["ITUANO", 0, 2, "SANTOS"]])
y = at("só que depois daquele"); sh(x, clip("19_1_3", 72.9))
ov(x + .1, y - .03, type="A.lower", num="2024", name="CAMPEÃO DA SÉRIE B", sub="E DE VOLTA PARA A ELITE")
z = at("e o diógenes voltou"); a = at("o próximo jogo oficial"); sh(y, clip("36_1", 6.52, .63)); sh(z, clip("37_1", 52.2))
ov(at("o brazão estava de volta"), a - .03, type="A.status", rows=[["BRAZÃO", "DE VOLTA", "ok"], ["DIÓGENES", "BANCO DE RESERVAS", ""]], tf={"s": .85},
   cue={"rowT.0": at("o brazão estava de volta") + .1, "rowT.1": at("banco de reservas", z)})
b = at("e vai começar com uma ambulância"); sh(a, clip("04_1", 26.0))
ov(a + .1, b - .03, type="B.mini", head="PRÓXIMO JOGO OFICIAL:", big="QUASE 1 ANO", label="DEPOIS", tf={"s": .85, "x": 320})
c = at("arena mrv") - .4; sh(b, clip("20_1", 76.45, .84))

# ---------------- CAPÍTULO 4 — SÉRIE A ----------------
chapter(c, 4, "SÉRIE A", "A ESTREIA EM BELO HORIZONTE"); c += 4
d = at("numa dividida"); sh(c, clip("20_1", 166.1))
ov(c + .1, d - .03, type="B.scores", title="BRASILEIRÃO • 14/09/2025", rows=[["ATLÉTICO-MG", 1, 0, "SANTOS"]])
e = d + 3.1; f = at("o diógenes entra no meio"); sh(d, clip("64_1", 23.4))
g = at("essa é a estreia dele"); sh(e, clip("56_1", 53.9, .8, crop=(.07, 0, .925, .855)))
h = at("o santos empata") + .84; sh(g, clip("04_1", 15.45))
ov(g + .1, h - .03, type="A.lower", num="2025", name="ESTREIA NA SÉRIE A", sub="ATLÉTICO-MG X SANTOS")
i = at("aí o juiz dá") + .08; sh(h, clip("20_1_2", 1.65))                                  # pênalti do Tiquinho até a bola na rede
j = at("o atlético vem para cima") + .55; sh(i, clip("05_1", 37.0))
ov(i + .1, j - .03, type="B.mini", head="O JUIZ DÁ", n=16, label="MINUTOS DE ACRÉSCIMO", tf={"s": .85, "x": 320}, cue={"tNum": at("16 minutos")})
k = at("três defesas importantes"); sh(j, clip("56_1", 65.85, .8, crop=(.08, 0, .93, .85)))
l = at("e sabe quem escreve"); sh(k, clip("20_1_2", 36.1, .86))
ov(k, l - .03, type="B.mini", head="O DIÓGENES FEZ", n=3, label="DEFESAS IMPORTANTES", sub="2 NOS ACRÉSCIMOS • FINAL: 1 A 1", tf={"s": .85, "x": 320}, cue={"tSub": at("duas delas")})
m = at("o brazão o cara"); sh(l, clip("05_1", 114.0))
n = m + 3.2; sh(m, clip("64_1", 34.0)); ov(m + .05, n - .03, type="A.lower", name="GABRIEL BRAZÃO", sub="GOLEIRO TITULAR DO SANTOS")
o = at("você é merecedor") - .05; sh(n, clip("20_1_2", 46.4, .92))
p = at("no ano seguinte") + .97; sh(o, clip("04_1", 62.0))
ov(o, p - .03, type="A.frase", label="MENSAGEM DO GABRIEL BRAZÃO:", text="“VOCÊ É MERECEDOR, IRMÃO”", tSize=100, ty=4, tf={"s": .88, "y": 22})
q = at("nasce o miguel") + .1; sh(p, clip("27a", 0.0, .72))
r = at("dois dias depois"); sh(q, clip("10_1", 27.55))
ov(q + .05, r - .03, type="B.mini", head="JANEIRO DE 2026:", big="NASCE O MIGUEL", sub="FILHO DO DIÓGENES COM A MARIA CLARA", tf={"s": .85, "x": 320})
s = at("alguns meses depois") + 1.5; sh(r, clip("31_1", 60.3))
ov(at("completa 25 anos"), s - .03, type="A.age", n=25, sub="DOIS DIAS DEPOIS DO MIGUEL", tf={"s": .85, "x": 1124})
t = at("e em abril"); sh(s, clip("35_1", 14.05, .64))
ov(s + .15, t - .03, type="B.mini", head="CONTRATO RENOVADO POR MAIS", n=2, label="TEMPORADAS", cue={"tNum": at("por mais duas")})
u = at("e quem vai para o gol na copa") - .15; sh(t, clip("64_1", 66.0))
v = at("0 a 0 com o coritiba") - .05; w = at("eram três jogos") + .7; sh(u, clip("31_1", 121.0))
sh(v, clip("34_1", 37.45, .84)); ov(v, w - .03, type="B.scores", title="COPA DO BRASIL • 22/04/2026", rows=[["SANTOS", 0, 0, "CORITIBA"]], tf={"s": .85, "x": 1085})
x = at("em setembro de 2026") - .15; sh(w, clip("04_1", 91.0))
ov(w + .05, x - .03, type="A.status", rows=[["JOGOS NO PROFISSIONAL", "3", ""], ["GOLS SOFRIDOS", "0", "ok"]], tf={"s": .8},
   cue={"rowT.0": w + .15, "rowT.1": at("ninguém tinha feito")})

# ---------------- CAPÍTULO 5 — O TITULAR ----------------
chapter(x, 5, "O TITULAR", "SETEMBRO DE 2026"); x += 4
y = at("mas sim pelo resto"); sh(x, clip("21_1", 40.55, .78))
z = at("o técnico cuca"); sh(y, clip("30c", .1, .98))
ov(at("dessa vez ele não vai"), z - .03, type="B.mini", head="BRAZÃO OPERA O", big="OMBRO", sub="FORA ATÉ O FIM DA TEMPORADA", cue={"tSub": at("mas sim pelo resto")})
a = at("tem o joão paulo", z) - .05; sh(z, clip("66_2", 15.6, crop=(.19, .14, 1, .95))); ov(z + .05, a + 1.1, type="A.lower", name="CUCA", sub="TÉCNICO DO SANTOS")
a = a + 1.17; b = a + 2.72; sh(a, clip("65_1", 93.0))
ov(a + .05, b - .03, type="A.lower", name="JOÃO PAULO", sub="PRINCIPAL OPÇÃO DO CUCA")
c = b + 2.02; d = at("a segunda opção"); sh(b, clip("65_1", 122.8)); sh(c, clip("30b", .75, .72))
e = at("o cuca para a surpresa")
sh(d, card(type="A.vs", title="QUEM VAI PARA O GOL?", ltop="JOÃO PAULO:", rtop="DIÓGENES:", lbig="1ª OPÇÃO", rbig="5 JOGOS", gap=78,
           lsub="GOLEIRO DE CONFIANÇA", rsub="NA CARREIRA", stamp="", tL=.5, cue={"tR": at("é o diógenes", d)}))
f = at("e segundo o jornalista") + .3; sh(e, clip("66_1", 5.3, crop=(.2, .1, 1, .9)))
ov(e + .1, f - .03, type="B.mini", head="A ESCOLHA DO CUCA:", big="DIÓGENES", tf={"s": .85, "x": 320}, cue={"tNum": at("escolhe o diógenes")})
g = at("coragem", f + 4.3); sh(f, clip("31_1", 65.95, .91))
ov(f + .1, g - .03, type="A.frase", label="SEGUNDO O JORNALISTA LUCAS MUSETTI:", text="FOI PELA CORAGEM DE SAIR DO GOL", cue={"t2": at("foi pela coragem")})
h = at("olha o momento"); sh(g, clip("01f4", 0.0))
i = at("qual a probabilidade") - .05; sh(h, clip("31_1", 132.45, .64, crop=(.18, 0, 1, .82)))
j = at("eu acredito que deus"); sh(i, clip("19_1_3", 82.5))
ov(i, j - .03, type="A.frase", label="FALTANDO POUCOS MESES", text="QUAL A PROBABILIDADE DISSO ACONTECER?", cue={"t1": at("poucos meses")})
k = at("e isso me emociona") - .1; sh(j, clip("22_1_2", 115.78, .6)); sh(k, clip("10_1", 22.1))

# ---------------- CAPÍTULO 6 — MORUMBIS ----------------
l = at("o jogo que apresentou") - .1; chapter(l, 6, "MORUMBIS", "SÃO PAULO X SANTOS • 02/10/2026"); l += 4
m = at("o são paulo sai na frente"); sh(l, clip("22_1_2", 119.0))
ov(l + .05, m - .03, type="A.lower", name="6 ANOS SEM VENCER", sub="O SÃO PAULO NO MORUMBIS")
n = m + 2.05; o = at("mas o destaque daquela"); sh(m, clip("22_1_3", 46.6)); sh(n, clip("57_1", 27.3))
p = at("o destaque foi o diógenes") - .05; sh(o, clip("22_1_3", 7.6))
ov(o, p - .03, type="B.scores", title="BRASILEIRÃO • 02/10/2026", rows=[["SÃO PAULO", 1, 2, "SANTOS"]])
q = at("aos 43 do segundo tempo o artur") - .05; r = at("o diógenes faz uma defesa espetacular"); sh(p, clip("22_1_4", 18.68)); sh(q, clip("22_1_4", 15.2)); sh(q + 2.2, clip("49a", .18, .59))
s = at("nos acréscimos o danielzinho"); sh(r, clip("63_1", 167.47, .93, crop=(0, .12, .88, 1))); t = at("esse foi o melhor jogo")
sh(s + .55, clip("49b", 0.0, .65)); u = at("firmando ele"); sh(t, clip("07a", .4))
v = at("naquele jogo ele fez"); sh(u, clip("28a", 0.0)); w = at("e ele foi o maior responsável")
sh(v, clip("07b", 1.0)); ov(v + .1, w - .03, type="B.mini", head="NAQUELE JOGO, ELE FEZ", n=8, label="DEFESAS", tf={"s": .85, "x": 320}, cue={"tNum": at("oito defesas")})
x = at("na entrevista após o jogo"); sh(w, clip("22_1", 156.95, .88))
y = at("ele não começou falando"); sh(x, clip("08_1", 57.0)); z = at("começou pela maria clara"); sh(y, clip("07a", 2.95, .84))
a = at("e ainda disse que ela"); sh(z, clip("08_1", 27.6))
ov(z + .1, a - .03, type="A.frase", label="DIÓGENES, NA ENTREVISTA:", text="“PRIMEIRO QUERO DEDICAR ESSA VITÓRIA PARA MINHA MULHER”")
b = at("ele ainda lembra"); sh(a, clip("10_1", 35.05)); c = at("ele diz que substituir"); sh(b, clip("64_1", 89.0))
d = at("dali pra frente"); sh(c, clip("08_1", 46.55))
ov(c, d - .03, type="A.frase", label="DIÓGENES, SOBRE O BRAZÃO:", text="“SUBSTITUIR UM GOLEIRO DO CALIBRE DO BRAZÃO É DIFÍCIL”")
e = at("contra o fluminense o santos acaba"); sh(d, clip("63_1", 3.9, .92, crop=(.12, .12, 1, 1))); sh(d + 2.25, clip("30a", .02, .54)); f = at("2 a 1 para o santos", e) - .05
sh(e, clip("23_2", 70.0, .54)); ov(e + .1, f - .03, type="B.mini", head="JEJUM NO MARACANÃ:", n=8, label="ANOS SEM VENCER", cue={"tNum": at("oito anos no maracanã")})
g = at("clássico contra o palmeiras") + .15; sh(f, clip("59_1", 26.3)); ov(f, g - .03, type="B.scores", title="BRASILEIRÃO • 18/10/2026", rows=[["FLUMINENSE", 1, 2, "SANTOS"]])
h = at("flaco lópez dentro") - .05; sh(g, clip("09a", 2.05, .84))
i = at("cabeçada do murilo") - .05; j = at("no fim do jogo", i) - .05; k = at("o reserva que esperou") - .28
sh(h, clip("47a", .65, .9)); sh(i, clip("63_1", 56.05, crop=(.12, .12, 1, 1))); sh(j, clip("47c", .4, .9))
ov(h, i - .03, type="A.lower", name="FLACO LÓPEZ", sub="DEFESA DO DIÓGENES", tf={"s": .8, "x": -20})
ov(i, j - .03, type="A.lower", name="MURILO", sub="DEFESA DO DIÓGENES", tf={"s": .8, "x": -20})
ov(j, k - .03, type="A.lower", name="VITOR ROQUE", sub="DEFESA DO DIÓGENES", tf={"s": .8, "x": -20})
l = at("agora é o dono") - .1; m = at("e na última rodada") + .6; sh(k, clip("34_1", 33.5, .43, crop=(.18, 0, 1, .82))); sh(l, clip("30b", 3.7, .63))
ov(l + .05, m - .03, type="B.mini", head="O RESERVA AGORA É", big="O DONO", label="DO GOL DO SANTOS", tf={"s": .85, "x": 320})

# ---------------- CAPÍTULO 7 — UMA MÃO SÓ ----------------
chapter(m, 7, "UMA MÃO SÓ", "SANTOS X BOTAFOGO • 02/12/2026"); m += 4
n = at("vila belmiro contra o botafogo") + .9; sh(m, clip("48d", 1.2)); o = at("o santos volta para a libertadores") - .35
sh(n, clip("24_1", 147.25)); p = at("o cebolinha faz"); sh(o, clip("61_1", 24.5))
ov(o + .3, p - .03, type="B.mini", head="LONGE DA LIBERTADORES HÁ", n=5, label="ANOS", cue={"tNum": at("cinco anos", o)})
q = at("o botafogo tenta reagir") - .08; sh(p, clip("24_2", 12.9)); ov(p + .05, q - .03, type="A.lower", name="CEBOLINHA", sub="3 GOLS EM MENOS DE 30 MINUTOS")
r = at("o alex telles") + .05; s = at("o tiquinho cabeceia") - .05; t = at("no segundo tempo o vitinho") - .32
sh(q, clip("48e", 0.0, .93)); sh(r, clip("62_1", 47.95, .98, crop=(0, .12, .88, 1))); sh(s, clip("62_1", 77.05, .75, crop=(0, .12, .88, 1)))
u = at("ele bate e o diógenes") - 1.5; w = at("o jogo termina 4 a 0") - .05; v = w - .737
sh(t, clip("24_2", 107.75, .72)); sh(u, clip("48c", 3.05, .55)); sh(v, clip("24_2_2", 15.11, .87))
x = at("naquele dia o diógenes saiu"); ov(w, x - .03, type="B.scores", title="BRASILEIRÃO • 02/12/2026", rows=[["SANTOS", 4, 0, "BOTAFOGO"]], tf={"s": .85, "x": 1085, "y": -640})
y = at("contrato renovado") - .1; z = at("algo que ele esperou"); sh(x, clip("09_1", 5.3, crop=(0, .1, 1, .68))); sh(y, clip("35_1", 12.2, .52))
ov(at("sem levar nenhum gol naquele"), z - .03, type="A.status", rows=[["GOLS SOFRIDOS NO JOGO", "0", "ok"], ["CONTRATO", "RENOVADO", "ok"], ["NO TIME", "TITULAR", "ok"]], tf={"s": .8, "x": 1207},
   cue={"rowT.0": at("sem levar nenhum gol naquele") + .2, "rowT.1": at("contrato renovado"), "rowT.2": at("e firmado no time")})
a = at("aquele foi o último jogo") - .2; sh(z, clip("04_1", 98.0)); b = at("no papel a carreira"); sh(a, clip("23_2", 53.9))
c = at("17 jogos oficiais"); d = at("quem olha só o número") + .5; e = at("só que esse número"); sh(b, clip("17_1", 80.45, .53, crop=(.14, 0, 1, .86))); sh(c, clip("28a", 2.3, .84))
ov(c, d - .03, type="B.mini", head="NO PROFISSIONAL, FORAM", n=17, label="JOGOS OFICIAIS", tf={"s": .85, "x": 320})
f = at("agora eu quero falar") - .15; sh(d, clip("42_1", 30.2, .72, crop=(.18, 0, 1, .82))); sh(e, card(type="A.sentence", lines=["ESSE NÚMERO NÃO CONTA", "OS ANOS DE ESPERA", "E TRABALHO", "POR CADA UM DELES"], box=2,
   cue={"lineT.0": e + .1, "lineT.1": at("os anos de espera"), "lineT.2": at("e trabalho", e), "lineT.3": at("por cada um deles")}))
# ftirmao = foto do irmão enviada pelo Rafa: parada, sem zoom nem efeito
sh(f, clip("16_1_4", 81.4)); g = at("o irmão do diógenes"); sh(g, clip("ftirmao", 0, crop=(0, 0, 1, 1))); h = at("eu não sei se ele vai"); sh(h, clip("17_1", 165.3))
i = at("eu quero pedir para que você"); sh(i, clip("01_1", 9.45, .53)); j = at("é difícil entender") + 1.1
ov(at("não desista dos seus sonhos"), j - .03, type="A.frase", label="PARA O ISAAC:", text="NÃO DESISTA DOS SEUS SONHOS", tSize=100, ty=4)
sh(j, clip("04_1", 47.95, .9)); k = at("mas eu tenho certeza"); sh(k, clip("16_1_2", 157.5, .7)); l = at("e se a dor deixou"); sh(l, clip("19_1_3", 88.6))
m = at("o choro pode durar") - .2; sh(m, clip("10_1", 39.85)); n = at("então é isso") - .1
ov(m + .05, n - .03, type="A.frase", label="SALMOS 30:5", text="“O CHORO PODE DURAR UMA NOITE, MAS A ALEGRIA VEM AO AMANHECER”", tSize=84, ly=24)
sh(n, clip("27b", 1.15, .45))

# Música (31/12/2026): só estas duas, a pedido do Rafa, quase inteiras; cada parte começa a faixa do início e a troca cai na virada de capítulo
_cap = [t for t, x in S if x["k"] == "card" and x["p"].get("type") == "B.title"]    # inícios dos capítulos 1 a 7
_G, _B = ("mus/good_gig.wav", 131.0), ("mus/bright_tones.wav", 115.0)                # Joel Cummins - Good Gig In the Clouds; Syntropy - Bright Tones
MUSICA = dict(volume=0.195, faixas=dict(good1=_G, bright1=_B, good2=_G, bright2=_B, good3=_G),
              partes=[(0, "good1"), (_cap[1], "bright1"), (_cap[3], "good2"), (_cap[5], "bright2"), (_cap[6], "good3")])

# trechos 16:9 tirados de vídeos verticais (reframe.py): a câmera lenta é calculada em 720p e ampliada depois
NATIVO_720 = {"07a", "07b", "09a", "09b", "28a", "30a", "30b", "30c", "47a", "47b", "47c", "47d", "48a", "48b", "48c", "48d", "48e", "49a", "49b"}
