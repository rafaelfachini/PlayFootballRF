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
