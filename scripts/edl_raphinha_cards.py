"""Cards (motion graphics) do vídeo do Raphinha — proposta 1, para o Rafa aprovar antes da edição (dezembro de 2026).

Sincronizados com audio/raphinha_narracao.mp3 (1,12x, 8:20) pela transcrição por palavra (transcripts/raphinha_final_words.json):
at("frase") = início da primeira palavra. Cada card começa junto com a fala do que ele mostra.
FULL: cards em tela cheia (t0, t1, params), só capítulos, comparações, a frase que resume o caso e o CTA.
OVER: sobreposições transparentes por cima do vídeo do jogador.
Quando os cortes chegarem, isto entra no scripts/edl_raphinha.py (as cenas de vídeo começam e terminam nos mesmos tempos).
Prévia das imagens: python3 scripts/stills_cards.py scripts/edl_raphinha_cards.py deliverables/raphinha_cards
"""
import json, re, unicodedata, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_words = [w for s in json.load(open(os.path.join(ROOT, "transcripts/raphinha_final_words.json"))) for w in s["words"]]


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


FULL, OVER = [], []
def full(t0, t1, **p): FULL.append(dict(t0=t0, t1=t1, p=p))
def ov(t0, t1, **p):
    if p.get("type") == "A.lower": p.setdefault("y", 870)  # nome mais baixo (pedido do Rafa neste vídeo; padrão do cards.html continua 800)
    OVER.append(dict(t0=t0, t1=t1, p=dict(p, overlay=True)))
def chapter(t0, t1, n, name, sub, size=280): full(t0, t1, type="B.title", num=f"CAPÍTULO {n}", name=name, sub=sub, nameSize=size)


# ---------------- ABERTURA ----------------
ov(0.0, at("o cristiano ronaldo"), type="B.mini", head="O NÚMERO MAIS DIFÍCIL DA ESPANHA:", n=50, label="GOLS")
ov(at("o cristiano ronaldo"), at("suarez"), type="A.lower", name="CRISTIANO RONALDO", sub="48 GOLS EM 2014/15, O MELHOR ANO DELE")
ov(at("suarez"), at("na espanha ninguem"), type="B.checklist", fill=True,
   rows=[["SUÁREZ", "NÃO PASSOU DE 40", False], ["BENZEMA", "NÃO PASSOU DE 40", False],
         ["LEWANDOWSKI", "NÃO PASSOU DE 40", False], ["MBAPPÉ", "NÃO PASSOU DE 40", False]],
   cue={"rowT.0": at("suarez"), "rowT.1": at("benzema"), "rowT.2": at("lewandowski"), "rowT.3": at("mbappe")})
ov(at("na espanha ninguem"), at("so que nesse momento"), type="A.frase", label="NA ESPANHA, NÃO É RECORDE:", text="É O IMPOSSÍVEL",
   cue={"t2": at("chamam de impossivel")})
ov(at("e nao e um centroavante"), at("daqui a poucos dias"), type="B.checklist",
   rows=[["CENTROAVANTE", "NÃO É", False], ["HÁ 2 ANOS", "À VENDA", False]],
   cue={"rowT.0": at("e nao e um centroavante"), "rowT.1": at("ha dois anos")})
ov(at("daqui a poucos dias"), at("o nome dele e"), type="A.age", n=30, sub="DAQUI A POUCOS DIAS")
ov(at("o nome dele e"), at("hoje a gente vai"), type="A.lower", name="RAPHINHA", sub="CAPITÃO DO BARCELONA")
ov(at("21 gols em 15 jogos"), at("responder uma pergunta"), type="B.mini", head="CAMPEONATO ESPANHOL", n=21, label="GOLS EM 15 JOGOS")
ov(at("responder uma pergunta"), at("e no caminho"), type="A.frase", label="A PERGUNTA:", text="ELE PODE QUEBRAR O RECORDE DO MESSI?",
   cue={"t2": at("o rafinha pode quebrar")})
ov(at("e no caminho"), at("pra entender o tamanho"), type="B.checklist",
   rows=[["UM NÚMERO ESQUECIDO", "DO CR7", ""], ["UMA COINCIDÊNCIA", "COM O MOURINHO", ""]],
   cue={"rowT.0": at("um numero esquecido"), "rowT.1": at("uma coincidencia com")})

# ---------------- CAPÍTULO 1 — O MURO ----------------
chapter(at("pra entender o tamanho"), at("e a ultima temporada"), 1, "O MURO", "MESSI, 2011/12")
ov(at("e a ultima temporada"), at("o messi tem 24"), type="A.lower", name="PEP GUARDIOLA", sub="ÚLTIMA TEMPORADA NO BARCELONA")
ov(at("o messi tem 24"), at("de falta") - .2, type="A.age", n=24, sub="LIONEL MESSI • FALSO 9")
ov(at("de falta") - .2, at("pra voce ter uma ideia"), type="B.checklist",
   rows=[["DE FALTA", "GOL", True], ["DE COBERTURA", "GOL", True], ["DE PÊNALTI", "GOL", True], ["DRIBLANDO", "GOL", True]],
   cue={"rowT.0": at("de falta"), "rowT.1": at("de cobertura"), "rowT.2": at("de penalti"), "rowT.3": at("driblando")})
ov(at("durante mais de 60"), at("ele nao quebrou"), type="A.status",
   rows=[["RECORDE POR 60 ANOS", "38 GOLS", ""], ["CRISTIANO, 2010/11", "40 GOLS", ""], ["MESSI, 2011/12", "50 GOLS", "ok"]],
   cue={"rowT.0": at("foi de 38"), "rowT.1": at("tinha chegado a 40"), "rowT.2": at("terminou com 50")})
ov(at("uma media de"), at("ele nao quebrou") + 1.6, type="B.mini", head="EM 37 JOGOS:", n="1,35", label="GOL POR PARTIDA")
ov(at("foram 73"), at("o messi comecou devagar"), type="A.status", rows=[["NA TEMPORADA", "73 GOLS", ""]], cue={"rowT.0": at("foram 73")})
ov(at("depois de 11 rodadas"), at("guarda esse numero"), type="B.mini", head="MESSI DEPOIS DE 11 RODADAS:", n=12, label="GOLS",
   sub="O RECORDE VEIO NA RETA FINAL")
ov(at("guarda esse numero"), at("agora o homem"), type="A.frase", label="GUARDA ESSE NÚMERO:", text="50 GOLS", cue={"t2": at("50", at("guarda esse numero"))})

# ---------------- CAPÍTULO 2 — O JOGADOR QUE NINGUÉM QUERIA ----------------
chapter(at("dois anos atras"), at("o barcelona precisava"), 2, "O JOGADOR", "QUE NINGUÉM QUERIA", 260)
ov(at("listas de venda"), at("chegou a achar"), type="B.checklist",
   rows=[["LISTA DE VENDA", "", False], ["TORCIDA DIVIDIDA", "", False]],
   cue={"rowT.0": at("listas de venda"), "rowT.1": at("a propria torcida")})
ov(at("chegou a achar"), at("hansi flick"), type="A.frase", label="RAPHINHA CONTOU:", text="“ACHEI QUE A HISTÓRIA NO BARÇA TINHA ACABADO”")
ov(at("hansi flick"), at("ligar pro rafinha"), type="A.lower", name="HANSI FLICK", sub="TÉCNICO DO BARCELONA DESDE 2024")
ov(at("pedir pra ele ficar"), at("o jogador da lista"), type="B.mini", head="O PEDIDO DO FLICK:", big="FICA")
ov(at("o jogador da lista"), at("naquela primeira temporada") + 1.0, type="A.status",
   rows=[["2024", "À VENDA", "x"], ["2024/25", "O MELHOR DO TIME", "ok"]],
   cue={"rowT.0": at("o jogador da lista"), "rowT.1": at("virou o melhor")})
ov(at("19 participacoes"), at("so que o que esta") + 1.0, type="B.mini", head="CHAMPIONS 2024/25", n=19, label="PARTICIPAÇÕES EM GOL",
   sub="EM 11 JOGOS • IGUALOU O MESSI")
ov(at("o lewandowski e o ferran"), at("tentou o julian"), type="B.checklist", fill=True,
   rows=[["LEWANDOWSKI", "FOI EMBORA", False], ["FERRAN TORRES", "FOI EMBORA", False]],
   cue={"rowT.0": at("o lewandowski e o ferran"), "rowT.1": at("ferran torres")})
ov(at("tentou o julian"), at("no ultimo dia"), type="A.lower", name="JULIÁN ÁLVAREZ", sub="O ATLÉTICO NÃO VENDEU")
ov(at("no ultimo dia"), at("mas o flick ja"), type="A.lower", name="GABRIEL JESUS", sub="CONTRATADO NO ÚLTIMO DIA DE MERCADO")
ov(at("o rafinha foi para o meio"), at("parecia"), type="B.checklist",
   rows=[["POSIÇÃO", "CAMISA 9", True], ["BRAÇADEIRA", "CAPITÃO", True]],
   cue={"rowT.0": at("o rafinha foi para o meio"), "rowT.1": at("ganhou a bracadeira")})
ov(at("o primeiro capitao"), at("parecia") + 1.4, type="B.mini", head="O PRIMEIRO CAPITÃO", big="BRASILEIRO", label="DA HISTÓRIA DO BARÇA")
ov(at("ate o diretor"), at("porque o dado") + 1.0, type="A.frase", label="DECO, DIRETOR ESPORTIVO DO BARÇA:", text="“NEM NÓS ESPERÁVAMOS ESSE NÍVEL”",
   cue={"t2": at("nem eles esperavam")})
ov(at("neste seculo"), at("e guarda o nome"), type="B.mini", head="MAIS DE 19 GOLS NESTE SÉCULO:", n=1, label="JOGADOR",
   sub="NOS 15 PRIMEIROS JOGOS DO ESPANHOL")
ov(at("porque ele e a chave"), at("mas como um ponta"), type="A.lower", name="CRISTIANO RONALDO", sub="A CHAVE DAS CONTAS")

# ---------------- CAPÍTULO 3 — O SEGREDO ----------------
chapter(at("mas como um ponta"), at("o segredo e que"), 3, "O SEGREDO", "O 9 QUE NÃO JOGA COMO 9")
ov(at("ele comeca longe"), at("e do lado direito"), type="A.frase", label="COMO ELE JOGA:",
   parts=["COMEÇA LONGE,", "PRESSIONA", "E APARECE NA ÁREA"], text="COMEÇA LONGE, PRESSIONA E APARECE NA ÁREA",
   cue={"t2": at("ele comeca longe"), "partT.0": at("ele comeca longe"), "partT.1": at("pressiona"), "partT.2": at("e aparece na area")})
ov(at("e do lado direito"), at("segundo um levantamento"), type="A.lower", name="LAMINE YAMAL", sub="PUXA DOIS, TRÊS MARCADORES")
ov(at("56 participacoes"), at("olha o que aconteceu"), type="B.mini", head="RAPHINHA + LAMINE", n=56, label="PARTICIPAÇÕES EM GOL",
   sub="NENHUMA DUPLA DAS 5 GRANDES LIGAS TEM MAIS")
ov(at("barcelona 5x1"), at("um de cabeca"), type="B.scores", title="CAMPEONATO ESPANHOL • 29/11/2026",
   rows=[["DEPORTIVO", 1, 5, "BARCELONA"]], rowT=[.1])
ov(at("um de cabeca"), at("o chamado hat"), type="A.status",
   rows=[["1º GOL", "DE CABEÇA", "ok"], ["2º GOL", "PERNA DIREITA", "ok"], ["3º GOL", "PERNA ESQUERDA", "ok"]],
   cue={"rowT.0": at("um de cabeca"), "rowT.1": at("um de perna direita"), "rowT.2": at("de perna esquerda")})
ov(at("o chamado hat"), at("camp nou") + 1.0, type="B.mini", head="O CHAMADO", big="HAT-TRICK", label="PERFEITO")
ov(at("barcelona contra atletico"), at("o lamine passa"), type="B.scores", title="CAMPEONATO ESPANHOL • 02/12/2026",
   rows=[["BARCELONA", "", "", "ATLÉTICO"]], rowT=[.1])
ov(at("koke derruba"), at("o estadio fica") + .3, type="A.lower", name="KOKE", sub="CAPITÃO DO ATLÉTICO")
ov(at("o barcelona vence por"), at("so que no segundo"), type="B.scores", title="CAMPEONATO ESPANHOL • 02/12/2026",
   rows=[["BARCELONA", 2, 1, "ATLÉTICO"]], rowT=[.1])
ov(at("abre 6 pontos"), at("so que no segundo") + 1.6, type="B.mini", head="NA LIDERANÇA", big="+6 PONTOS", label="DE VANTAGEM")
ov(at("o lamine sai mancando"), at("entao vamos fazer"), type="A.status", rows=[["LAMINE YAMAL", "LESÃO NA COXA", "x"]],
   cue={"rowT.0": at("o lamine sai mancando")})

# ---------------- CAPÍTULO 4 — AS CONTAS ----------------
chapter(at("entao vamos fazer"), at("entao vamos fazer") + 4.0, 4, "AS CONTAS", "RODADA POR RODADA")
ov(at("entao vamos fazer") + 4.0, at("e aproveita"), type="A.status",
   rows=[["GOLS", "21", ""], ["JOGOS DO BARÇA", "16", ""], ["FALTAM", "22 RODADAS", ""]],
   cue={"rowT.0": at("entao vamos fazer") + 4.0, "rowT.1": at("entao vamos fazer") + 4.3, "rowT.2": at("faltam 22")})
ov(at("e aproveita"), at("se ele mantiver"), type="A.frase", label="COMENTA AÍ:", text="QUANTOS GOLS O RAPHINHA TEM AGORA?",
   cue={"t2": at("quantos gols")})
ov(at("termina o campeonato"), at("e e aqui que"), type="B.mini", head="SE MANTIVER O RITMO:", n=50, label="GOLS",
   sub="IGUALA O MESSI, MAS NÃO PASSA")
full(at("na temporada em que fez"), at("ou seja ta na frente"), type="A.vs", title="DEPOIS DE 15 JOGOS",
     ltop="CRISTIANO 2014/15", lbig="25 GOLS", lsub="TERMINOU COM 48", rtop="RAPHINHA HOJE", rbig="21 GOLS", rsub="EM 16 JOGOS DO BARÇA",
     stamp="NÃO CHEGOU", stampSide="l", stampMark="x", cue={"tR": at("4 a mais"), "tStamp": at("nao chegou")})
ov(at("para igualar o recorde"), at("isso da"), type="B.checklist",
   rows=[["PARA IGUALAR", "29 GOLS", ""], ["PARA PASSAR", "30 GOLS", ""]],
   cue={"rowT.0": at("precisa de 29"), "rowT.1": at("precisa de 30")})
full(at("isso da"), at("traduzindo"), type="A.vs", title="GOLS POR PARTIDA", ltop="O RAPHINHA PRECISA", lbig="1,36",
     lsub="NOS 22 JOGOS QUE FALTAM", rtop="MESSI EM 2011/12", rbig="1,35", rsub="A MÉDIA DO RECORDE", stamp="",
     cue={"tR": at("praticamente a media")})
ov(at("traduzindo"), at("e ele tem tres"), type="A.frase", label="TRADUZINDO:", text="VAI TER QUE SER O MESSI",
   cue={"t2": at("vai ter que jogar")})
ov(at("o primeiro e o lamine"), at("agora o rafinha vai"), type="B.mini", head="INIMIGO Nº 1:", big="SEM LAMINE")
ov(at("o segundo e o calendario"), at("o flick vai precisar"), type="B.mini", head="INIMIGO Nº 2:", big="CALENDÁRIO",
   sub="CHAMPIONS • COPA DO REI • SUPERCOPA", subCenter=True)
ov(at("e agora tem o gabriel"), at("cada jogo fora") + .5, type="A.lower", name="GABRIEL JESUS", sub="A OPÇÃO NO BANCO")
ov(at("o terceiro e o proprio"), at("entao e impossivel"), type="B.mini", head="INIMIGO Nº 3:", big="O PRÓPRIO MESSI")
ov(at("entao e impossivel"), at("pela primeira vez"), type="A.frase", label="ENTÃO É IMPOSSÍVEL?", text="NÃO.",
   cue={"t2": at("nao", at("entao e impossivel"))})
ov(at("pela primeira vez"), at("o rafinha ja fez"), type="B.mini", head="PELA PRIMEIRA VEZ EM 14 ANOS", big="AS CONTAS", label="FECHAM")
ov(at("o rafinha ja fez"), at("mais um ou dois") + 1.0, type="A.status", rows=[["HAT-TRICKS", "3", ""]], cue={"rowT.0": at("tres hat")})

# ---------------- CAPÍTULO 5 — A COINCIDÊNCIA ----------------
chapter(at("mas eu falei que"), at("no ano dos 50"), 5, "O ROTEIRO", "A COINCIDÊNCIA COM O MOURINHO")  # sem acento no LED (o Ê em pontos ficava estranho)
ov(at("foi o real madrid"), at("o real madrid do jose"), type="B.mini", head="ESPANHOL 2011/12", big="REAL MADRID", label="CAMPEÃO",
   sub="100 PONTOS • 121 GOLS")
ov(at("o real madrid do jose"), at("o maior artilheiro", 400), type="A.lower", name="JOSÉ MOURINHO", sub="TÉCNICO DO REAL MADRID EM 2011/12")
full(at("o maior artilheiro", 400), at("agora olha onde"), type="B.vs", title="ESPANHOL 2011/12", l="ARTILHEIRO: MESSI", r="CAMPEÃO: REAL MADRID",
     ln=50, rn=100, ls="GOLS", rs="PONTOS", banner="O ARTILHEIRO NÃO FOI CAMPEÃO", cue={"tBanner": at("nao ganhou o campeonato")})
ov(at("14 anos depois o mourinho"), at("na primeira passagem"), type="A.lower", name="JOSÉ MOURINHO", sub="DE VOLTA AO REAL MADRID")
ov(at("na primeira passagem"), at("na volta o primeiro"), type="B.scores", title="1º CLÁSSICO DO MOURINHO • NOVEMBRO DE 2010",
   rows=[["BARCELONA", 5, 0, "REAL MADRID"]], rowT=[.1])
ov(at("na volta o primeiro"), at("e do outro lado"), type="B.scores", title="1º CLÁSSICO DA VOLTA • CAMP NOU, 2026",
   rows=[["BARCELONA", 1, 2, "REAL MADRID"]], rowT=[.1])
ov(at("8 pontos"), at("e ai a pergunta") + 1.4, type="A.status", rows=[["VANTAGEM", "8 PONTOS", "ok"]], cue={"rowT.0": at("8 pontos")})
ov(at("tem quem diga que recorde"), at("e tem quem diga que 45"), type="A.frase", label="TEM QUEM DIGA:", text="O RECORDE É O QUE FICA PRA HISTÓRIA",
   cue={"t2": at("recorde e o que fica")})
full(at("e tem quem diga que 45"), at("talvez o rafinha pare"), type="B.vs", title="O QUE VALE MAIS?", l="COM TÍTULO", r="SEM NADA",
     ln=45, rn=50, ls="GOLS", rs="GOLS",
     banner="FOI O QUE FALTOU PRO MESSI", cue={"tBanner": at("porque foi exatamente")})
ov(at("talvez o rafinha pare"), at("mas se esses gols"), type="A.status",
   rows=[["TALVEZ", "45 GOLS", ""], ["TALVEZ", "48 GOLS", ""], ["CRISTIANO, 2014/15", "48 GOLS", ""]],
   cue={"rowT.0": at("pare nos 45"), "rowT.1": at("talvez nos 48"), "rowT.2": at("igual ao cristiano")})

# ---------------- A FRASE QUE RESUME O CASO E O FIM ----------------
full(at("mas se esses gols"), at("e pra voce"), type="A.sentence", title="A FRASE QUE RESUME O CASO", box=1, split=2,
     lines=["“SE ESSES GOLS", "VIRAREM TÍTULO,", "ELE VAI TER CONSEGUIDO", "O QUE AQUELE MESSI", "NÃO CONSEGUIU.”"],
     cue={"tTitle": at("mas se esses gols"), "lineT.0": at("se esses gols"), "lineT.1": at("virarem titulo"),
          "lineT.2": at("ele vai ter conseguido"), "lineT.3": at("que aquele messi"), "lineT.4": at("nao conseguiu", at("que aquele messi"))})
full(at("e pra voce"), at("deixa seu like"), type="B.cta", q1="E PRA VOCÊ?", q2="O RAPHINHA CHEGA NOS 50 GOLS?", opts=["CHEGA", "PARA"],
     ticker="COMENTA AÍ: CHEGA OU PARA   •   ", cue={"tPulse": at("comenta aqui"), "tTicker": at("comenta aqui")})
ov(at("deixa seu like"), at("e se voce ta"), type="A.subscribe", cue={"tLike": at("like"), "tSub": at("se inscreve"), "tBell": at("sininho")})
ov(at("deixa seu hype"), at("entao e isso"), type="A.hype", text="DEIXA SEU HYPE", tPress=1.2)
