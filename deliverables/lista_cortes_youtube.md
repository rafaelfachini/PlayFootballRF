# Cortes do YouTube — O caso Musiala

Para o outro computador: `python3 -m pip install -U yt-dlp` (com ffmpeg no PATH) e depois `python3 scripts/baixar_cortes.py`.
O script lê esta lista, baixa só os trechos (com 4 s de folga em cada ponta) em `footage/cuts/NN_k.mp4` e grava `footage/cuts/manifest.json`. Em seguida, `python3 scripts/baixar_fotos.py` baixa as fotos livres que faltam (Wikimedia Commons). Depois é só fazer commit de `footage/cuts/` e `images/` nesta branch (`git add -f images/`, porque a pasta está no .gitignore).

Os tempos foram conferidos pelas miniaturas automáticas do YouTube (a 25%, 50% e 75% do vídeo), com janela de ~25 s em volta de cada uma. Vídeos curtos (até ~4 min) vêm inteiros, e eu escolho o trecho na montagem.
**O Musiala aparece em quase todas as cenas** (pedido do canal). Estádio e cidade entram só como apoio.
Legenda: **TV** = imagem de transmissão (máx. 3 a 5 s por uso, em câmera lenta, com zoom ou texto por cima) · **logo** = cortar ou dar zoom para esconder a marca no canto.

01. https://youtu.be/fmuKKNtI2u4?t=115 — 1:55–2:20 | 4:05–4:30 | 6:15–6:40 — Musiala: história do retorno (FC Bayern): comemoração com os companheiros, entrevista séria, close sorrindo (logo FCB no canto)
02. https://youtu.be/pSN14sZX840?t=15 — 0:15–0:45 | 1:15–1:45 — câmera só no Musiala em campo, closes (TV; marca "MC" no canto superior direito)
03. https://youtu.be/pIu7MkUsLe0?t=290 — 4:50–5:20 — Musiala e Wirtz juntos na seleção (DFB)
04. https://youtu.be/Fr7ujJ196js?t=0 — 0:00–4:17 — melhores momentos do Musiala em 2024: dribles, sorrisos (FC Bayern; TV curto; logo)
05. https://youtu.be/WsgAazNvkjU?t=0 — 0:00–1:44 — todos os gols e assistências pelo Bayern: Musiala novinho comemorando (TV curto; logo)
06. https://youtu.be/qfqia3B_KY4?t=0 — 0:00–3:30 — Musiala de volta ao treino com o grupo (FC Bayern; logo)
07. https://youtu.be/yvynFzNw8ew?t=0 — 0:00–0:45 — Allianz Arena ao entardecer, drone (apoio)
08. https://youtu.be/IZoYt0H5zzE?t=12 — 0:12–0:40 — Allianz Arena vazia, arquibancada e gramado (apoio)
09. https://youtu.be/VySzi7QuYZ4?t=215 — 3:35–4:00 | 7:20–7:45 | 11:05–11:30 — a ascensão do Musiala (2021/22): Musiala aos 18 sorrindo, entrevista jovem, entrevista no gramado da Allianz (logo FCB)
10. https://youtu.be/3jrIRupJ-QE?t=0 — 0:00–3:42 — Lazio 1x4 Bayern, recorde do clube: Musiala e Sané perfilados, close do Musiala sorrindo (TV curto; logo)
11. https://youtu.be/jwoO2hzsHs0?t=0 — 0:00–3:07 — Musiala criança marcando 4 gols em Wembley, 2014 (logo EFL)
12. https://youtu.be/mc_VAGiPh-I?t=0 — 0:00–1:42 — Musiala e Olise na base do Chelsea (logo Chelsea no canto)
13. https://youtu.be/k3hBoLNLib0?t=600 — 10:00–10:25 | 15:05–15:30 — seleção alemã na preparação para a Copa: autógrafos, camisa "MUSIALA" (DFB)
14. https://youtu.be/zrMv0_YC7XQ?t=0 — 0:00–0:41 — abertura da Euro 2024 em Munique vista da arquibancada (apoio)
15. https://youtu.be/wJZ9_KMHUJ4?t=0 — 0:00–0:54 — gols do Musiala na Euro 2024, comemoração e abraço do Kimmich (TV; logo UEFA.tv)
16. https://youtu.be/P4OzRccWGms?t=0 — 0:00–4:00 — embaixadinhas e truques no treino com Davies (FC Bayern; logo)
17. https://youtu.be/AMBuJQlYrk0?t=280 — 4:40–5:10 | 7:10–7:40 — Musiala marcando sem parar no treino de janeiro (FC Bayern; logo)
18. https://youtu.be/sVmQyIyTY_E?t=0 — 0:00–1:01 — Allianz Arena de drone: branca, vermelha e logo de perto (apoio)
19. https://youtu.be/0Yp5r9xKR84?t=145 — 2:25–2:50 | 5:05–5:30 — Musiala sorrindo e respondendo crianças na coletiva do KidsClub (FC Bayern)
20. https://youtu.be/4T-E77PRZJ4?t=160 — 2:40–3:05 — Musiala rindo com Davies no "Quem sou eu?" (FC Bayern)
21. https://youtu.be/PBkouGUiZTc?t=195 — 3:15–3:40 | 6:50–7:15 | 10:10–10:35 — entrevista do Musiala em close (DFB)
22. https://youtu.be/Fmh20SGphK4?t=270 — 4:30–4:55 | 9:10–9:35 — Allianz Arena de dia por fora e arquibancada vazia (apoio; evitar o texto "Mixed Zone")
23. https://youtu.be/N02i1mclMqg?t=0 — 0:00–0:59 — filme da renovação até 2030: camisa "2030", Musiala no estádio (FC Bayern; logo)
24. https://youtu.be/136pXoeadLE?t=80 — 1:20–1:45 | 2:55–3:20 — bastidores da renovação: Musiala com a camisa 2030 na Allianz e ao piano (FC Bayern; logo)
25. https://youtu.be/Hx44jrWHaUE?t=1490 — 24:50–25:15 — autoestrada alemã de dia, carro em movimento (apoio; marca pequena embaixo)
26. https://youtu.be/ePq-zhxrIHM?t=230 — 3:50–4:15 | 12:05–12:30 — coletiva do Musiala na seleção (DFB)
27. https://youtu.be/wSMuNq9PyKg?t=295 — 4:55–5:20 | 15:05–15:30 — bastidores do Bayern em Miami, Copa de Clubes 2025: rua e torcida no estádio (logo DAZN no canto)
28. https://youtu.be/LL0wcW-rm6A?t=0 — 0:00–2:09 — Musiala na Copa do Mundo de Clubes 2025, comemorando (TV; logo DAZN)
29. https://youtu.be/gqE8GECjjJ0?t=0 — 0:00–3:00 — Bayern x Boca, Copa de Clubes 2025 (TV; usar só o Musiala, 3 a 4 s; logo DAZN)
30. https://youtu.be/lemSZVw1DMk?t=0 — 0:00–0:31 — Bayern x Real Madrid, abril de 2026, arquibancada (apoio)
31. https://youtu.be/hAaIn3hwW6c?t=0 — 0:00–1:01 — Musiala dando entrevista na Champions (TV; logo pequeno)
32. https://youtu.be/5bQ4mFE7r9E?t=0 — 0:00–1:17 — Telekom Cup, agosto de 2026: Musiala comemorando o gol contra o Leipzig, antes da queda (TV; máx. 4 s; logo MagentaSport)
33. https://youtu.be/0fH0aK087po?t=370 — 6:10–6:40 — Musiala sorrindo no treino (FC Bayern; logo)
34. https://youtu.be/sid9LxYJ2HI?t=555 — 9:15–9:40 — Kompany na coletiva do Bayern (FC Bayern)
35. https://youtu.be/d7IEX1H90MQ?t=185 — 3:05–3:35 — treino do Bayern em novembro de 2026, antes do Atlético (FC Bayern; logo)
36. https://youtu.be/oYinA95_SI4?t=155 — 2:35–3:00 — torcedores e carros saindo da Säbener Straße (vídeo de torcedor)
37. https://youtu.be/eS523_EMkec?t=0 — 0:00–3:42 — Harry Kane conhecendo Musiala, Müller e Kimmich nos bastidores (FC Bayern; logo)
38. https://youtu.be/Byd4pOQxIrU?t=245 — 4:05–4:30 — Südkurve lotada na Allianz, 2026 (apoio)
39. https://youtu.be/O6VMSryUTGs?t=35 — 0:35–1:00 | 1:25–1:50 — estádio do Lille à noite, Lille x Bayern 2026/27 (apoio)
40. https://youtu.be/FKtARIaXYbo?t=910 — 15:10–15:35 — Kompany na coletiva antes do jogo contra o Lille (FC Bayern)
41. https://youtu.be/dhw31ZzyZg4?t=305 — 5:05–5:30 | 7:40–8:05 — bastidores do Bayern em Paris: aquecimento, pré-jogo e lances de PSG x Bayern (FC Bayern; logo). O Dreesen não aparece nesses trechos: ver o 43
42. https://youtu.be/J2M5ib5p2ec?t=0 — 0:00–1:14 — torcida do Bayern à noite na Allianz (reserva)
43. https://youtu.be/xp7uFoeNDsk?t=124 — 2:04–2:29 — o diretor-executivo Jan-Christian Dreesen em close, falando ao microfone no PresseClub München, julho de 2026 (BR24Sport; marca pequena "BR24 Sport" no canto superior esquerdo: zoom leve)

## Prints para capturar (não são vídeos)
Salvar em `images/` com estes nomes (PNG, tela cheia, sem barra do navegador):
- `print_instagram_musiala.png`: post do Musiala no Instagram (agosto de 2026) contando o diagnóstico
- `print_comunicado_bayern.png`: comunicado conjunto do FC Bayern e da agência do Musiala (fim de novembro de 2026), no site do clube
- `print_olise_curtida.png`: a publicação "o Bayern tem de respeitar Musiala" com a curtida do Olise
- Opcionais: `print_sky_rummenigge.png` (manchete da Sky), `print_stern.png` (matéria da Stern sobre o bônus), `print_fifpro.png` (nota da FIFPro)

## Conferência dos cortes baixados (dezembro de 2026)

Feita pelas regras do vídeo do Garnacho (`MODELO_EDICAO.md`, item 4): folha de contato de cada corte (um quadro a cada 2 s,
ou 3 s nos cortes acima de 70 s), detecção de cena, os 4 cantos ampliados e conferência de quem aparece de fato.
**Os tempos abaixo são do arquivo baixado** (`footage/cuts/NN_k.mp4`, que já tem 4 s de folga antes do trecho), não do vídeo do YouTube.
Recortes no formato (x0, y0, x1, y1), em fração do quadro; `_TR` = (0,.12,.88,1) tira o canto superior direito e `_TL` = (.12,.12,1,1) o esquerdo.
Toda janela escolhida ainda passa pela conferência quadro a quadro a cada 0,25 s antes de entrar na EDL.

### Reprovados
- **02_1**: transmissão quase só em plano aberto, sem janela de 2 s com o Musiala.
- **08_1**: 480x360, 4:3 com bordas pretas.
- **12_1**: filmado de longe, ninguém é reconhecível; título e placar embutidos e marca de canal.
- **17_1, 17_2**: treino de longe, o Musiala não é identificável; o 17_2 tem cronômetro grande na tela.
- **22_2**: tour com visitantes, não corresponde à fala.
- **29_1**: transmissão DAZN de Bayern x Boca sem o Musiala reconhecível (só 0–3 s de drone do estádio, como apoio).
- **33_1**: o futevôlei é do Choupo-Moting e do Davies, não do Musiala.
- **30_1, 42_1**: torcida filmada de longe, tremida e em baixa qualidade (só reserva extrema).
- **27_1, 27_2, 36_1, 41_2**: quase nada aproveitável (sem o Musiala, logo da DAZN, nomes ou textos embutidos); ficam só os trechos de apoio listados abaixo.

### Janelas boas, recortes e exclusões por corte
- **01_1** (FCB comeback story, 🟡, logo FCB canto sup dir a partir de 6s -> _TR): 0-5.9 Musiala na bike conversando com fisio | 6-9.6 close rosto (entrevista) | 9.6-12.4 esteira | 14.7-18.1 agachamento com salto | 18.1-20.6 piscina | 23.4-26.2 entrevista ao ar livre | 26.2-29.4 flexões. EXCLUIR 20.6-23.4 (Olise) 29.4-33 (vestiário Kane)
- **01_2**: 3.1-7.0 Kompany coletiva | 7.0-15.0 Musiala treinando (primeiro plano vermelho desfocado) | 15.0-19.4 perfil no escuro | 19.4-21.7 entrevista ar livre. EXCLUIR 21.7-29.5 (montagem rápida + texto "Comeback against RB Leipzig")
- **01_3**: 0-11.5 comemoração em Leipzig com Olise/Davies (camisa MUSIALA 10) | 11.5-14.2 close rosto | 23.4-26 close rosto | 26-33 agradecendo torcida. EXCLUIR 20-21.2 (cortes rápidos)
- **02_1** (TV 🔴, marca "MC" verde à direita a ~36% da altura -> recorte (0,.08,.84,.92)): quase tudo plano aberto de jogo. Só 0-0.6 / 8-9.2 closes curtos. REPROVADO (sem janela de 2 s útil)
- **02_2** (TV 🔴, "MC"): 19.0-22.2 Musiala sorrindo close | 25.2-30.0 cumprimenta Davies na substituição | 30.0-36.9 saindo de campo | 36.9-38 aplaudindo
- **03_1** (DFB, 🟡, placar "PUNKTE" nos 2 cantos de cima -> recorte (.07,.14,.93,1)): Musiala e Wirtz no desafio de chute: 0-5.6 | 16.1-21.9 | 26.9-30.7 close dos dois | 30.7-38
- **04_1** (FCB best of 2024, lances 🟡 máx 4 s, logo FCB sup dir -> _TR; cortes de cena a cada ~5 s, usar só entre cortes): closes bons 6-9 (Musiala gritando) | 60-62 (com Kimmich) | 126-131 (rindo com Müller) | 198-200 | 225-227 (sorriso). Dribles: 90-95, 99-110, 180-188. EXCLUIR 17-21 (título "JAMAL MUSIALA BEST OF") e 248-257 (tela final)
- **05_1** (FCB todos os gols, lances 🟡 máx 4 s; logo FCB sup dir + "Bundesliga" inf dir -> recorte (0,.06,.88,.94)): closes 9-11 (Musiala novinho sorrindo, 2020) | 51-53 (camisa 42 aplaudindo) | 60-62 (de costas MUSIALA 42) | 66-68 (comemorando) | 99-103 (com Lewandowski). EXCLUIR 87.7-90.2 (placar "BAY 2-0 BAR" no canto)
- **06_1** (FCB volta ao treino, 🟡 treino, logo sup dir -> _TR): Musiala de gorro. 26.4-31.9 | 54-59.7 (close correndo) | 61.6-64 | 90-96 (sorrindo com companheiro) | 117-122 | 183-195 (passe com preparador). A detecção não pega todo corte (planos parecidos): conferir a 0,25 s. EXCLUIR 59.8-61.6 (cortes rápidos) e 205-209 (tela final)
- **07_1** (drone Allianz ao entardecer, 🟢 apoio): 0-44 contínuo, limpo (apoio máx ~3 s)
- **08_1**: REPROVADO (480x360, 4:3 com bordas pretas, vídeo antigo da construção da Allianz)
- **09_1** (FCB 2021/22 em Barcelona, logo sup dir -> _TR): 0-8.4 aquecimento no hotel, Musiala rindo em 2-6 | 19.2-22.6 Musiala no gramado ao lado do Pavard | 22.6-28.2 dribles (lance 🟡 máx 4 s). EXCLUIR 8.4-12 (texto "FC BARCELONA - FC BAYERN 14/09/21")
- **09_2** (FCB, logo sup dir -> _TR): 0-7.9 gol do Musiala contra o Mainz (lance 🟡 máx 4 s) | 7.9-11.1 comemoração | 16.5-22.0 Musiala jovem dando entrevista, sorrindo (microfone FCB) — entrevista. EXCLUIR 22-29.3 (Nagelsmann)
- **09_3** (FCB em Villarreal): 3.6-6.8 Musiala perfilado (close, ao lado do Upamecano). Resto plano aberto. EXCLUIR 6.8-32.4
- **10_1** (Lazio 1x4, transmissão 🔴, logo sup dir): 17.5-20.2 Musiala perfilado com Süle | 45-50 gol do Musiala (replay sem placar) | 147-153 comemoração de joelhos. EXCLUIR 20.2-44 e 51-101 (placar "LAZ x BAY" no canto sup esq), 144-147 (retrato recortado parado), 108-221 (entrevistas Goretzka/Neuer)
- **11_1** (EFL Kids Cup 2014 em Wembley, Musiala criança camisa 16; logo "EFL" no alto à esquerda do centro -> recorte (.075,.15,.925,1)): 12-17 close do menino | 36-40 comemorando (16) | 60-62 | 81-86 close | 99-101 | 108-110 apontando | 117-125 closes | 129-133 abraço do time. EXCLUIR 0-0.7 (nome na tela) e 5.8-7.6 (escalação). Detecção pega pouco: conferir a 0,25 s
- **12_1**: REPROVADO (vídeo amador de longe, não dá para reconhecer Musiala nem Olise; título 0-5 e texto "PSG 0-2 Chelsea FC" 84-86; marca "ChelC CFC" à direita)
- **13_1** (DFB preparação para a Copa, cor escura): 24-33 Musiala de colete no treino (conferir cortes a 0,25 s). Resto: grupo de longe e outros jogadores
- **13_2** (DFB): 15.8-28.7 ônibus "DEUTSCHLAND" com torcedores (apoio) | 28.7-33 Rudi Völler cumprimentando e com torcedores (serve para "Wohler"/Völler, 7:19). Musiala não aparece. EXCLUIR 0-15.8 (torcedores com outros jogadores)
- **14_1** (abertura da Euro 2024 na Allianz, torcedor na arquibancada, 🟢 apoio, 720p): 0-40 contínuo; telão sem texto legível
- **15_1** (UEFA, gols da Euro, 🔴; "UEFA.tv" sup dir -> _TR): 32.7-37.3 Musiala comemorando com Gündogan (close) | 51-53.8 de costas MUSIALA 10 comemorando. Resto plano aberto
- **16_1** (FCB embaixadinhas com Davies, treino): plano médio/aberto, Musiala pequeno e difícil de distinguir. Só 0-15.6 e 129-135 (dribles mais perto) se a identidade for confirmada na conferência a 0,25 s. Fraco
- **17_1**: REPROVADO (treino em grupo de longe, Musiala não é identificável)
- **17_2**: REPROVADO (cobranças de longe; números de cronômetro grandes "03" / "00:52" no quadro em 8-20 s; Musiala não identificável)
- **18_1** (drone Allianz, 🟢 apoio): 0-31.8 branca ao pôr do sol | 31.8-51.4 vermelha | 51.4-54.5 letreiro "Allianz Arena" de perto | 55-60.8 vermelha de longe
- **19_1** (FCB KidsClub, entrevista, logo sup dir -> _TR): Musiala respondendo crianças, close: 1.8-7.3 | 14.4-16.1 | 18.3-21.6 | 24.6-25.8 (curto). Planos com o mediador: 0-1.8, 16.1-18.3, 21.6-24.6. EXCLUIR 7.3-14.4 e 25.8-33 (só crianças)
- **19_2** (KidsClub): 12.4-17.4 Musiala close respondendo | 26.0-29.3 chegando à Allianz com fone (com Upamecano? atrás) | 29.3-31.5 close. EXCLUIR 6.9-12.4 (lance de jogo e outro jogador), 0-6.9 e 17.4-24.1 (crianças)
- **20_1** (FCB "Quem sou eu?" no carro com Davies, à noite; sem logo): 0-3.0 Musiala falando | 6.8-12.1 Musiala pensando com Davies | 12.1-16.7 lateral | 16.7-24.0 Musiala rindo | 24.0-29.6 | 29.6-33 os dois rindo. Tudo aproveitável (entrevista/bastidor)
- **21_1** (DFB entrevista em estúdio, sem logo de canal): 6.4-11.3 close Musiala | 22.6-27.7 close Musiala sorrindo | planos com a entrevistadora 0-4.9, 16.6-22.6 (evitar: a entrevistadora fala para a câmera)
- **21_2** (DFB): 5.0-10.8 close Musiala | 12.6-16.8 close sorrindo (escudo da DFB atrás) | planos abertos 0-5, 16.8-25.4, 29.9-33
- **21_3** (DFB): 7.8-11.8 close Musiala (letreiro adidas atrás) | 28.3-31.9 close Musiala. Resto plano aberto/entrevistadora
- **22_1** (tour da Allianz, torcedor, 🟢 apoio): 12-26 arquibancada vazia e gramado (contínuo). EXCLUIR 0-12 (gente de costas no corredor) e 27-33 (texto "Main Arena")
- **22_2**: REPROVADO (tour com visitantes de máscara e criança, não serve para a fala)
- **23_1** (FCB filme da renovação até 2030, logo sup dir -> _TR): 14-26.4 mãos no piano e camisa "2030 MUSIALA" | 22-26.4 Musiala e o irmão de costas (camisa 42) | 31.8-35 close dos olhos | 35-40.2 xadrez (Musiala) | 40.2-44.8 na arquibancada com a camisa 2030 | 46-53.6 no gramado de braços cruzados. EXCLUIR 0-14 (escuro, logo do clube parado), 26.4-31 (cortes rápidos: assinando o contrato, curto) e 53.6-58 (tela final com o escudo)
- **24_1** (FCB bastidores da renovação): 0-3.0 Musiala de perto no gramado da Allianz | 4.7-6 de costas | 16-18.9 de braços cruzados | 18.9-26.5 segurando a camisa 2030 | 26.5-32.7 fotos com a família. EXCLUIR 6-16 (estádio apagando, escuro)
- **24_2** (FCB bastidores, piano): 2.1-9.3 mãos/close sorrindo ao piano | 9.3-22.8 Musiala ao piano (de smoking) | 22.8-26.7 | 26.7-32.4 posando e acenando. Tudo aproveitável
- **25_1** (autoestrada alemã, 🟢 apoio): 0-33 contínuo; marca pequena "WANDERLUST TRAVEL VIDEOS" no canto inf esq -> recorte (.08,0,1,.92)
- **26_1** (DFB coletiva do Musiala, entrevista): 0-7.4 | 12-33 Musiala falando (plano fixo). EXCLUIR 7.4-12 (jornalistas)
- **26_2** (DFB coletiva): 0-25.3 Musiala falando (plano fixo). EXCLUIR 25.3-33 (sala e jornalistas)
- **27_1** (DAZN, bastidores do Bayern em Miami; logo DAZN sup dir -> _TR): sem Musiala (Gnabry). Só 11.1-15.9 estádio vazio em Miami (apoio Copa de Clubes)
- **27_2** (DAZN): 5.9-10.2 Kompany dando entrevista à DAZN (microfone DAZN aparece) | 14.1-18.6 aquecimento. EXCLUIR 18.6-28.4 (cortes rápidos). Sem Musiala
- **28_1** (DAZN, Copa de Clubes 2025, 3 gols contra o Auckland, 🔴; placar sup esq + "DAZN.com" sup dir -> recorte (.06,.12,.94,1)): 15-23.7 Musiala sorrindo (close) | 58.7-67.8 comemorando com Tah/Upamecano | 78-84.7 com Müller e Gnabry | 100.3-102.7 close | 126-128.9 de costas MUSIALA 42. EXCLUIR 0-3 (gráfico "PITCH CONTROL")
- **29_1** (DAZN, Bayern x Boca, Copa de Clubes; placar sup esq + DAZN sup dir): Musiala não aparece de forma reconhecível (Kane, Kimmich, Olise). Só 0-3 Hard Rock Stadium à noite (drone, sem logo) como apoio. REJEITAR o resto
- **30_1** (568x320, torcedor na Allianz, Champions): imagem fraca, tremida, longe; Musiala irreconhecível. Só apoio de ambiente 0-11 / 20-24, de preferência nem usar
- **31_1** (1280x720, entrevista flash UEFA, selo "Media" sup dir pequeno -> _TR): Musiala falando 0-60 inteiro, plano fixo sem cortes. 🟡 (entrevista oficial)
- **32_1** (MagentaSport, Telekom Cup 2026 Bayern 3x1 Leipzig, 🔴; placar sup esq + MAGENTA SPORT sup dir + "TELEKOM CUP 2026" inf dir -> recorte (.06,.13,.88,.87)): 56.6-61.6 Musiala de costas (10 MUSIALA) batendo a mão com o 36 depois do gol = o lance da fala (máx. 4 s). Resto é jogo aberto sem Musiala reconhecível
- **33_1** (FC Bayern, futevôlei no treino, selo do clube sup dir -> _TR): quem aparece é o Choupo-Moting (2.3-21.2) e Davies/Tel (33.1-38). Musiala só pequeno ao fundo em 0-2.3 (menos de 2 s). REJEITAR (não é ele)
- **34_1** (FC Bayern, coletiva Kompany + Eberl + assessor, selo sup dir -> _TR): 0-2.8 e 28.4-33 close do Kompany. Plano aberto 2.8-28.4 tem faixa branca embaixo (22%) -> só com recorte (.11,0,.89,.78)
- **35_1** (FC Bayern, treino de novembro de 2026, selo sup dir -> _TR): Kane, Kimmich, Goretzka e companhia aquecendo; sem Musiala (lesionado). Apoio "o Bayern seguiu sem ele": 0-12.5, 12.5-20.6, 20.6-31.8 (planos limpos)
- **36_1** (torcedor, carros saindo da Säbener): nomes embutidos em vermelho ("Kimmich", "Serge Gnabry", "Mathys Tel", "Guerrero") em 8-12, 14-16, 18-22, 24-28 -> EXCLUIR. Só 0-7.8 (torcedores no portão, carro chegando). Sem Musiala
- **37_1** (FC Bayern, Kane chegando ao CT em 2023, câmera na mão, selo sup dir -> _TR): Musiala só no fim, 207.8-222 (abraça o Kane na porta, mochila nas costas). Apoio: 42-51 Müller, 100.5-104 Tuchel abraçando o Kane. EXCLUIR 2.1-4.4 (transição rosa). O resto é o Kane com outros jogadores
- **38_1** (torcedor, Südkurve na Allianz, 🟢): 0-8.7 plano aberto com bandeiras | 8.7-20 bandeiras de perto | 20-33 Südkurve inteira. Torcida (apoio curto)
- **39_1** (torcedor, estádio do Lille à noite, 🟢): 0-15.6 plano aberto (escuro) | 24.2-33 gramado com o logo da Champions. EXCLUIR 15.6-24.2 (câmera balançando, cortes curtos 20.9/21.9)
- **39_2** (torcedor, mesmo jogo): 1.2-11.9 e 11.9-18.3 com bandeiras | 28.7-33 telão. Apoio; não usar junto com o 39_1 (mesmo plano)
- **40_1** (FC Bayern, coletiva do Kompany antes do Lille, fundo da Champions, selo sup dir -> _TR): 0-33 inteiro, plano fixo, sem cortes. 🟡
- **41_1** (FC Bayern, bastidores PSG x Bayern, selo sup dir -> _TR): 3.7-6.4 aquecimento no Parc des Princes (plano aberto) | 6.4-12.2 escudo do Bayern sendo levado ao gramado | 25.7-29.3 times entrando | 29.3-33 Bayern perfilado com as crianças. EXCLUIR 16.5-25.7 (fogos e sinalizadores: risco de piscada, vídeo com tema de convulsão) e 0-3.7 (fragmentos curtos). Musiala não reconhecível
- **41_2** (FC Bayern, lances de PSG x Bayern, selo sup dir): textos embutidos ("OUSMANE DEMBÉLÉ 5-2", "GOAL", "DAYOT UPAMECANO 5-3") em 13.2-18.3 e 25.4-32 -> EXCLUIR. Restam 0-5.9 estádio à noite e 5.9-12.8 jogo aberto. Sem Musiala
- **42_1** (torcedor, câmera olho de peixe na Allianz, jogo antigo): muito tremido, rostos de torcedores em primeiro plano, refletores estourados. Só 0-6 e 42-45 (plano do estádio) como reserva; de preferência não usar
- **43_1** (BR24Sport, Dreesen no PresseClub; marca pequena sup esq -> _TL): 0-33 inteiro, close fixo, sem cortes. 🟡

### O que falta (vai para a lista complementar)
- Poucos cortes têm o Musiala em close fora das entrevistas: faltam freeclips dele (highlights curtos, closes, treinos) para cobrir a maior parte do vídeo.
- Pessoas citadas na narração sem vídeo: Hoeneß e Rummenigge (os momentos em P&B), Kimmich, Olise (7:13, a curtida), Donnarumma (2:23, o choque no jogo contra o PSG), e Bellingham, Pedri e Saka (0:05, a geração dele). Kompany (3:40) já tem os cortes 01_2, 34_1 e 40_1; o diretor-executivo Dreesen (6:29), o 43_1.
- Momentos-chave sem imagem própria: o choque com o Donnarumma (2:23) e a queda no amistoso contra o Leipzig (2:46); deste só a comemoração do gol em 32_1.
- Copa de Clubes 2025: só closes do Musiala em transmissão (28_1, 🔴). Usar no máximo 2 vezes, 3–4 s cada.

## Lista complementar (cortes 44–87, dezembro de 2026)

Feita só pelas regras do vídeo do Garnacho (`CLAUDE.md` da main, `MODELO_EDICAO.md`, `deliverables/direitos_autorais.md`) para cobrir o que
faltou na conferência acima: **freeclips do Musiala primeiro** (ele precisa estar na tela desde o primeiro segundo e em quase todo o vídeo)
e as pessoas citadas em vídeo, cada uma só quando o nome é falado. Os cantos foram conferidos nas miniaturas públicas do YouTube
(a 25, 50 e 75% do vídeo), com janela de ~25 s em volta de cada uma; vídeos de até ~4 min vêm inteiros. Depois do download, tudo passa
de novo pela conferência (folha de contato, 4 cantos e quadro a quadro a cada 0,25 s nos trechos escolhidos).

Blocos do áudio (narração de 8:12):
- **B1** 0:00–1:28: abertura e quem era o Musiala (a geração, Chelsea, Bayern aos 16, estreia na seleção aos 18, Euro 2024, gols, dribles, "o problema é o corpo")
- **B2** 1:28–2:46: os sinais (renovação até 2030, acidente na autoestrada, primeiros exames, Boca, choque com o Donnarumma, véspera do Real Madrid)
- **B3** 2:46–4:22: as quedas e o diagnóstico (amistoso contra o Leipzig, segunda queda, a roda, Instagram, Kompany, crise de novembro, conselho, Hoeneß em P&B)
- **B4** 4:22–5:03: o dinheiro e o corpo (salário, Stern, Kane, lesão na coxa pela seleção, Colônia, Lille, fora até 2027)
- **B5** 5:03–6:15: o caso fica sombrio (Hoeneß e Rummenigge em P&B, Sky, venda, Kompany e o jogo contra o Lille)
- **B6** 6:15–7:33: o outro lado e o vestiário (comunicado, Dreesen, Kimmich, FIFPro, Olise, Völler, Kane)
- **B7** 7:33–8:12: fecho e chamada para comentar

Risco (`direitos_autorais.md`): 🟢 baixo (torcedor) · 🟡 médio (freeclip/scenepack, entrevista de canal oficial: highlight máx. 4 s por uso e
2 usos por fonte; entrevista sem limite de 4 s) · 🔴 alto (transmissão: só nos lances-chave, 2–3 s por uso, câmera lenta, sem áudio original,
recorte do logo e card por cima). **Lances-chave de transmissão deste vídeo (no máximo 3):** o choque com o Donnarumma (2:23), a queda no
amistoso contra o Leipzig (2:54) e a roda dos jogadores (3:04). Os outros cortes 🔴 da lista (02, 10, 15, 28, 32, 82, 83) ficam para closes
curtos do Musiala, dentro do limite de 4 s, ou como reserva.
**Tema de convulsão:** nos cortes das quedas, nada de close dele no chão; plano aberto, cor fria e dessaturada (nunca P&B, que é a piada dos
nomes) e nenhum flash. **Apoio curto** = não mostra o Musiala, máx. 2–3 s.

44. https://youtu.be/PBnPqOLxz5w?t=0 — 0:00–2:14 — [todos] 🟡 freeclips do Musiala sem marca: comemorações, banco, entrevista no sofá (primeira fonte da fila de freeclips)
45. https://youtu.be/Wmx_FhcSHNY?t=0 — 0:00–3:52 — [todos] 🟡 freeclips de 2023 sem marca: dribles, comemoração com o Sané, closes no gramado
46. https://youtu.be/T9tiUvN1X1c?t=0 — 0:00–2:01 — [todos] 🟡 scenepack com closes sorrindo; bug "Bundesliga" no canto inferior direito em parte dos planos (recorte _BR)
47. https://youtu.be/cSAQiY70-_M?t=0 — 0:00–1:22 — [B3/B5/B7] 🟡 twixtor (câmera lenta pronta) com closes: serve para as pausas longas (câmera lenta + batida grave)
48. https://youtu.be/Z9bEMZNgt8U?t=0 — 0:00–0:25 — [B1/B4] 🟡 closes: entrevista pela seleção (microfone da Telekom), comemoração com a camisa 10 da Alemanha, com o Davies no Bayern
49. https://youtu.be/s1Eo0SEQNpU?t=0 — 0:00–1:05 — [B1/B4] 🟡 twixtor: entrevista no Colônia (boné), comemoração com o Kane, close na Allianz; placar no canto superior esquerdo em parte (recorte _TL)
50. https://youtu.be/BBobTQedXo8?t=0 — 0:00–0:23 — [todos] 🟡 closes no Bayern e na seleção, sem marca
51. https://youtu.be/_qzGGrFKWtQ?t=0 — 0:00–0:42 — [B6] 🟡 scenepack: o Kimmich abraçando o Musiala, comemoração (serve na fala do Kimmich, 6:46)
52. https://youtu.be/AYgNrqkdWrA?t=0 — 0:00–0:27 — [B1] 🟡 comemoração em close na Champions
53. https://youtu.be/o9dCuLWjxx4?t=0 — 0:00–0:16 — [B2] 🟡 Musiala contra o Real Madrid (fala da véspera do jogo contra o Real, 2:37)
54. https://youtu.be/151lYEDuLI4?t=0 — 0:00–2:47 — [B1] 🟡 dribles e gols solo (canal oficial da Bundesliga): "dribla três em um metro quadrado" (0:54); logo da Bundesliga no canto inferior direito (recorte _BR); máx. 4 s por uso
55. https://youtu.be/cT-zjU82KEY?t=30 — 0:30–1:30 — [reserva] 🟡 freeclips de 2022; o começo tem efeito de partículas e o fim tem a tela "Thanks for watching" (fora da janela)
56. https://youtu.be/1inDEpfEdAQ?t=100 — 1:40–2:05 | 5:25–5:50 — [B1/B7] 🟡 entrevista oficial do FC Bayern, Musiala de perto no sofá respondendo perguntas; evitar a tela gráfica com foto (~3:45)
57. https://youtu.be/ZofJjxIWgII?t=420 — 7:00–7:25 | 14:15–14:40 — [B3/B4] 🟡 Musiala de terno na coletiva da Champions ao lado do Kompany (FC Bayern; selo no canto superior direito, recorte _TR)
58. https://youtu.be/IFhO2K_SdbQ?t=705 — 11:45–12:10 — [B1] 🟡 Musiala sozinho na coletiva da seleção (DFB); evitar os planos de jornalistas
59. https://youtu.be/vzNBoclJMqA?t=75 — 1:15–1:40 | 4:00–4:25 — [B1/B7] 🟡 Musiala no CT do Bayern conversando com o apresentador (BBC MOTDx); logos nos dois cantos superiores → recorte (.1,.1,.9,.9)
60. https://youtu.be/alKxwUMx7XI?t=680 — 11:20–11:45 | 22:50–23:15 — [B1/B7] 🟡 podcast, Musiala rindo de moletom vermelho (entrevista longa, plano fixo)
61. https://youtu.be/7nLd_PI_FFs?t=0 — 0:00–3:36 — [B6] 🟡 FC Bayern: Musiala com o Olise, e o Kimmich com o Kim (serve para Kimmich, 6:46, e Olise, 7:13); selo pequeno no canto superior direito (_TR)
62. https://youtu.be/QNQe0k7pOpk?t=0 — 0:00–5:22 — [B4/B5] 🟡 último treino antes do jogo contra o Lille (FC Bayern; selo, _TR): conferir se o Musiala aparece; senão, só apoio curto
63. https://youtu.be/99dX6RcJZfM?t=165 — 2:45–3:10 | 8:45–9:10 — [B4/B5] 🟡 bastidores em Lille (FC Bayern): Kompany na entrevista e o time perfilado; conferir se o Musiala aparece
64. https://youtu.be/4-IAhCohU6c?t=5 — 0:05–0:25 — [B2] 🔴 lance-chave: o choque com o Donnarumma (2:23). Usar só o choque (2–3 s, câmera lenta), nada do Musiala caído com o tornozelo. **Vídeo com restrição de idade** (ver o prompt de download)
65. https://youtu.be/qy3dtrrY32I?t=30 — 0:30–0:55 | 1:15–1:40 — [B3] 🔴 lance-chave: amistoso contra o Leipzig, Musiala sozinho em campo (2:54) e jogadores dos dois times em volta (3:04). Logo do canal no canto superior direito e escudos no inferior esquerdo → recorte (.1,.1,.9,.9); plano aberto, cor fria
66. https://youtu.be/7OkQrErv5sc?t=40 — 0:40–1:05 — [B3] 🔴 a roda de jogadores em volta dele na segunda queda (3:04); logo "AZ40K" no canto superior direito (_TR); depois de ~1:10 entra o texto do Instagram por cima e em ~0:24 há borda com efeito (fora da janela)
67. https://youtu.be/4dEEpLPbddc?t=15 — 0:15–0:55 — [B3, reserva do 65] 🔴 Musiala com a mão no rosto e a comissão em volta; faixa "SCORER" embaixo (recorte); canal com nome enganoso, usar só se o 65 reprovar
68. https://youtu.be/H4mbMBkpifg?t=300 — 5:00–5:45 — [B3] 🔴 melhores momentos oficiais do Bayern no amistoso contra o Leipzig, logo depois do gol do Musiala: conferir se mostram a queda; "TELEKOM CUP" no canto superior direito (_TR)
69. https://youtu.be/EJQdDjCqOao?t=475 — 7:55–8:20 | 16:10–16:35 — [B3/B5] 🟡 Pressetalk do FC Bayern: Rummenigge (~8:12) e Hoeneß (~16:24) de perto, para os momentos em P&B #1 (Hoeneß) e #3 (Rummenigge); "FC BAYERN.TV" no canto superior direito (_TR)
70. https://youtu.be/xnnGFhAdEoA?t=325 — 5:25–5:50 | 16:40–17:05 — [B5] 🟡 Hoeneß no púlpito (FC Bayern), para o P&B #2 ("o Raunes", 5:10) sem repetir o 69; "FC BAYERN.TV" no canto superior direito (_TR)
71. https://youtu.be/YtJ3-dtAJYs?t=195 — 3:15–3:40 — [B5] 🟡 Rummenigge de perto em entrevista do FC Bayern, para "Na Sky, ele disse…" (5:27), logo depois do P&B; selo "LIVE" no canto superior direito (_TR)
72. https://youtu.be/kjSNDXmJm-o?t=490 — 8:10–8:35 — [B5, reserva] 🟡 Rummenigge em close limpo, sem logo
73. https://youtu.be/2nagv1eMuM8?t=195 — 3:15–3:40 | 10:15–10:40 — [B6] 🟡 Kimmich de perto em entrevista do FC Bayern (selo pequeno, _TR)
74. https://youtu.be/l1LaQ9L7MjM?t=75 — 1:15–1:40 | 2:40–3:05 — [B6] 🟡 Kimmich na zona mista depois do jogo contra o Lille, falando do caso (é a imagem da fala, 6:46); marca "BR24Sport" no canto superior esquerdo (_TL)
75. https://youtu.be/QNDbqKYFOeQ?t=0 — 0:00–5:11 — [B6] 🟡 Olise nos primeiros dias no Bayern (FC Bayern; selo, _TR): close dele para a curtida (7:13)
76. https://youtu.be/AUU7wam_8Vk?t=360 — 6:00–6:25 | 12:15–12:40 — [B6] 🟡 Rudi Völler na coletiva da seleção (DFB), close, para "Wohler" (7:19)
77. https://youtu.be/MuwjftlIyVc?t=315 — 5:15–5:40 — [B2] 🟡 Donnarumma de perto em entrevista do Manchester City, para "o choque com o Donnarumma" (2:23); a legenda embutida só aparece mais adiante (~8:09, fora da janela)
78. https://youtu.be/1JCoZzuZ_Bw?t=0 — 0:00–2:30 — [B1] 🟡 freeclips do Bellingham (0:05), apoio curto
79. https://youtu.be/UHlDEk3Ebxw?t=0 — 0:00–4:00 — [B1] 🟡 freeclips do Pedri (0:05), apoio curto
80. https://youtu.be/-BTCMMTOY2g?t=0 — 0:00–0:49 — [B1] 🟡 freeclips do Saka (0:05), apoio curto
81. https://youtu.be/vo9KS-s73r4?t=0 — 0:00–1:00 — [B1, reserva] 🟡 freeclips do Bellingham
82. https://youtu.be/Z1ZTcb3ers4?t=0 — 0:00–3:49 — [B1] 🔴 Alemanha 3x0 Islândia, março de 2021, estreia do Musiala pela seleção (0:37): conferir se mostra a entrada dele; máx. 3 s
83. https://youtu.be/86nSvxxI07k?t=0 — 0:00–3:39 — [B1, reserva] 🔴 Colônia 1x2 Bayern, 2023: o gol do título é do Musiala ("6 títulos", 0:46); conferir se o gol e a comemoração dele estão no vídeo
84. https://youtu.be/naXXXKeFwlQ?t=25 — 0:25–1:15 — [B4] 🟡 Musiala de volta contra o Lille, closes no banco e no gramado (4:53); marca "ELEVEN90" fraca embaixo no centro → recorte (.1,0,.9,.8); se não sumir, reprovar
85. https://youtu.be/cqcqpoWTj3s?t=30 — 0:30–0:55 | 2:05–2:30 — [B2] 🟢 Allianz lotada contra o Real Madrid, abril de 2026 (2:37), torcedor · **apoio curto**
86. https://youtu.be/rNYcIapIys0?t=0 — 0:00–1:00 — [B1, reserva] 🟡 freeclips do Pedri
87. https://youtu.be/k6VUKifJS6k?t=0 — 0:00–2:15 — [B1, reserva] 🟡 freeclips do Saka

### Procurados e descartados (não baixar)
- Quedas: `Zwr7wB8h9_4` (palavras e marca do canal por cima), `cgngDUs12w8` (imagem parada), `ASu74bFjIRc` e `RqsbQranYso` (texto por cima e marca), `x4q65MOOceM` e `c-KMOzXQRwc` (círculo, texto, post e tela dividida), `tAhjr8q2A_E` e `SAxbmgOiPEY` (prints de tweets e legendas), `KYSXDVIJY3Q` e `HS6GUJwEzp0` (agência de notícias).
- Freeclips: `r_V-1r0pKKQ` (brilho e efeitos de cor), `uK8Lxl7ssSw` (filtro forte que deixa a imagem com cara de desenho).
- Pessoas: `Oba59WVIMWg` (reupload com marca "INSIDE"), `JifNt_WDyvY` (Hoeneß com legenda embutida), `NcMvnS3kb6I` (Hoeneß com político), `oVV4q2tUXSk` (quem aparece não é o Olise), `MhSi_1SuXhA` (marca "Courtesy of FIFA" e de canal), `RP-AC5M3XP8` (placar com rostos por cima), `SbWenbxuIzs` (marca "Jamal Musiala 42" no centro), `YwukW5DnnZ4` (logo de canal e placar), `vn2xASjEQ-4` (base filmada de longe, ninguém é reconhecível).
- Notícias e reações (kicker, SPORT1, WELT, BILD, CBS, canais de reação): fora, por ser agência ou TV.

### O que continua sem vídeo próprio
- O jogo contra o Boca (2:09) não tem vídeo do Musiala: usar o 28_1 (Copa de Clubes, closes) com o estádio de Miami (27_1, apoio).
- O conselho reunido (4:02): sem vídeo de dentro; usar a Allianz à noite (07_1/18_1) ou o Musiala de perto, com cor fria.
- Lesão na coxa pela seleção (4:45): Musiala com a camisa da Alemanha (48, 13_1, 26_x), sem lance da lesão.
- Prints que faltam: `images/print_comunicado_bayern.png` (obrigatório) e `images/print_stern.png` (opcional).

## Conferência dos cortes baixados — rodada 2 (44–87, dezembro de 2026)

Conferido em folha de contato (2 s ou 3 s por quadro), detecção de cena e os 4 cantos. Tempos dentro do arquivo baixado
(`footage/cuts/NN_k.mp4`). Recortes no formato (x0,y0,x1,y1): _TR=(0,.12,.88,1), _TL=(.12,.12,1,1), _BR=(0,0,.88,.88),
_C=(.1,.1,.9,.9). As janelas escolhidas ainda passam pela checagem a cada 0,25 s antes da EDL.

**Tema de epilepsia:** toda transição que pisca (cluster de cortes em menos de 1 s) fica fora. Os trechos excluídos estão anotados
em cada corte.

### Reprovados
- **65_2**: atendimento médico de perto, ele no chão.
- **66_1**: imagens em moldura sobre fundo borrado, aberração cromática, logo do canal e print do Instagram por cima.
- **67_1**: sequência de fotos de agência com zoom (não é vídeo) e closes dele no chão.
- **72_1**: documentário com cortes a cada 2–3 s, letreiro "TOR DES JAHRES" e arquivo de 1980. O Rummenigge fica com o 69_1 e o 71_1.
- **77_1**: legenda embutida em inglês em quase tudo (mesmo dentro da janela pedida). Só sobra 16–21 (close na chuva) com recorte
  (.08,0,.92,.84), como reserva.
- **48_1** e **55_1**: muito fracos, ficam só como reserva.

### Musiala (novas janelas boas)
| Corte | Janela | O que mostra | Recorte / observação |
|---|---|---|---|
| 44_1 | 6.2–31.4, 44–50.6, 52–56.7 | closes, abraço no Gnabry, comemoração com Davies e Mané | sem marca; excluir 0–3, 108–133 e as piscadas 33.4–35, 39.2–40, 42.7–43.4, 50.6–52, 56.7–57.1 |
| 45_1 | 8.6–19.3, 146.3–159.5, 187.2–197.7 | closes com Davies, Gnabry e Sané | excluir 0–8.6, 197.7+ e piscadas 81.6–83.7, 121.9–124.8, 144.1–144.7, 172.4–173 |
| 46_1 | 9.2–10.4 | com a Meisterschale ao lado de Coman e Müller ("6 títulos") | (0,.12,.88,.88); curto, esticar em câmera lenta |
| 47_1 | 8.2–51.3, 55.7–76.4 | twixtor (câmera lenta pronta) | _BR; mesmo jogo do 44_1, sem repetir o momento |
| 49_1 | 0–6.9 | comemorando o título em Colônia com a torcida | _TR; excluir 32–35, 54.8–64 |
| 51_1 | ~11.5–13.2 | o Kimmich abraçando a cabeça dele (para a fala do Kimmich) | (0,.12,.88,.88) |
| 52_1 | 6.9–17.5 | gol na Champions e comemoração em close | 17.5+ é outro jogo |
| 53_1 | 0–15.5 | contra o Real Madrid, 2024, e com o Kroos | _TL (🔴) |
| 56_1 / 56_2 | 26.1–32.6 / 0.7–13.5 | entrevista no sofá, close de frente | _TR; excluir as cartelas de pergunta |
| 57_1 | 0–33 | de terno na coletiva, plano fixo | _TR; bom para diagnóstico e contrato |
| 58_1 | 0–33 | coletiva da seleção, sem marca | seleção (0:37, 4:45) |
| 59_1 / 59_2 | 10.8–30.4 / 23.8–28.9 | no CT do Bayern com o apresentador da BBC | _C; excluir o apresentador falando para a câmera |
| 60_2 | 19.8–33 | podcast, ouvindo e rindo | sem logo |
| 61_1 | 21.8–23.6, 32.7–35.3 | close; com o Olise em 54–56.1, 93.5–97.3, 132–135.3 | _TR; excluir todas as cartelas do jogo |
| 62_1 | ~204–222 | no treino, atrás do Tah, reconhecível (conferido em 216) | _TR; apoio de "treinou normalmente" (3:56) |
| 64_1 | 0–3.5 | o choque com o Donnarumma, filmado da arquibancada, de longe | não usar 3.5+ (ele no chão de perto) |
| 65_1 | 0–11, 26–31 | andando sozinho e cedendo (de longe); a roda de jogadores | _C; cor fria e dessaturada; excluir 11–26 |
| 68_1 | 0–6, 19.8–24.3 | entrando no amistoso contra o Leipzig; de perto ao lado do 36 | (.06,.12,.94,1); não mostra a queda |
| 82_1 | 197.9–206.6 | estreia pela seleção (camisa 8 entrando) | _TL (🔴), máx. 3 s |
| 83_1 | 62.5–65.6 | gol do título em Colônia, comemorando de costas (42) | (0,.1,.9,1) (🔴) |
| 83_1 | 133.7–142.6, 193.2–211 | entrevista de boné depois do título (Sky) | (0,.1,.9,1); nada depois de 212 |
| 84_1 | 34–39 | de volta contra o Lille: conduzindo e close de perfil | (.1,0,.9,.78) tira a marca "ELEVEN90"; máx. 4 s |

### Pessoas citadas (apoio curto, só quando o nome é falado)
| Pessoa | Corte | Janela | Recorte |
|---|---|---|---|
| Hoeneß (P&B #1 e #2) | 69_2 | 0–33 (coletiva) | (0,.12,.88,1) |
| Hoeneß | 70_1 / 70_2 | 12.7–33 / 0–17 (púlpito) | recorte do topo; 70_2 depois de 17.3 é plateia |
| Rummenigge (P&B #3) | 69_1 | 0–33 (coletiva) | (0,.12,.88,1) |
| Rummenigge ("Na Sky…") | 71_1 | 0–19.3 (close em estúdio) | (0,.12,.88,1) |
| Kompany | 57_2 | 4–33 | _TR |
| Kimmich | 73_1 / 73_2 | 0–20.2 / 12.4–26.7 (close) | (0,.12,.88,1) |
| Kimmich (zona mista do Lille, 6:46) | 74_1 / 74_2 | 0–33 / 0–9.5 e 13–33 | _TL |
| Olise (7:13) | 75_1 | 192–198, 213–219, 279–285 | (0,.1,.9,1); conferir a 0,25 s; também 61_1 |
| Völler (7:19) | 76_1 / 76_2 | 0–33 | leve zoom central |
| Donnarumma (2:23) | 77_1 | 16–21 (reserva) | (.08,0,.92,.84) |
| Bellingham (0:05) | 78_1 | 90.5–94.9, 111.5–116.2 | (0,.1,.9,1); reserva 81_1 2.1–6.3 |
| Pedri (0:05) | 79_1 | 83.6–89.4, 119.4–123.8 | (.1,.1,1,1); nada depois de 134; reserva 86_1 0–6.6 |
| Saka (0:05) | 87_1 | 11.7–14.7 (melhor), 8.4–11.7 | (0,.1,.9,1) |
| Saka (reserva) | 80_1 | 34.2–36.95 | o resto do vídeo pisca: fora |

### Estádios e apoio
- 63_1 0.1–24 (estádio do Lille vazio e túnel); 63_2 aquecimento em Lille (Musiala não reconhecível).
- 85_1 (Allianz lotada contra o Real) e 85_2 (mosaico), torcedor, 0–33.

### Prints
- `images/print_comunicado_bayern.png`: print do site do FC Bayern ("Conversas construtivas com a direção de Musiala"), enviado
  pelo Rafa. Entra com zoom e marca-texto no exame de 22 de abril de 2025 (depois da renovação de fevereiro de 2025) e na
  continuação das negociações.
- `images/print_stern.png` continua sem print (era opcional).
