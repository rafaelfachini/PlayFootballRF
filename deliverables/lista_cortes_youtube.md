# Cortes do YouTube — Garnacho: como um ponta fominha destruiu a própria carreira

Para o outro computador: `python3 -m pip install -U yt-dlp` (com ffmpeg no PATH) e depois `python3 scripts/baixar_cortes.py`.
O script lê esta lista, baixa só os trechos (com 4 s de folga em cada ponta) em `footage/cuts/NN_k.mp4` e grava `footage/cuts/manifest.json`. Em seguida, `python3 scripts/baixar_fotos.py` baixa as fotos livres (Wikimedia Commons). Depois é só fazer commit de `footage/cuts/` e `images/` nesta branch (`git add -f`, porque as pastas estão no .gitignore).

Os tempos foram conferidos pelas miniaturas automáticas do YouTube (a 25%, 50% e 75% do vídeo), com janela de ~25 s em volta de cada uma. Vídeos curtos (até ~4 min) vêm inteiros, e o trecho é escolhido na montagem.
**Vídeos e imagens predominantemente do Garnacho** (pedido do Rafa para este vídeo): ele aparece em quase todas as cenas. Estádios, Cristiano, técnicos e companheiros entram só como apoio curto (máx. 2–3 s, marcados abaixo) e só quando a fala cita alguém; no resto do tempo, o Garnacho continua na tela com o card do nome por cima.
A ordem segue a do roteiro (bloco entre colchetes).
Legenda: **TV** = imagem de transmissão (máx. 3 a 5 s por uso, em câmera lenta, com zoom ou texto por cima) · **FIFA** = mesma regra, sempre com gráfico por cima · **logo** = cortar ou dar zoom para esconder a marca no canto · **recortar** = há texto ou botão de terceiros na imagem, que precisa sair com zoom ou recorte (se não der, não usar o trecho).

01. https://youtu.be/BY7uc0ppNvA?t=65 — 1:05–1:30 | 2:25–2:50 | 3:40–4:05 — [B1/B10] Rams Park lotado antes de Galatasaray x Aston Villa: luzes apagadas, estádio vermelho, cerimônia da Champions no gramado (vídeo de torcedor) · **apoio curto, máx. 2–3 s**
02. https://youtu.be/XpDaVA9nuDI?t=120 — 2:00–2:25 | 4:10–4:35 | 6:20–6:45 — [B1/B10] Emery na coletiva depois do jogo em Istambul, close: "os melhores pra estar aqui são os que vieram" (logo Beanyman no canto superior direito) · **apoio curto, máx. 2–3 s**
03. https://youtu.be/7nstavtGBdA?t=0 — 0:00–3:39 — [B1/B4/B10] bicicleta contra o Everton de todos os ângulos, Garnacho comemorando com a torcida (Man Utd; logo)
04. https://youtu.be/xkvlhwqNPNY?t=0 — 0:00–2:35 — [B4] gol da vitória do Garnacho contra o Fulham nos acréscimos e a festa (Man Utd; logo)
05. https://youtu.be/tw2m_HLBh3g?t=0 — 0:00–2:38 — [B1/B7] Garnacho na primeira entrevista pelo Chelsea, close (Chelsea; legenda embutida embaixo: recortar)
06. https://youtu.be/JvI9Ooz218s?t=0 — 0:00–2:20 — [B2/B10] Garnacho criança no Atlético contra o Real Madrid sub-12 (logo; depois de 2:20 é vinheta do canal)
07. https://youtu.be/bHx--kGaoG4?t=0 — 0:00–1:30 — [B2] Garnacho no sub-14 do Atlético, close com a camisa (logo; vinheta depois de 1:30)
08. https://youtu.be/W8QzGIAK4gU?t=85 — 1:25–1:50 | 3:00–3:25 | 4:40–5:05 — [B2/B4] "Um dia na vida" do Garnacho no United: close sorrindo, assinando o contrato e abraçado com a família no gramado de Old Trafford (Man Utd; logo)
09. https://youtu.be/HEqP82UnGXs?t=75 — 1:15–1:40 | 4:05–4:30 — [B2] final da FA Youth Cup em Old Trafford: torcida lotada e Garnacho em close (FA Cup)
10. https://youtu.be/gzL2idD_y3A?t=0 — 0:00–0:15 — [B2] torcida aplaude a estreia do Garnacho contra o Chelsea em Old Trafford (vídeo de torcedor)
11. https://youtu.be/QRDxK2c6X7o?t=0 — 0:00–2:02 — [B2] Real Sociedad 0x1 United: Cristiano dá o passe e Garnacho marca o primeiro gol (Man Utd; logo)
12. https://youtu.be/Khbf986Xt7g?t=35 — 0:35–0:55 — [B2] abraço do Cristiano no Garnacho depois do primeiro gol (logo "United Daily" no canto: recortar)
13. https://youtu.be/cXxAEVVE8dI?t=0 — 0:00–2:36 — [B2/B6] Bruno Fernandes na entrevista depois do jogo: "no começo ele não tinha a melhor atitude" (TV)
14. https://youtu.be/-_BWG_6cUcI?t=0 — 0:00–4:11 — [B2/B3] a temporada de revelação do Garnacho no United, gols e comemorações (Man Utd; logo; usar só os trechos com o Garnacho)
15. https://youtu.be/1XiE9BcNws8?t=0 — 0:00–1:55 — [B3] Cristiano na entrevista ao Piers Morgan, close (tarja TalkTV embaixo e logo no canto: recortar) · **apoio curto, máx. 2–3 s**
16. https://youtu.be/pxjtMJpHr10?t=380 — 6:20–6:45 | 9:35–10:00 — [B3/B6] treino do United: Garnacho brincando no campo; Bruno e Casemiro juntos (Man Utd; logo)
17. https://youtu.be/9SpJfjyr2Rs?t=0 — 0:00–0:34 — [B4] gol vencedor do Puskás 2024 (FIFA)
18. https://youtu.be/XQERmwj6uNQ?t=0 — 0:00–3:57 — [B4] Garnacho na final da Copa da Inglaterra contra o City: closes e o gol (FA Cup; logo)
19. https://youtu.be/kIL296fz8VM?t=320 — 5:20–5:45 | 16:25–16:50 — [B4] festa do título em Wembley (FA Cup; conferir se o Garnacho aparece; se não, usar só como apoio de 2 s)
20. https://youtu.be/R1x8Fhgk-d0?t=0 — 0:00–2:32 — [B5] Garnacho treinando com Messi e Lautaro na Argentina, em Miami (logo Beanyman)
21. https://youtu.be/1u-pffAZHi4?t=0 — 0:00–2:00 — [B5] estreia do Garnacho pela Argentina, closes (logo HDB; vinheta depois de 2:00)
22. https://youtu.be/NqBLcCeSxcs?t=10 — 0:10–0:34 — [B5] Garnacho imita a comemoração do Cristiano na placa de publicidade contra o West Ham (placar no canto; texto embutido antes de 0:10)
23. https://youtu.be/WUw2HBxXDk8?t=0 — 0:00–3:46 — [B5] vestiário da Argentina campeã da Copa América 2024 (vídeo vertical com logo CSPN: recortar; conferir onde o Garnacho aparece)
24. https://youtu.be/yPWHyg0ej24?t=0 — 0:00–2:12 — [B6] gol contra o Leicester e Garnacho sem comemorar (vídeo de torcedor; logo no canto superior direito e texto embaixo: recortar)
25. https://youtu.be/JtW_5wmyoNA?t=195 — 3:15–3:40 | 4:55–5:20 — [B6] primeiro treino do Amorim no United: close e no campo (Man Utd; logo) · **apoio curto, máx. 2–3 s**
26. https://youtu.be/TymjE9cRrXI?t=0 — 0:00–2:52 — [B6] United 3x2 Ipswich: entrada dos times e o United com dez (TV curto; logo TNT) · **apoio curto, máx. 2–3 s**
27. https://youtu.be/eQ2YNMALzIY?t=0 — 0:00–1:35 — [B6] Garnacho substituído contra o Ipswich passa reto pelo banco e vai pro túnel (vídeo de torcedor; logo)
28. https://youtu.be/JuLiN5djlFQ?t=0 — 0:00–0:06 — [B6] Cristiano saindo pro túnel antes do fim contra o Tottenham (vídeo de torcedor) · **apoio curto, máx. 2–3 s**
29. https://youtu.be/9KP9TIxre7k?t=0 — 0:00–1:58 — [B7] final da Liga Europa em Bilbao: taça, jogo e torcida do Tottenham (Man Utd; logo) · **apoio curto, máx. 2–3 s**
30. https://youtu.be/Lgf6QCtKG44?t=0 — 0:00–1:23 — [B7] Garnacho na final de Bilbao: dribles, close e a medalha de vice (TV)
31. https://youtu.be/VHCgQo1poeg?t=285 — 4:45–5:10 | 14:40–15:05 — [B8] coletiva do Chelsea: Garnacho em close (14:40); Maresca (4:45) só como apoio curto, máx. 2–3 s (Chelsea)
32. https://youtu.be/QXzOiHA-zbU?t=20 — 0:20–0:45 | 1:05–1:30 — [B8] treino do Chelsea (Chelsea; logo; conferir em qual trecho o Garnacho aparece)
33. https://youtu.be/h7MeBsgfEH8?t=0 — 0:00–2:24 — [B8] primeiro gol do Garnacho pelo Chelsea, contra o Sunderland: closes de cabelo descolorido (logo no canto superior direito)
34. https://youtu.be/Vhb5PfQbnS4?t=135 — 2:15–2:40 | 4:40–5:05 | 7:05–7:30 — [B8] Chelsea 0x1 United em Stamford Bridge: usar só os trechos com o Garnacho; Palmer e Bruno só como apoio (Chelsea; TV curto)
35. https://youtu.be/brMCU4NHSZg?t=0 — 0:00–0:50 — [B8] Palmer dando bronca no Garnacho depois do gol do United (vídeo de torcedor; botão de inscrição depois de 0:50)
36. https://youtu.be/uSxjTJ0lAdo?t=150 — 2:30–2:55 | 5:10–5:35 | 7:50–8:15 — [B8] Garnacho sozinho na coletiva da Champions pelo Chelsea, close (logo MightyBlues no canto superior direito)
37. https://youtu.be/spJ-RMxUhSM?t=380 — 6:20–6:45 | 12:50–13:15 — [B8/B10] Garnacho em close na "Big Interview" da Premier League (repostagem com logo no canto e texto "The Big Interview" em 12:58: recortar)
38. https://youtu.be/QCYvzK2JRJ0?t=50 — 0:50–1:15 | 2:40–3:05 — [B8/B10] Garnacho num treino da Pro:Direct com garotos, close sorrindo (logo pequeno no canto superior direito)
39. https://youtu.be/6HaHNYjnghE?t=0 — 0:00–1:58 — [B9] final da Copa de 2026: Espanha 1x0 Argentina (FIFA) · **apoio curto, máx. 2–3 s**
40. https://youtu.be/zaPb7paWcgs?t=0 — 0:00–2:47 — [B10] Garnacho chega ao Aston Villa: close e aperto de mão com o Emery (Aston Villa)
41. https://youtu.be/VZcvz3MWsq8?t=0 — 0:00–2:51 — [B10] Garnacho de camisa 17 no primeiro jogo pelo Villa (botões de inscrição na direita: recortar)
42. https://youtu.be/mpmV1un7iAo?t=0 — 0:00–2:26 — [B10] Coliseum Alfonso Pérez, estádio do Getafe, e a torcida (Getafe) · **apoio curto, máx. 2–3 s**

## Descartados na conferência (não baixar)
Compilações com texto, emojis ou botões por cima (Spy Football `g-hZuPsz2k8`/`9vKg6y0J2dI`, Fotbolera `K0YvSCdKud4`, `AJHJGyy6kPg`, `vT_mzpqpquw`, `P1umi-5G3k0`), estúdio da Sky (`RmNUNRulvRQ`), vlogs em selfie (`QLSORVDuhvY`, `C_7q8Pm68eU`), vídeo vertical com legenda (`EdPFOXzo-cs`), Cristiano pela seleção (`861w5Y0ydGE`) vídeo de reação (`i8CCSnFPAwI`), entrevista só com o Mainoo (`jVdmG-sDFV0`), jogo da Argentina só em plano aberto (`9koToz-sC38`) e clipes de apoio sem o Garnacho, retirados para ele predominar (`garyiJqcnyQ`, `E1bo_2v1p7o`, `cMy0vVSKXw4`, `M7w8hO_x000`, `k2uwzeM15kQ`, `bsl33855tE0`).

## Prints para capturar (não são vídeos)
Salvar em `images/` com estes nomes (PNG, tela cheia, sem barra do navegador):
- `print_instagram_idolo.png`: post do Garnacho depois do primeiro gol (novembro de 2022), com a foto ao lado do Cristiano e o agradecimento ao "ídolo"
- `print_comentario_vini.png`: o comentário do Garnacho no post do Vini Jr. (maio de 2024): "melhor jogador do mundo"
- `print_foto_messi.png`: a foto do Garnacho abraçado com o Messi depois da final da Copa América 2024
- `print_irmao_leoes.png`: o post do irmão do Garnacho na noite da final de Bilbao ("jogado aos leões")
- Opcionais: `print_the_sun_lideres.png` (matéria do The Sun sobre os líderes do vestiário), `print_daily_mail_rezar.png` (matéria do Daily Mail com o "é melhor rezar"), `print_lista_argentina.png` (lista final da Argentina para a Copa de 2026)
