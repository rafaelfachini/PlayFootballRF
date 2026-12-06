"""Roteiro de cenas (EDL) do vídeo do Raphinha, sincronizado com audio/raphinha_narracao.mp3 (1,12x, 8:20) — versão 1 (dezembro de 2026).

Segue o modelo aprovado do Garnacho e do Musiala (MODELO_EDICAO.md). Cada cena começa numa palavra da narração (at("frase") =
início da primeira palavra, pelo Whisper com tempo por palavra: transcripts/raphinha_final_words.json) e vai até o começo da
cena seguinte. As janelas de cada corte foram conferidas nas folhas de contato (build/folhas_raphinha/notas.md, resumo em
deliverables/raphinha_lista_cortes_youtube.md, "Conferência dos cortes baixados").

Os cards são os 76 aprovados (scripts/edl_raphinha_cards.py, importados daqui sem mudar nada): os de tela cheia viram cenas
card() e as sobreposições vão para OVER. Os tempos de arquivo dos cortes estão em footage/raphinha (FOOTAGE).
"""
import json, re, unicodedata, os, importlib.util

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


AUDIO = "audio/raphinha_narracao.mp3"
FOOTAGE = "footage/raphinha"
PLAYER = ("Raphinha", "raphinha/raphinha")
# única pausa longa da narração: antes do "Gol." do pênalti contra o Atlético (batida grave, a imagem segue em câmera lenta)
PAUSES = [at("e o capitao", end=True)]
GRADE = []

# recortes contra logo/placar/texto (x0, y0, x1, y1; mesma proporção nos dois eixos = sem distorção)
_TR, _TL, _BR, _BL = (0, .12, .88, 1), (.12, .12, 1, 1), (0, 0, .88, .88), (.12, 0, 1, .88)
_C, _C2, _TOP = (.1, .1, .9, .9), (.12, .12, .88, .88), (.06, .12, .94, 1)   # _TOP: placar sup.esq. + logo sup.dir. da TV
WATERMARK_CROP = {
    "01_1a": _TL, "01_1b": _TL, "02_1a": _C, "02_1b": _C, "03_1": _TR, "04_1": _TR, "05_1a": _TR, "05_1b": _TR, "06_1a": _TR,
    "07_1": _C, "11_1": _TR, "12_1a": _TR, "12_1b": _TR, "13_1": _TR, "14_1": _TR, "16_1": _TL, "20_1a": _TR, "20_1b": _TR,
    "22_1": _BL, "23_1a": (.06, .06, .94, .94), "23_1b": (.06, .06, .94, .94), "24_1": _TOP, "25_1": _TL, "26_1": _TOP,
    "29_1": _TOP, "30_1": _BR, "31_1": _C2, "33_1": _TOP, "33_3": _TOP, "34_1": _C, "35_1a": _TL, "35_1b": _TL, "36_1": _TL,
    "37_1": _TR, "37_2": _TR, "39_1": (.15, 0, .85, .7), "40_1": _TR, "42_1": _TOP, "43_1": _TR, "44_1": _TR, "46_1": _TR,
    "51_1": _TL, "52_1a": _TR, "53_1": _TR, "54_1": _TR, "55_1": _TR, "56_1a": _C2, "56_1e": _C2, "57_1": _TL, "58_1": _TL,
    "59_1": _TL, "60_1": _TR, "61_1": _TL, "62_1": _TR, "63_1a": _TR}
# trechos proibidos (vinhetas, botões de inscrever, tarjas de nome, placares grandes, telas pretas)
EXCLUDE = {
    "01_1a": [(0, 8.6)], "01_1b": [(72.5, 90), (94.5, 98.5)], "02_1a": [(0, 8.6), (10, 12.2), (33.5, 36), (96, 999)],
    "03_1": [(0, 7.2), (106, 122), (127, 999)], "04_1": [(0, 17.2), (57.5, 62.5), (139.5, 999)], "05_1a": [(0, 16.2), (21, 24)],
    "05_1b": [(36.5, 43.5), (59.5, 999)], "06_1a": [(0, 16.2)], "11_1": [(17, 25), (203, 999)], "12_1a": [(6.5, 13.5)],
    "12_1b": [(141, 999)], "20_1b": [(117, 999)], "23_1a": [(13, 20)], "24_1": [(0, 4.2), (128, 129.4), (187, 999)],
    "25_1": [(2.4, 4.2), (16.4, 18.6)], "26_1": [(0, 4.2), (116, 120.5), (184, 999)], "28_1": [(89, 93.5)],
    "29_1": [(0, 4.2), (184, 999)], "31_1": [(7, 8.6)], "33_1": [(18, 20.6)], "33_3": [(6, 8.6)], "34_1": [(10.5, 99)],
    "35_1a": [(0, 7.8)], "39_1": [(0, 3.2)], "40_1": [(26.5, 30)], "43_1": [(0, 15.5), (150, 999)], "47_1a": [(0, 9.4)],
    "50_1": [(0, 2.6), (12, 15)], "51_1": [(0, 1.3), (56.3, 999)], "52_1a": [(0, 16.2), (20, 24.3), (52, 54.2)],
    "54_1": [(0, 5.3)], "55_1": [(0, 4.5), (6, 17.5), (102, 999)], "57_1": [(0, 9.2)], "58_1": [(3, 6)], "59_1": [(16.5, 18.3)]}
SCENE_IGNORE = {}

# fonte (vídeo do YouTube) de cada corte, lida do manifest; risco: red = transmissão (máx. 3 s), yellow = scenepack/lances
# (máx. 4 s e 2 usos por fonte), green = torcedor/drone, interview = entrevistas, coletivas, bastidores e freeclips de closes
_man = json.load(open(os.path.join(ROOT, "footage/raphinha/manifest.json")))
SOURCE = {f"{m['n']:02d}_{m['k']}{m.get('part') or ''}": m["id"] for m in _man}
_RED = ["16_1", "22_1", "33_1", "48_1a", "50_1", "56_1a", "59_1", "60_1", "61_1", "63_1a"]
_YELLOW = ["24_1", "26_1", "29_1", "30_1", "31_1"]   # 24/26/29: resumos do canal oficial do Barça (TV, recorte do placar e do logo)
_GREEN = ["28_1", "66_1", "67_1", "68_1"]
TIER = {s: "interview" for s in SOURCE.values()}
for c in _RED: TIER[SOURCE[c]] = "red"
for c in _YELLOW: TIER[SOURCE[c]] = "yellow"
for c in _GREEN: TIER[SOURCE[c]] = "green"
# lances-chave do vídeo: o hat-trick em La Coruña (4 trechos curtos), o pênalti contra o Atlético e o recorde do Messi
SOURCE_MAX = {SOURCE["24_1"]: 4, SOURCE["26_1"]: 3, SOURCE["56_1a"]: 3}
INTERVIEW = set()
SUPPORT = {"66_1", "67_1", "68_1"}
SUPPORT_LONG_OK = set()
NOT_PLAYER = {"35_1a", "35_1b", "36_1", "37_1", "37_2", "39_1", "40_1", "41_1", "41_2", "42_1", "43_1", "44_1", "46_1", "47_1a",
              "47_1b", "48_1a", "50_1", "51_1", "52_1a", "53_1", "54_1", "55_1", "56_1a", "56_1e", "57_1", "58_1", "59_1", "60_1",
              "61_1", "62_1", "63_1a"}


def clip(cut, ss, slow=1.0, **o): return dict(k="clip", cut=cut, ss=ss, slow=slow, **o)
def img(f, fx=.5, fy=.5, z0=1.0, z1=1.12, **o): return dict(k="img", f=f, fx=fx, fy=fy, z0=z0, z1=z1, **o)
def card(**p): return dict(k="card", p=p)
def split(*panels): return dict(k="split", panels=[dict(cut=c, ss=s, t=t, **(o[0] if o else {})) for c, s, t, *o in panels])


S = []    # (início, cena)
def sh(t, x): S.append((t, x))

# os cards aprovados (sem mudar nada): tela cheia vira cena; sobreposições vão direto
_spec = importlib.util.spec_from_file_location("cards_raphinha", os.path.join(ROOT, "scripts/edl_raphinha_cards.py"))
_cards = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_cards)
OVER = _cards.OVER
for c in _cards.FULL: sh(c["t0"], card(**c["p"]))

# ---------------- ABERTURA ----------------
sh(0.0, clip("03_1", 8.6))                                                   # já começa com ele em campo: ajoelhado, sorrindo, braçadeira
sh(at("esse e o numero"), clip("02_1a", 15.0))                               # comemorando, grito
sh(at("o cristiano ronaldo"), clip("47_1a", 9.7))                            # Cristiano em close (2014/15, Fly Emirates)
sh(at("chegou a 48"), clip("48_1a", 119.3))                                  # Cristiano de braços erguidos (2014/15)
sh(at("suarez"), split(("50_1", 18.6, at("suarez")), ("51_1", 1.6, at("benzema")), ("41_1", 4.8, at("lewandowski")),
                       ("52_1a", 54.4, at("mbappe"))))                       # um painel por nome, entrando com a fala
sh(at("na espanha ninguem"), clip("01_1a", 40.0))                            # close olhando para cima
sh(at("chamam de impossivel"), clip("05_1a", 89.6))                          # close sério, camisa escura
sh(at("so que nesse momento"), clip("02_1a", 21.8))                          # conduzindo a bola
sh(at("do que o messi foi"), clip("57_1", 9.4))                              # Messi em 2012 (close)
sh(at("e nao e um centroavante"), clip("01_1a", 60.5))                       # close sério, camisa preta
sh(at("daqui a poucos dias"), clip("02_1b", 49.3))                           # apontando, sorrindo
sh(at("e ate 3 meses"), clip("05_1b", 45.6))                                 # de costas, RAPHINHA 11
sh(at("o nome dele e"), clip("01_1b", 63.5))                                 # close com a braçadeira
sh(at("21 gols em 15 jogos"), clip("30_1", 7.6))                             # close com a braçadeira (Sevilha)
sh(at("hoje a gente vai"), clip("11_1", 26.5))                               # treino, de perto
sh(at("pra responder"), clip("14_1", 30.0, iv=True))                         # entrevista no estádio (boné branco)
sh(at("e no caminho"), clip("20_1a", 21.3))                                  # chegando de óculos ao vestiário
sh(at("um numero esquecido"), clip("47_1b", 0.3))                            # Cristiano de costas, camisa 7
sh(at("com o mourinho"), clip("53_1", 0.5))                                  # Mourinho em close
sh(at("que parece roteiro"), clip("07_1", 52.8))                             # close sorrindo

# ---------------- CAPÍTULO 1 — O MURO ----------------
sh(at("e a ultima temporada"), clip("60_1", 10.8))                           # Guardiola na despedida, 2012
sh(at("o messi tem 24"), clip("58_1", 6.2))                                  # Messi em close (camisa preta)
sh(at("faz gol de falta"), clip("56_1a", 3.2))                               # gols do Messi em 2011/12 (🔴)
sh(at("de penalti"), clip("58_1", 15.3))                                     # Messi driblando o goleiro
sh(at("tem jogo de 3"), clip("57_1", 30.4))                                  # Messi sorrindo, apontando
sh(at("pra voce ter uma ideia"), img("raphinha/zarra_01.jpg", .5, .42, 1.06, 1.18))   # Zarra, o dono dos 38 gols (1950/51)
sh(at("o recorde do campeonato"), img("raphinha/hugo_sanchez1988_01.jpg", .45, .4, 1.04, 1.16))   # Hugo Sánchez, 38 em 1989/90
sh(at("um ano antes"), clip("47_1a", 45.3))                                  # Cristiano comemorando (2010/11)
sh(at("e todo mundo achou"), clip("47_1b", 34.4))                            # Cristiano em campo (bwin)
sh(at("o messi terminou"), clip("59_1", 48.4))                               # Messi abraça o Guardiola depois do 50º gol (🔴)
sh(at("em 37 jogos"), clip("58_1", 37.9))                                    # Messi de perfil
sh(at("ele nao quebrou"), clip("57_1", 36.4))                                # Messi de perfil, sem placar
sh(at("e contando todas"), clip("59_1", 4.9))                                # Messi comemorando com o Tello (🔴)
sh(at("foram 73"), clip("58_1", 28.9))                                       # Messi em close
sh(at("mas tem um detalhe"), clip("01_1a", 64.8))                            # Raphinha em close
sh(at("e ele e importante"), clip("07_1", 42.3))                             # close sério, camisa preta
sh(at("o messi comecou") - .1, clip("58_1", 0.4))                            # Messi perfilado (2011)
sh(at("depois de 11 rodadas"), clip("58_1", 33.3))                           # Messi driblando (dezembro de 2011)
sh(at("o recorde nao foi"), clip("56_1e", 10.0))                             # gols da reta final (🔴)
sh(at("foi construido na reta"), clip("57_1", 40.9))                         # Messi de perfil
sh(at("guarda esse numero") - .1, clip("59_1", 12.1))                        # Messi correndo (🔴)
sh(at("e guarda o jeito"), clip("02_1b", 14.6))                              # Raphinha em close com a braçadeira
sh(at("agora o homem"), clip("31_1", 4.6))                                   # Raphinha correndo (Sevilha 4K)
sh(at("quase nem tava"), clip("16_1", 11.0))                                 # era Xavi, sério (🔴)

# ---------------- CAPÍTULO 2 — O JOGADOR QUE NINGUÉM QUERIA ----------------
sh(at("o barcelona precisava"), clip("12_1a", 16.4))                         # apresentação em 2022, segurando a camisa
sh(at("e o nome dele aparecia"), clip("16_1", 14.5))                         # sério, substituído (🔴)
sh(at("a propria torcida"), clip("66_1", 10.0))                              # Camp Nou lotado (torcedor, apoio)
sh(at("o rafinha contou"), clip("14_1", 95.0, iv=True))                      # ele mesmo, na entrevista
sh(at("ate que chegou"), clip("37_2", 0.4))                                  # Flick com a bola e a camisa, na apresentação
sh(at("e a primeira coisa"), clip("37_1", 3.2))                              # Flick em entrevista
sh(at("pedir pra ele ficar"), clip("02_1b", 94.3))                           # Flick abraça o Raphinha
sh(at("o resto voce"), clip("20_1b", 8.2))                                   # comemorando atrás da rede (PSG, 2024/25)
sh(at("virou o melhor"), clip("03_1", 30.4))                                 # Flick abraça o Raphinha em campo
sh(at("naquela primeira temporada"), clip("20_1b", 104.5))                   # troféu de melhor em campo (Champions)
sh(at("ele igualou"), clip("22_1", 0.4))                                     # comemorando na Champions (🔴)
sh(at("19 participacoes"), clip("20_1b", 63.0))                              # de costas, 11, com a torcida
sh(at("so que o que esta"), clip("23_1b", 10.8))                             # a roda do time, RAPHINHA 11 (Champions 2026/27)
sh(at("o lewandowski e o ferran"), split(("41_2", 12.4, at("o lewandowski e o ferran")), ("42_1", 149.0, at("ferran torres"))))
sh(at("o barcelona ficou"), clip("05_1a", 28.1))                             # Raphinha de costas, 11
sh(at("tentou o julian"), clip("43_1", 27.5))                                # Julián Álvarez no Atlético
sh(at("no ultimo dia"), clip("44_1", 2.0))                                   # Gabriel Jesus na apresentação
sh(at("mas o flick ja"), clip("39_1", 4.0))                                  # Flick na coletiva
sh(at("ele olhou"), clip("11_1", 71.0))                                      # Raphinha no treino
sh(at("o rafinha foi para o meio"), clip("03_1", 101.2))                     # de costas, a caminho do ataque
sh(at("e ganhou a bracadeira"), clip("03_1", 63.5))                          # close com a braçadeira
sh(at("o primeiro capitao"), clip("23_1a", 32.2))                            # de costas com a braçadeira
sh(at("parecia"), clip("12_1b", 113.3))                                      # com o Lamine, de braçadeira
sh(at("ate o diretor"), clip("46_1", 2.0))                                   # Deco em entrevista
sh(at("neste seculo"), clip("31_1", 36.2))                                   # Raphinha e Lamine (Sevilha 4K)
sh(at("de um campeonato espanhol"), clip("33_3", 19.6))                      # close comemorando (🔴)
sh(at("e guarda o nome"), clip("01_1b", 40.3))                               # close de perfil
sh(at("porque ele e a chave"), clip("47_1b", 11.1))                          # Cristiano sorrindo

# ---------------- CAPÍTULO 3 — O SEGREDO ----------------
sh(at("o segredo e que"), clip("23_1a", 91.2))                               # drible, câmera nele
sh(at("ele nao fica parado"), clip("28_1", 0.4))                             # jogada vista da beira do campo (torcedor)
sh(at("ele comeca longe"), clip("03_1", 13.9, .85))                          # drible
sh(at("e aparece na area"), clip("33_1", 0.4, .9))                           # aparece na pequena área e finaliza (🔴)
sh(at("e do lado direito"), clip("35_1a", 14.0))                             # Lamine passando por três
sh(at("puxando dois"), clip("36_1", 3.4))                                    # Lamine driblando
sh(at("espaco que sobra"), clip("31_1", 19.6))                               # Raphinha sorrindo
sh(at("segundo um levantamento"), img("raphinha/print_ge_dupla.png", .5, .4, 1.0, 1.1))   # a matéria do ge
sh(at("em gol na temporada"), clip("34_1", 6.1))                             # Lamine e Raphinha batem as mãos e se abraçam
sh(at("nenhuma dupla"), clip("30_1", 54.2))                                  # os dois abraçados (Sevilha)
sh(at("olha o que"), clip("68_1", 18.0))                                     # Riazor de drone (apoio)
sh(at("barcelona 5x1"), clip("25_1", 4.6))                                   # abraçado pelos companheiros
sh(at("e o rafinha faz"), clip("24_1", 153.6))                               # o gol de perna direita
sh(at("um de cabeca"), clip("24_1", 129.5))                                  # o gol de cabeça
sh(at("e o ultimo"), clip("24_1", 175.9))                                    # o passe do Lamine e o gol de perna esquerda
sh(at("o chamado hat"), clip("24_1", 181.0))                                 # comemorando com o Lamine
sh(at("tres dias depois"), clip("67_1", 1.0))                                # o Camp Nou (torcedor, apoio)
sh(at("contra atletico"), clip("01_1a", 36.1))                               # no túnel, cumprimentando
sh(at("os dois brigando"), clip("05_1a", 45.0))                              # com Lamine e Pedri antes do jogo
sh(at("o lamine passa"), clip("26_1", 29.6, .95))                            # o Lamine passa por dois e é derrubado
sh(at("o estadio fica"), clip("66_1", 30.0))                                 # o estádio (torcedor, apoio)
sh(at("quem pega a bola", 276), clip("26_1", 43.0))                          # a cobrança: a bola entra no "Gol."
sh(at("gol", 279), clip("26_1", 39.0))                                       # comemorando, apontando
sh(at("e abre 6 pontos"), clip("02_1a", 75.6))                               # comemorando, apontando
sh(at("so que no segundo"), clip("35_1b", 29.7))                             # Lamine agachado, cabisbaixo
sh(at("e aquela cena"), clip("35_1b", 51.2))                                 # Lamine sentado na escada do túnel

# ---------------- CAPÍTULO 4 — AS CONTAS ----------------
sh(at("entao vamos fazer") + 4.0, clip("12_1a", 3.6))                        # close com a braçadeira no túnel
sh(at("e aproveita"), clip("01_1b", 0.4))                                    # close sorrindo
sh(at("quantos gols"), clip("02_1b", 86.1))                                  # deitado no gramado, rindo
sh(at("se ele mantiver"), clip("23_1b", 90.0))                               # punho erguido
sh(at("termina o campeonato"), clip("29_1", 145.0))                          # close (Sevilha)
sh(at("igual ao recorde do messi"), clip("58_1", 39.4))                      # Messi sorrindo
sh(at("e e aqui que"), clip("47_1a", 69.6))                                  # Cristiano com o Di María
sh(at("ou seja ta na frente"), clip("03_1", 68.6))                           # Raphinha em close
sh(at("o proprio messi comecou"), clip("58_1", 12.4))                        # Messi com o Xavi
sh(at("para igualar o recorde"), clip("30_1", 24.2))                         # gol (Sevilha)
sh(at("nos 22 jogos"), clip("23_1a", 36.7))                                  # close de touca
sh(at("para passar"), clip("29_1", 64.7))                                    # close de capitão (Sevilha)
sh(at("traduzindo"), clip("07_1", 30.0))                                     # com a braçadeira, camisa preta
sh(at("o rafinha vai ter que jogar"), clip("01_1a", 82.9))                   # comemoração de camisa roxa
sh(at("e ele tem tres") - .3, clip("07_1", 4.9))                             # close, mão no rosto
sh(at("o primeiro e o lamine"), clip("35_1b", 10.1))                         # Lamine com as mãos na cabeça
sh(at("mas ele so volta"), clip("35_1b", 62.9))                              # Lamine com a mão no rosto
sh(at("em la coruna ele"), clip("34_1", 6.1, .8))                            # Lamine e Raphinha
sh(at("agora o rafinha vai"), clip("05_1b", 25.1))                           # sozinho, de costas
sh(at("o segundo e o calendario"), clip("23_1b", 8.7))                       # no túnel da Champions
sh(at("copa do rei"), clip("02_1a", 51.9))                                   # descendo do ônibus na Supercopa
sh(at("o flick vai precisar"), clip("39_1", 15.0))                           # Flick na coletiva
sh(at("e agora tem o gabriel"), clip("23_1b", 92.1))                         # placa de substituição: G. JESUS 9
sh(at("cada jogo fora"), clip("02_1b", 51.1))                                # agachado no banco
sh(at("o terceiro e o proprio"), clip("57_1", 13.0))                         # Messi em close
sh(at("na reta final", 380), clip("56_1e", 30.0))                            # Messi na reta final de 2011/12 (🔴)
sh(at("entao e impossivel"), clip("25_1", 19.6))                             # close olhando para cima
sh(at("pela primeira vez"), clip("20_1b", 75.9))                             # aplaudindo a torcida
sh(at("nessa altura"), clip("03_1", 60.4))                                   # braços cruzados, comemorando
sh(at("o rafinha ja fez"), clip("29_1", 120.0))                              # um dos gols do hat-trick em Sevilha
sh(at("mais um ou dois"), clip("28_1", 52.0))                                # o 100º gol, abraçado (torcedor)
sh(at("e o numero impossivel"), clip("02_1a", 30.1))                         # de costas, camisa 11

# ---------------- CAPÍTULO 5 — O ROTEIRO ----------------
sh(at("no ano dos 50"), clip("57_1", 41.0))                                  # Messi de perfil
sh(at("quem foi campeao espanhol"), clip("62_1", 23.5))                      # Casillas com a taça, 2012
sh(at("o real madrid dos 100"), clip("62_1", 64.1))                          # elenco do Real: CAMPEONES
sh(at("o real madrid do jose"), clip("62_1", 226.0))                         # Mourinho com o microfone, 2012
sh(at("agora olha onde"), clip("01_1b", 19.1))                               # Raphinha olhando o estádio
sh(at("14 anos depois o mourinho"), clip("53_1", 7.0))                       # Mourinho em close
sh(at("voltou pro banco"), clip("54_1", 16.0))                               # Mourinho no CT do Real
sh(at("na primeira passagem"), clip("63_1a", 6.6))                           # mosaico do Camp Nou, 2010 (🔴)
sh(at("o primeiro classico terminou"), clip("63_1a", 47.3))                  # Xavi comemorando (🔴)
sh(at("na volta o primeiro"), clip("52_1a", 64.4, .9))                       # o Real comemorando
sh(at("e do outro lado"), clip("20_1a", 47.6))                               # Raphinha no aquecimento
sh(at("correndo atras dos 50"), clip("02_1b", 71.8))                         # correndo
sh(at("a diferenca e que"), clip("12_1b", 45.6))                             # de costas, com o Lamine
sh(at("quem ta na frente"), clip("01_1a", 100.8))                            # de costas com o Lamine
sh(at("8 pontos"), clip("53_1", 3.0))                                        # Mourinho
sh(at("e ai a pergunta"), clip("13_1", 9.3, iv=True))                        # Raphinha de perfil, entrevista
sh(at("daqui a 50 anos"), clip("67_1", 57.0))                                # Camp Nou (torcedor, apoio)
sh(at("mas todo mundo vai"), clip("57_1", 14.5))                             # Messi em close
sh(at("talvez o rafinha pare"), clip("07_1", 21.4))                          # comemorando com a torcida
sh(at("talvez nos 48"), clip("47_1b", 52.3))                                 # Cristiano (2014/15)

# ---------------- O FIM ----------------
sh(at("deixa seu like"), clip("01_1b", 48.8))                                # chegada de fone
sh(at("se inscreve"), clip("05_1b", 6.6))                                    # olhando para cima
sh(at("e se voce ta"), clip("02_1b", 33.0))                                  # aplaudindo
sh(at("deixa seu hype"), clip("02_1a", 79.9))                                # close com a braçadeira
sh(at("entao e isso"), clip("07_1", 9.4))                                    # comemorando (a imagem some no último segundo)
