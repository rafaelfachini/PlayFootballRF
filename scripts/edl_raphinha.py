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
# trilha (scripts/trilha_musica.py): as três faixas que o Rafa mandou, na sequência, trocando na abertura dos capítulos;
# a Like That (182 s) não cobre os caps. 3 e 4 inteiros: no "Então é impossível? Não." volta a primeira de onde parou
# (as três somam 7:32 e o vídeo tem 8:20). fim_util = antes do fade/silêncio final do arquivo
MUSICA = dict(faixas={"beat": ("audio/musica/beat_your_competition.mp3", 170.5),
                      "duty": ("audio/musica/duty_calls.mp3", 99.0),
                      "like": ("audio/musica/like_that.mp3", 182.0)},
              partes=[(0, "beat"), (at("dois anos atras"), "duty"), (at("mas como um ponta") + 1.5, "like"),
                      (at("nao", 388.5), "beat")])

# recortes contra logo/placar/texto (x0, y0, x1, y1; mesma proporção nos dois eixos = sem distorção)
_TR, _TL, _BR, _BL = (0, .12, .88, 1), (.12, .12, 1, 1), (0, 0, .88, .88), (.12, 0, 1, .88)
_C, _C2, _TOP = (.1, .1, .9, .9), (.12, .12, .88, .88), (.06, .12, .94, 1)   # _TOP: placar sup.esq. + logo sup.dir. da TV
_TV = (.17, .19, .87, .89)   # resumos de TV da LaLiga: placar sup.esq., LALIGA/escudo sup.dir. e hashtag inf.dir.
WATERMARK_CROP = {
    "01_1a": _TL, "01_1b": _TL, "02_1a": _C, "02_1b": _C, "03_1": _TR, "04_1": _TR, "05_1a": _TR, "05_1b": _TR, "06_1a": _TR,
    "07_1": _C, "11_1": _TR, "12_1a": _TR, "12_1b": _TR, "13_1": _TR, "14_1": _TR, "16_1": (.08, .28, .8, 1), "20_1a": _TR, "20_1b": _TR,
    "22_1": _BL, "23_1a": (.06, .06, .94, .94), "23_1b": (.06, .06, .94, .94), "24_1": _TV, "25_1": _TL, "26_1": _TV,
    "29_1": _TV, "30_1": _BR, "31_1": (.17, .18, .86, .87), "33_1": _TV, "33_3": (.17, .18, .93, .94), "34_1": (.15, .17, .85, .87), "35_1a": _TL, "35_1b": _TL, "36_1": _TL,
    "37_1": _TR, "37_2": _TR, "39_1": (.15, 0, .85, .7), "40_1": _TR, "42_1": _TOP, "43_1": _TR, "44_1": _TR, "46_1": _TR,
    "52_1a": _TR, "53_1": _TR, "54_1": _TR, "55_1": _TR, "56_1a": _C2, "56_1e": _C2, "57_1": _TL, "58_1": _TL,
    "59_1": _TL, "60_1": _TR, "61_1": _TL, "62_1": (0, .13, 1, .94),  # 62_1: logos da TV no alto (já sem as tarjas pretas do cropdetect)
    "63_1a": _TR}
# trechos proibidos (vinhetas, botões de inscrever, tarjas de nome, placares grandes, telas pretas)
EXCLUDE = {
    "62_1": [(63.0, 63.58), (65.47, 67.05)],   # CAMPEONES limpo só em 63,6-65,45 (antes: corte; depois: fusão)
    "01_1a": [(0, 8.6)], "01_1b": [(72.5, 90), (94.5, 98.5)], "02_1a": [(0, 8.6), (10, 12.2), (33.5, 36), (96, 999)],
    "03_1": [(0, 7.2), (106, 121.45), (127, 999)], "04_1": [(0, 17.2), (57.5, 62.5), (139.5, 999)], "05_1a": [(0, 16.2), (21, 24)],
    "05_1b": [(36.5, 43.5), (59.5, 999)], "06_1a": [(0, 16.2)], "11_1": [(17, 25), (203, 999)], "12_1a": [(6.5, 13.5)],
    "12_1b": [(141, 999)], "20_1b": [(117, 999)], "23_1a": [(13, 20)], "24_1": [(0, 4.2), (128, 129.85), (131.85, 137.7), (187, 999)],
    "25_1": [(2.4, 4.2), (16.4, 18.6)], "26_1": [(0, 4.2), (116, 120.5), (184, 999)], "28_1": [(89, 93.5)],
    "29_1": [(0, 4.2), (184, 999)], "33_1": [(18, 20.6)], "33_3": [(6, 8.6)], "34_1": [(10.5, 99)],
    "35_1a": [(0, 7.8)], "39_1": [(0, 3.2)], "40_1": [(26.5, 30)], "43_1": [(0, 15.5), (150, 999)], "47_1a": [(0, 8.7)],
    "50_1": [(0, 2.6), (12, 15), (21.84, 99)], "51_1": [(0, 1.3), (56.3, 999)], "52_1a": [(0, 16.2), (20, 24.3), (52, 54.2)],
    "54_1": [(0, 5.3)], "55_1": [(0, 4.5), (6, 17.5), (102, 999)], "57_1": [(0, 9.2)], "58_1": [(3, 6), (22.3, 27.45), (30.2, 32.75), (35.8, 36.6)], "59_1": [(16.5, 18.3)],
    # cortes que a detecção não pega (conferidos quadro a quadro) e trechos sem o jogador
    "23_1b": [(11.2, 11.45), (91.0, 91.45)], "36_1": [(5.9, 6.1)], "31_1": [(7, 8.6), (14.6, 14.95), (21.0, 21.6)]}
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
              "47_1b", "48_1a", "50_1", "51_1", "52_1a", "52_1b", "53_1", "54_1", "55_1", "56_1a", "56_1e", "57_1", "58_1", "59_1", "60_1",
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
# janelas escolhidas dentro dos trechos sem corte (detecção de cena em build/scenes_cache.json + conferência quadro a quadro)
sh(0.0, clip("03_1", 8.6))                                                   # já começa com ele em campo: ajoelhado, sorrindo, braçadeira
sh(at("esse e o numero"), clip("02_1a", 47.2, .95))                         # comemorando com o Cubarsí
sh(at("o cristiano ronaldo"), clip("47_1a", 8.75))                             # Cristiano em close (2014/15, Fly Emirates), velocidade normal
sh(at("chegou a 48"), clip("47_1b", 50.59))                                  # Cristiano (2014/15, Fly Emirates)
sh(at("suarez"), split(("50_1", 19.44, at("suarez"), dict(slow=.33, interp=True, cx=.6)), ("51_1", 1.6, at("benzema"), dict(cx=.55)),
                       ("41_1", 4.8, at("lewandowski")), ("52_1b", 3.48, at("mbappe"), dict(cx=.55, slow=.96))))   # um painel por nome, entrando com a fala
sh(at("na espanha ninguem"), clip("01_1a", 40.2))                            # close olhando para cima
sh(at("recorde", 17), clip("05_1a", 89.6))                                   # close sério, camisa escura
sh(at("so que nesse momento"), clip("02_1a", 22.12))                          # conduzindo a bola
sh(at("rapido", 22), clip("57_1", 11.0))                                     # Messi em 2012 (close)
sh(at("e nao e um centroavante"), clip("01_1a", 59.57, .83))                  # close sério, camisa preta
sh(at("daqui a poucos dias"), clip("02_1b", 48.08, .7, interp=True))         # apontando, sorrindo
sh(at("e ate 3 meses"), clip("05_1b", 45.45, .76, interp=True))               # de costas, RAPHINHA 11
sh(at("o nome dele e"), clip("01_1b", 63.5))                                 # close com a braçadeira
sh(at("21 gols em 15 jogos"), clip("30_1", 7.45, .72, interp=True))                             # close com a braçadeira (Sevilha)
sh(at("hoje a gente vai"), clip("03_1", 48.2))                                # de colete, no aquecimento
sh(at("pra responder"), clip("14_1", 30.0, iv=True))                         # entrevista no estádio (boné branco)
sh(at("e no caminho"), clip("05_1a", 69.3))                                   # no túnel com os companheiros
sh(at("um numero esquecido"), clip("47_1a", 62.1))                           # Cristiano com o troféu do Mundial (2014)
sh(55.9, clip("53_1", 0.5))                                                  # Mourinho em close ("coincidência com o Mourinho")

# ---------------- CAPÍTULO 1 — O MURO ----------------
sh(at("e a ultima temporada"), clip("60_1", 10.8))                           # Guardiola na despedida, 2012
sh(at("o messi tem 24"), clip("58_1", 10.97, .97))                            # Messi sorrindo (Mundial de Clubes 2011)
sh(at("faz gol de falta"), clip("56_1a", 3.2))                               # gols do Messi em 2011/12 (🔴)
sh(at("de penalti"), clip("58_1", 14.5))                                     # Messi driblando o goleiro
sh(at("tem jogo de 3"), clip("57_1", 17.95))                                 # Messi passando pela defesa (Zaragoza)
sh(at("pra voce ter uma ideia"), img("raphinha/zarra_01.jpg", .45, .19, 1.06, 1.18))   # Zarra, o dono dos 38 gols (1950/51)
sh(at("o recorde do campeonato"), img("raphinha/hugo_sanchez1988_01.jpg", .52, .46, 1.04, 1.16))   # Hugo Sánchez, 38 em 1989/90
sh(at("um ano antes"), clip("47_1a", 45.9))                                  # Cristiano comemorando (2010/11)
sh(at("e todo mundo achou"), clip("47_1b", 34.4))                            # Cristiano em campo (bwin)
sh(at("o messi terminou"), clip("59_1", 49.8))                               # Messi abraça o Guardiola depois do 50º gol (🔴)
sh(at("em 37 jogos"), img("raphinha/messi2012_01.jpg", .5, .4, 1.04, 1.16))  # Messi em 2012 (foto)
sh(at("ele nao quebrou"), clip("58_1", 8.16, .68, interp=True))              # Messi em close (câmera lenta)
sh(at("e contando todas"), clip("59_1", 4.9))                                # Messi comemorando com o Tello (🔴)
sh(at("foram 73"), clip("58_1", 27.46, .97))                                       # Messi em close
sh(at("mas tem um detalhe"), clip("01_1a", 63.3, .95))                       # Raphinha em close
sh(at("o messi comecou") - .1, clip("58_1", 0.4))                            # Messi perfilado (2011)
sh(at("depois de 11 rodadas"), clip("58_1", 32.8, .9))                       # Messi driblando (dezembro de 2011)
sh(at("o recorde nao foi"), clip("56_1e", 6.3))                              # gols do Messi (🔴)
sh(115.9, clip("58_1", 17.35))                                               # Messi em close ("foi construído na reta final")
sh(at("guarda esse numero") - .1, clip("57_1", 29.42, .97))                        # Messi sorrindo, apontando
sh(at("e guarda o jeito"), clip("02_1b", 13.2, .94))                              # Raphinha em close com a braçadeira
sh(at("agora o homem"), clip("05_1a", 47.5))                                 # Raphinha driblando o goleiro
sh(at("quase nem tava"), clip("16_1", 11.0, crop=(.15, 0, .72, .57)))                                 # era Xavi, sério (🔴)

# ---------------- CAPÍTULO 2 — O JOGADOR QUE NINGUÉM QUERIA ----------------
sh(at("o barcelona precisava"), clip("01_1b", 13.0))                          # ajoelhado, com a braçadeira
sh(at("e o nome dele aparecia"), clip("16_1", 15.0))                         # sério, substituído (🔴)
sh(at("a propria torcida"), clip("66_1", 10.0))                              # Camp Nou lotado (torcedor, apoio)
sh(at("o rafinha contou"), clip("14_1", 95.0, iv=True))                      # ele mesmo, na entrevista
sh(at("ate que chegou"), clip("37_2", 2.77))                                 # Flick com a bola e a camisa, na apresentação
sh(at("e a primeira coisa"), clip("37_1", 10.0))                             # Flick cumprimentando os jogadores no CT
sh(at("ligar", 149), clip("38_1", 136.15, .97))                              # Flick abraça o Raphinha no banco
sh(152.3, clip("12_1a", 70.1))                                               # comemorando ("o resto você já conhece")
sh(155.0, clip("20_1b", 104.6))                                              # troféu de melhor em campo ("virou o melhor do time")
sh(at("ele igualou"), clip("22_1", 0.4))                                     # comemorando na Champions (🔴)
sh(at("19 participacoes"), clip("20_1b", 63.0))                              # de costas, 11, com a torcida
sh(at("so que o que esta"), clip("12_1b", 22.5))                             # aplaudindo o Camp Nou
sh(at("o lewandowski e o ferran"), split(("41_2", 12.4, at("o lewandowski e o ferran")), ("42_1", 149.0, at("ferran torres"))))
sh(at("o barcelona ficou"), clip("05_1a", 28.1))                             # Raphinha de costas, 11
sh(at("tentou o julian"), clip("43_1", 26.5, .95))                           # Julián Álvarez no Atlético
sh(at("no ultimo dia"), clip("44_1", 2.0))                                   # Gabriel Jesus na apresentação
sh(at("mas o flick ja"), clip("39_1", 4.0))                                  # Flick na coletiva
sh(at("ele olhou"), clip("37_1", 15.5))                                      # Flick com o elenco no CT
sh(at("de camisa 9", 185), clip("22_1", 61.3, .74, interp=True))                               # de costas, 11, comemorando (🔴)
sh(at("e ganhou a bracadeira"), clip("03_1", 63.5))                          # close com a braçadeira
sh(191.9, clip("12_1b", 111.6, .93))                                         # com o Lamine, de braçadeira ("primeiro capitão brasileiro")
sh(at("ate o diretor"), clip("46_1", 2.0))                                   # Deco em entrevista
sh(198.0, clip("01_1b", 40.3))                                               # close de perfil ("porque o dado é esse")
sh(at("neste seculo"), clip("31_1", 36.2))                                   # Raphinha e Lamine (Sevilha 4K)
sh(at("mais de 19"), clip("33_3", 19.79))                                    # close comemorando (🔴)
sh(at("de um campeonato espanhol"), clip("01_1b", 69.47))                    # close com fundo amarelo
sh(at("porque ele e a chave"), clip("47_1b", 20.1))                          # Cristiano sorrindo com o troféu
sh(at("cristiano ronaldo", 210), clip("47_1b", 23.7))                       # Cristiano (bwin), no nome dele

# ---------------- CAPÍTULO 3 — O SEGREDO ----------------
sh(at("o segredo e que"), clip("23_1a", 92.2))                               # drible, câmera nele
sh(at("ele nao fica parado"), clip("28_1", 0.4))                             # jogada vista da beira do campo (torcedor)
sh(at("ele comeca longe"), clip("03_1", 11.57, .8))                          # drible
sh(at("e aparece na area"), clip("33_1", 0.4, .9))                           # aparece na pequena área e finaliza (🔴)
sh(at("e do lado direito"), clip("35_1a", 19.05))                            # Lamine em close
sh(232.5, clip("36_1", 4.05, .78, interp=True))                              # Lamine driblando ("puxando dois, três marcadores")
sh(at("espaco que sobra") - .26, clip("31_1", 12.0))                         # Raphinha livre na área, gol (Sevilha 4K)
sh(at("segundo um levantamento"), img("raphinha/print_ge_dupla.png", .5, .4, 1.0, 1.1))   # a matéria do ge
sh(at("56", 239), clip("34_1", 6.1))                                         # Lamine e Raphinha batem as mãos e se abraçam
sh(at("nenhuma dupla"), clip("30_1", 54.2))                                  # os dois abraçados (Sevilha)
sh(at("olha o que"), clip("68_1", 18.0))                                     # Riazor de drone (apoio)
sh(at("barcelona 5x1"), clip("25_1", 4.3))                                   # abraçado pelos companheiros
sh(at("e o rafinha faz"), clip("24_1", 153.6))                               # o gol de perna direita
sh(at("um de cabeca"), clip("24_1", 129.9, .8))                                  # o gol de cabeça
sh(at("e o ultimo"), clip("24_1", 175.75))                                   # o passe do Lamine e o gol de perna esquerda
sh(at("lamine", 260), clip("24_1", 181.0, .78))                                   # comemorando com o Lamine
sh(at("tres dias depois"), clip("67_1", 1.0))                                # o Camp Nou (torcedor, apoio)
sh(at("contra atletico"), clip("05_1a", 44.17, .85))                         # com Lamine e Pedri antes do jogo
sh(at("o lamine passa"), clip("26_1", 29.75))                                # o Lamine passa por dois e é derrubado
sh(at("penalti", 273), clip("03_1", 121.6))                                   # close de costas, concentrado (como antes de cobrar)
sh(at("quem pega a bola", 276), clip("26_1", 43.07))                         # a cobrança: a bola entra no "Gol."
sh(at("gol", 279), clip("26_1", 39.0))                                       # comemorando, apontando
sh(at("e abre 6 pontos"), clip("02_1a", 74.2))                               # comemorando, apontando
sh(at("so que no segundo"), clip("35_1b", 29.7))                             # Lamine agachado, cabisbaixo
sh(at("e aquela cena"), clip("35_1b", 51.2))                                 # Lamine sentado na escada do túnel

# ---------------- CAPÍTULO 4 — AS CONTAS ----------------
sh(at("21", 292), clip("02_1b", 39.0))                       # aquecimento
sh(at("e aproveita"), clip("01_1b", 43.2))                                   # no túnel, de agasalho
sh(at("quantos gols"), clip("02_1b", 86.58, .96))                            # deitado no gramado, rindo
sh(at("se ele mantiver"), clip("02_1b", 43.8))                               # punho erguido
sh(at("termina o campeonato"), clip("12_1b", 125.46, .97))                         # Raphinha (12_1b)
sh(308.66, clip("57_1", 15.37))                                              # Messi em close ("igual ao recorde do Messi")
sh(at("e e aqui que"), clip("47_1a", 69.6))                                  # Cristiano com o Di María
sh(at("ou seja ta na frente"), clip("14_1", 260.0, iv=True))                 # Raphinha na entrevista
sh(at("o proprio messi comecou"), clip("57_1", 22.85, .93))                  # Messi se levantando depois da falta
sh(at("para igualar o recorde"), clip("20_1b", 46.0))                        # comemorando
sh(at("29", 335), clip("05_1a", 74.1))                                       # close de colete
sh(at("para passar"), clip("29_1", 64.7))                                    # close de capitão (Sevilha)
sh(at("traduzindo"), clip("03_1", 59.5))                                     # braços cruzados, comemorando
sh(at("o rafinha vai ter que jogar"), clip("01_1a", 80.9))                   # comemoração de camisa roxa
sh(at("e ele tem tres") - .3, clip("04_1", 133.4))                           # comemorando com a braçadeira
sh(at("o primeiro e o lamine"), clip("35_1b", 10.0))                         # Lamine com as mãos na cabeça
sh(at("foi leve"), clip("35_1b", 62.0))                                      # Lamine com a mão no rosto
sh(at("em la coruna ele"), clip("35_1b", 76.4))                              # Lamine e Raphinha comemorando juntos
sh(at("agora o rafinha vai"), clip("05_1b", 24.7, .97))                      # sozinho, de costas
sh(at("o segundo e o calendario"), clip("01_1b", 59.1))                      # no túnel da Champions
sh(369.3, clip("02_1a", 51.8))                                               # descendo do ônibus na Supercopa
sh(at("o flick vai precisar"), clip("39_1", 15.0))                           # Flick na coletiva
sh(at("e agora tem o gabriel"), clip("23_1b", 91.47, .64, interp=True))       # placa de substituição: G. JESUS 9
sh(at("cada jogo fora"), clip("02_1b", 50.4))                                # agachado no banco
sh(at("o terceiro e o proprio"), clip("57_1", 11.0))                         # Messi em close
sh(at("na reta final", 380), clip("56_1e", 29.1))                            # Messi na reta final de 2011/12 (🔴)
sh(at("o messi acelerou") , clip("58_1", 6.05, .84))                         # Messi em close
sh(at("nao", 388.5), clip("06_1a", 76.0, crop=(0, .17, .83, 1)))              # close sério (zoom esconde o bloco pixelado no alto à esquerda)
sh(at("pela primeira vez"), clip("20_1b", 75.9))                             # aplaudindo a torcida
sh(at("nessa altura"), clip("03_1", 91.07, .98))                                  # comemorando
sh(at("o rafinha ja fez"), clip("29_1", 117.75))                              # um dos gols do hat-trick em Sevilha
sh(at("mais um ou dois"), clip("28_1", 52.42, .85))                                # o 100º gol, abraçado (torcedor)
sh(at("e o numero impossivel"), clip("02_1a", 30.15))                        # de costas, camisa 11

# ---------------- CAPÍTULO 5 — O ROTEIRO ----------------
sh(at("no ano dos 50"), clip("58_1", 27.5))                                   # Messi em close
sh(at("quem foi campeao espanhol"), clip("62_1", 23.55, crop=(0, .12, .82, .70)))                     # Casillas com a taça, 2012
sh(at("o real madrid dos 100"), clip("62_1", 63.62, .53, interp=True))                        # elenco do Real: CAMPEONES
sh(at("o real madrid do jose"), clip("62_1", 226.0, crop=(0, .10, .82, .677)))                         # Mourinho com o microfone, 2012
sh(at("agora olha onde"), clip("01_1b", 19.17))                              # Raphinha olhando o estádio
sh(at("14 anos depois o mourinho"), clip("54_1", 19.0))                      # Mourinho de volta ao Real (CT)
sh(at("na primeira passagem"), clip("63_1a", 4.1))                           # mosaico do Camp Nou, 2010 (🔴)
sh(at("classico terminou") , clip("63_1a", 47.3))                            # Xavi comemorando (🔴)
sh(at("na volta o primeiro"), clip("52_1a", 71.09, .9))                      # Mbappé sorrindo (Real, 2026)
sh(at("e do outro lado"), clip("20_1a", 47.6))                               # Raphinha no aquecimento
sh(at("tem um atacante"), clip("03_1", 100.8))                               # de costas, a caminho do ataque
sh(at("a diferenca e que"), clip("12_1b", 45.7))                             # de costas, com o Lamine
sh(at("quem ta na frente"), clip("01_1a", 100.8))                            # de costas com o Lamine
sh(at("8 pontos"), clip("53_1", 6.0))                                        # Mourinho
sh(at("e ai a pergunta"), clip("14_1", 200.0, iv=True))                      # Raphinha na entrevista
sh(at("daqui a 50 anos"), clip("67_1", 57.0))                                # Camp Nou (torcedor, apoio)
sh(458.4, clip("58_1", 11.0))                                                # Messi sorrindo ("todo mundo vai lembrar do número")
sh(at("talvez o rafinha pare"), clip("04_1", 19.1))                          # comemorando com a braçadeira
sh(at("talvez nos 48"), clip("47_1b", 54.0))                                  # Cristiano

# ---------------- O FIM ----------------
sh(at("deixa seu like"), clip("01_1b", 48.8))                                # chegada de fone
sh(at("e ative"), clip("20_1b", 92.0))                                       # na zona mista, com os microfones
sh(at("e se voce ta"), clip("01_1a", 67.3))                                  # entrevista na Champions
sh(at("deixa seu hype"), clip("02_1a", 79.05))                               # close com a braçadeira
sh(at("entao e isso"), clip("05_1a", 85.3))                                  # comemorando (a imagem some no último segundo)
