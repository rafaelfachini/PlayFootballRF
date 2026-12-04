# Cortes do YouTube — Garnacho: como um ponta fominha destruiu a própria carreira

Para o outro computador: `python3 -m pip install -U yt-dlp` (com ffmpeg no PATH) e depois `python3 scripts/baixar_cortes.py`.
O script lê esta lista, baixa só os trechos (com 4 s de folga em cada ponta) em `footage/cuts/NN_k.mp4` e grava `footage/cuts/manifest.json`. Em seguida, `python3 scripts/baixar_fotos.py` baixa as fotos livres (Wikimedia Commons).

**Revisão 2 (sem marca d'água e com menos risco de direitos autorais).** Saíram todos os vídeos com logo de canal, bug de TV, placar,
legenda embutida, botão de inscrição ou marca de programa de edição. Saíram também todos os vídeos de transmissão
(Premier League, UEFA, FIFA, Copa da Inglaterra) e de canal oficial com logo. Os cantos foram conferidos em miniaturas ampliadas;
depois do download, conferir de novo (ver `deliverables/prompt_download.md`).
Avaliação de risco de cada tipo de fonte: `deliverables/direitos_autorais.md`.

Legenda de risco:
- 🟢 **baixo** — filmado da arquibancada ou da beira do campo por torcedor, ou vídeo de banco de imagens livre. Esse tipo de vídeo
  quase nunca está no Content ID. Usar trechos curtos e sempre com narração e card por cima.
- 🟡 **médio** — imagem de transmissão republicada como "no copyright" ou "scenepack" (o rótulo não vale: os direitos continuam com
  a liga ou a emissora) e entrevista de canal oficial de clube. **Máx. 3–4 s por uso**, em câmera lenta, com zoom e card por cima,
  e no máximo 2 usos por fonte no vídeo.
- 🔴 **alto** — transmissão oficial, só nos 3 lances-chave aprovados pelo Rafa (opção 3): **2–3 s por uso, no máximo 2 usos por fonte**,
  câmera lenta, sem o áudio original, recorte de ~12% para tirar escudo e placar dos cantos, e card por cima. É provável que gere
  reivindicação do Content ID (perde a monetização desse vídeo ou o trecho precisa ser cortado no Studio); por isso o vídeo sobe
  primeiro como não listado.

A ordem segue a do roteiro (bloco entre colchetes). **Apoio curto** = não mostra o Garnacho, máx. 2–3 s.

01. https://youtu.be/BY7uc0ppNvA?t=65 — 1:05–1:30 | 2:25–2:50 — [B1/B10] 🟢 Rams Park lotado antes de Galatasaray x Aston Villa: luzes apagadas e estádio vermelho (torcedor) · **apoio curto**
02. https://youtu.be/zaPb7paWcgs?t=30 — 0:30–0:55 | 1:15–1:40 | 1:55–2:20 — [B1/B10] 🟡 primeira entrevista do Garnacho pelo Aston Villa: close, aperto de mão com o Emery e o Garnacho comemorando (canal oficial do Villa, sem logo na tela)
03. https://youtu.be/gzL2idD_y3A?t=0 — 0:00–0:15 — [B2] 🟢 torcida aplaude a estreia do Garnacho contra o Chelsea em Old Trafford (torcedor)
04. https://youtu.be/K_GBAVduhO4?t=0 — 0:00–0:09 — [B2/B5] 🟡 Garnacho conversa com o Cristiano na comemoração, em close (imagem de transmissão republicada: máx. 3 s)
05. https://youtu.be/uIP0aTVXja4?t=0 — 0:00–0:10 — [B2/B4] 🟢 Garnacho de colete laranja aquecendo na beira do campo, torcida cantando o nome dele (torcedor)
06. https://youtu.be/G2yMfdtAT9s?t=0 — 0:00–0:35 — [B4] 🟢 aquecimento do United em Old Trafford com a torcida gritando (torcedor; jogadores pequenos: usar como plano aberto)
07. https://youtu.be/GUzmiDDpM0M?t=0 — 0:00–0:15 — [B4] 🟢 aquecimento em Old Trafford visto da arquibancada (torcedor; plano aberto)
08. https://youtu.be/X_MKGZcb7CQ?t=0 — 0:00–0:22 — [B4/B6] 🟢 Old Trafford antes do jogo, chuva e arquibancada (torcedor; plano aberto)
09. https://youtu.be/qmPDN_imLAQ?t=0 — 0:00–0:48 — [B3/B4] 🟡 Garnacho em close e em jogadas contra o Barnsley (scenepack de transmissão: trechos de até 3–4 s)
10. https://youtu.be/sx9fa8XOLN4?t=0 — 0:00–0:17 | 0:26–0:42 — [B3/B6] 🟡 Garnacho contra o Barnsley, outros ângulos (scenepack; pular 0:18–0:25, que tem placar)
11. https://youtu.be/epb1F9i-4pk?t=0 — 0:00–0:32 — [B4/B8] 🟡 closes do Garnacho em 4K (scenepack; depois de 0:32 há texto)
12. https://youtu.be/gkOpkrF5JOE?t=0 — 0:00–0:23 — [B5/B8] 🟡 Garnacho em câmera lenta, closes (scenepack)
13. https://youtu.be/y7cB5E2jIys?t=0 — 0:00–0:05 — [B10] 🟡 close do Garnacho (scenepack de 5 s)
14. https://youtu.be/un4KDO7K-fE?t=0 — 0:00–0:09 — [B6] 🟢 gol do Garnacho contra o Leicester visto da arquibancada de Old Trafford (torcedor)
15. https://youtu.be/JZN9WCm_10s?t=0 — 0:00–0:21 — [B6] 🟢 Garnacho substituído saindo pela lateral em Old Trafford (torcedor, Stretford End)
16. https://youtu.be/eWj9S_zHjDU?t=0 — 0:00–0:20 — [B6] 🟢 outra substituição do Garnacho, ele caminhando para o banco (torcedor; outro jogo, não usar logo depois do 15)
17. https://youtu.be/JuLiN5djlFQ?t=0 — 0:00–0:06 — [B6] 🟢 Cristiano saindo pro túnel antes do fim contra o Tottenham (torcedor) · **apoio curto**
18. https://youtu.be/M7w8hO_x000?t=0 — 0:00–0:40 — [B7] 🟢 torcida do United cantando em Bilbao na véspera da final (torcedor) · **apoio curto**
19. https://youtu.be/TV_38ABcfmk?t=0 — 0:00–0:21 — [B8] 🟢 Garnacho bate pênalti pelo Chelsea e a torcida canta o nome dele (torcedor; ele aparece pequeno: zoom leve)
20. https://youtu.be/JaQZ0i_AKGA?t=0 — 0:00–0:11 — [B9/B10] 🟢 silhueta de torcedores aplaudindo no estádio (banco de imagens livre) · **apoio curto**
21. https://youtu.be/QRDxK2c6X7o?t=40 — 0:40–1:30 — [B2] 🔴 primeiro gol do Garnacho, Real Sociedad 0x1 United, com o passe do Cristiano (canal do Man Utd; escudo no canto superior direito e placar no superior esquerdo: recortar). Usar 2–3 s do passe e chute e 2 s da comemoração
22. https://youtu.be/7nstavtGBdA?t=0 — 0:00–0:30 | 1:40–2:00 — [B4] 🔴 bicicleta contra o Everton (0:00–0:30) e o Garnacho comemorando com a torcida em close (1:49) (canal do Man Utd; escudo pequeno no canto superior direito: recortar). Usar 3 s do chute em câmera lenta e 2 s da comemoração
23. https://youtu.be/XQERmwj6uNQ?t=0 — 0:00–3:57 — [B4] 🔴 Garnacho na final da Copa da Inglaterra contra o City, câmera só nele: o gol e closes (canal da FA Cup; conferir os cantos). Usar 2–3 s do gol e 2 s de close

## Revisão 3 (dezembro de 2026): mais Garnacho e as pessoas citadas em vídeo

Pedido do Rafa depois da primeira prévia: freeclips, entrevistas e closes do Garnacho predominando desde o começo, no máximo 5% de
fotos e as pessoas citadas aparecendo em entrevistas. Os cortes 09, 10 (0:00–0:17), 11 e 12 acima ainda não foram baixados e
continuam valendo. Highlights e scenepacks entram com **no máximo 4 s por uso**. **Recorte** = o montador corta os cantos/a faixa
indicada (bug de TV, placar, logo de canal ou texto); se não der para esconder, o trecho não é usado.

24. https://youtu.be/0r77NrVZTqU?t=0 — 0:00–0:05 — [todos] 🟡 closes do Garnacho em 4K: continência, de costas com o Cristiano (camisa 49 e 7), comemorando na arquibancada
25. https://youtu.be/4mcG67hfEXU?t=0 — 0:00–0:06 — [B2/B4] 🟡 Garnacho faz o "siuu" em Old Trafford (4K)
26. https://youtu.be/iqN5i6ZMRWw?t=0 — 0:00–4:05 — [todos] 🟡 Garnacho comemorando com Mount, Hannibal e Martial na Copa da Liga, closes (sem logo)
27. https://youtu.be/yRHycKWMdmE?t=0 — 0:00–0:45 — [todos] 🟡 Garnacho de agasalho em Old Trafford, de costas "GARNACHO 17", close (recorte: placar no canto em ~0:33)
28. https://youtu.be/LBUJeuhPUxo?t=0 — 0:00–0:05 — [B4] 🟡 bicicleta contra o Everton, câmera atrás (só até 0:05; depois vira o Cristiano)
29. https://youtu.be/2BHceUGqp64?t=0 — 0:00–0:46 — [todos] 🟡 Garnacho comemorando com a camisa, substituição com o Ten Hag e close do Garnacho de agasalho de goleiro (recorte: bug pequeno nos cantos)
30. https://youtu.be/4p7oYd72Hmg?t=0 — 0:00–0:50 — [todos] 🟡 Garnacho mostrando a camisa 49, substituição com o Ten Hag, close (recorte: placar e logo nos cantos)
31. https://youtu.be/S-ZYzEUZoRs?t=0 — 0:00–0:20 — [B2] 🟡 Garnacho jovem (49) arrancando e comemorando sem camisa (recorte: placar e logo nos cantos)
32. https://youtu.be/wVYZVwqeDNw?t=0 — 0:00–0:52 — [todos] 🟡 Garnacho apontando em campo e em entrevistas sorrindo (recorte: texto "full scenepack link" no canto inferior direito)
33. https://youtu.be/h2uofQjN_zE?t=0 — 0:00–0:07 — [B4/B6] 🟡 Garnacho comemorando entre os fotógrafos (recorte: placar no canto superior esquerdo)
34. https://youtu.be/an6xpMVCLm0?t=0 — 0:00–0:12 — [B2] 🟡 Garnacho jovem (camisa 2021/22) faz gol e o "siuu" em Old Trafford
35. https://youtu.be/MxU2ml56fCc?t=0 — 0:00–0:28 — [todos] 🟡 Garnacho comemorando de braços abertos, sem camisa na placa (recorte: placar e logo; pular a faixa de nome em ~0:30–0:40)
36. https://youtu.be/wWlhS-z5VOI?t=0 — 0:00–0:12 — [B6] 🟡 Garnacho sentado no gramado sorrindo (recorte: placar e logo nos cantos)
37. https://youtu.be/dtGFyBg2KAw?t=0 — 0:05–0:15 — [B10] 🟡 Garnacho no banco do Aston Villa esperando para entrar (placa de substituição)
38. https://youtu.be/OA-Ohn0PAcI?t=0 — 0:10–0:50 — [B6] 🟢 Garnacho pulando a placa e comemorando com a torcida, filmado da arquibancada perto da bandeirinha (torcedor)
39. https://youtu.be/Vpf6UgMmG08?t=0 — 0:00–0:33 — [B4] 🔴 o gol do Garnacho na final da Copa da Inglaterra contra o City e o close dele (canal da FA Cup: no lugar do 23 em "ele abre o placar", que mostrava um chute para fora). Usar 2–3 s do gol em câmera lenta
40. https://youtu.be/RWVCOQ_vxF8?t=15 — 0:15–0:30 | 0:55–1:10 — [B7] 🟡 final de Bilbao: o Garnacho entrando no segundo tempo (placa) e agachado no gramado no apito final (recorte: texto no canto superior esquerdo e o placar embaixo)
41. https://youtu.be/V1X2s2BiHXc?t=30 — 0:30–1:50 — [B6] 🟢 United x Ipswich filmado da arquibancada: o Garnacho substituído saindo e indo direto pro túnel (torcedor; conferir que é o jogo certo, 26/02/2025)
42. https://youtu.be/4H2kKnOYPuA?t=20 — 0:20–1:30 — [B5] 🟡 o vídeo da comemoração da Copa América em que acusaram o Garnacho de ignorar o Messi, e a resposta (recorte: logo "OLD STUFF 1961" no canto superior direito)
43. https://youtu.be/1ICnRLK4740?t=20 — 0:20–1:50 — [B8/B10] 🟡 entrevista do Garnacho na zona mista pelo Chelsea, close (TNT Sports, sem logo na imagem)
44. https://youtu.be/RtAi9UsJ9Zw?t=10 — 0:10–1:00 — [B8] 🟡 outra entrevista do Garnacho pelo Chelsea, close (TNT Sports)
45. https://youtu.be/qexN22FNbz8?t=90 — 1:30–5:30 — [B8/B10] 🟡 coletiva do Garnacho pelo Chelsea na Champions, close sorrindo
46. https://youtu.be/7Oi7E5spPRU?t=20 — 0:20–1:40 — [B5] 🟡 Garnacho treinando com o Messi na Argentina (recorte: logo "BEANYMAN" no canto superior direito)
47. https://youtu.be/MUn8eKpfpOM?t=15 — 0:15–0:55 — [B5] 🟡 Messi, Garnacho e Lisandro treinando em Miami antes da Copa América (recorte: logo no canto superior direito)
48. https://youtu.be/7sdFeqzwMoY?t=60 — 1:00–4:30 — [B3/B10] 🟡 o Cristiano na entrevista ao Piers Morgan, novembro de 2022 (recorte central: tirar a faixa "TalkTV" de baixo e o logo do canto superior direito)
49. https://youtu.be/-AvTCYYs9t8?t=180 — 3:00–12:00 — [B1/B2/B3] 🟡 entrevista do Cristiano pelo United à Sky Sports (2021), close, sem logo
50. https://youtu.be/4W6yudcMVfE?t=120 — 2:00–3:40 — [B2] 🟡 primeira entrevista do Cristiano na volta ao United, fundo branco (recorte: escudo no canto superior direito)
51. https://youtu.be/55U2mLxARC4?t=210 — 3:30–7:00 — [B3/B10] 🟡 o Cristiano no próprio canal (UR · Cristiano), rindo e falando (recorte: logo "UR" no canto superior direito)
52. https://youtu.be/qkUG5G7Mx4o?t=0 — 0:00–0:05 — [B2/B6] 🟡 Cristiano sério pelo United, close (4K)
53. https://youtu.be/m1xLo6hbYxU?t=10 — 0:10–0:35 — [B3] 🟡 Cristiano dando entrevista pelo United na Champions
54. https://youtu.be/xozoXqLXolM?t=0 — 0:00–0:44 — [B2/B4] 🟡 Cristiano jovem pelo United dando entrevista, close
55. https://youtu.be/pwIIN4oeGzw?t=70 — 1:10–1:50 — [B3] 🟡 entrevista do Dalot, close (recorte: escudo no canto superior direito)
56. https://youtu.be/HySUP9VhwD4?t=20 — 0:20–2:20 — [B3] 🟡 entrevista do Lisandro Martínez, close
57. https://youtu.be/9212nxRqB-4?t=120 — 2:00–4:00 — [B3/B6] 🟡 entrevista do Casemiro, close sorrindo (recorte: marca "nicosarante" no canto superior direito)
58. https://youtu.be/RaNSQfZcZ9U?t=110 — 1:50–2:20 — [B6] 🟡 Casemiro com o elenco do United (recorte: escudo no canto superior direito; pular trechos com legenda)
59. https://youtu.be/DCXIWtj9x1s?t=10 — 0:10–1:20 — [B2/B6] 🟡 entrevista do Bruno Fernandes à Sky, close
60. https://youtu.be/VA43HriKq7I?t=40 — 0:40–3:00 — [B6] 🟡 outra entrevista do Bruno Fernandes pelo United (recorte: placar no canto inferior esquerdo)
61. https://youtu.be/tXceGR7Bpto?t=30 — 0:30–3:00 — [B6/B7] 🟡 coletiva do Rúben Amorim como técnico do United
62. https://youtu.be/DRPRQmq9_bA?t=120 — 2:00–7:00 — [B6] 🟡 o Amorim falando do jantar que o Garnacho vai pagar depois da saída pelo túnel (coletiva, Sky News)
63. https://youtu.be/1L_R0MB2W5A?t=30 — 0:30–2:30 — [B8] 🟡 entrevista do Cole Palmer à Sky (recorte: placar no canto inferior esquerdo)
64. https://youtu.be/XKgt1N146mM?t=15 — 0:15–1:30 — [B5] 🟡 o Di María falando, close (documentário; recorte: texto pequeno no canto superior esquerdo)
65. https://youtu.be/3LserxF6R6U?t=90 — 1:30–4:00 — [B8] 🟡 coletiva do Enzo Maresca pelo Chelsea (recorte: logo "MIGHTY BLUES" no canto superior direito)
66. https://youtu.be/zd-v1YO0eQA?t=90 — 1:30–5:00 — [B10] 🟡 coletiva do Unai Emery depois de Galatasaray x Aston Villa
67. https://youtu.be/ciOfU8f1V-I?t=300 — 5:00–6:00 — [B4] 🟡 Paul Scholes caminhando e conversando (The Overlap; recorte: logo pequeno no canto superior esquerdo) · **apoio curto**

68. https://youtu.be/EqPHFn2clCY?t=0 — 0:00–0:22 — [todos] 🟡 closes do Garnacho pelo United em 4K, olhando para a torcida (recorte: placar no canto superior esquerdo e logo no direito)
69. https://youtu.be/49Cb5Y3qbBU?t=0 — 0:00–0:40 — [todos] 🟡 scenepack: arrancada com a camisa vermelha, com o Ten Hag na beira do campo e close de camisa verde (recorte: logos e placar nos cantos)
70. https://youtu.be/EYyCBmu-ccY?t=0 — 0:00–1:02 — [todos] 🟡 closes do Garnacho em câmera lenta (twixtor): camisa verde-limão, de braços erguidos (recorte: bugs nos cantos)
71. https://youtu.be/6QSBOEyAnQo?t=0 — 0:00–0:05 — [B2] 🟡 close do Garnacho em Real Sociedad x United, com o Cristiano logo atrás (só até 0:04; em 0:05 entra a faixa "49 GARNACHO"; recorte: placar e logo nos cantos)
72. https://youtu.be/0SGx5LD3LEw?t=0 — 0:00–0:07 — [B2/B6] 🟡 Garnacho e Bruno Fernandes conversando em campo, close (recorte: logo no canto superior direito)
73. https://youtu.be/2obgeqA1hpU?t=0 — 0:00–0:59 — [todos] 🟡 scenepack: Garnacho chegando ao estádio de fone, torcida do United comemorando e o abraço com o Pellistri (recorte: número da agência no canto inferior esquerdo em ~0:14)
74. https://youtu.be/cpaCxrfi7zk?t=15 — 0:15–1:30 — [B6] 🔴 o Casemiro gritando com o Garnacho depois de um erro contra o Chelsea (reupload de transmissão: recorte do placar no canto superior esquerdo; usar 2–3 s em câmera lenta)
75. https://youtu.be/E93xfxbtCKw?t=0 — 0:00–0:08 — [B8] 🟡 Garnacho comemorando com o João Pedro pelo Chelsea (recorte: placar no canto superior esquerdo e logo da ESPN no direito)

76. https://youtu.be/SC1j-r2_f_k?t=10 — 0:10–1:20 — [B7] 🟡 coletiva do Garnacho em Bilbao, no painel da Liga Europa (maio de 2025), close
77. https://youtu.be/WjUGNU_de3s?t=0 — 0:00–0:46 — [B6/B7] 🟡 freeclips do Garnacho no United em 2024/25: apontando com a 17, abraço com o Mount, close de camisa vermelha (recorte: placar no canto superior esquerdo em ~0:34)

### Fotos e prints desta revisão
- **Fotos (Wikimedia Commons, `scripts/commons.py`):** Argentina erguendo a taça da Copa América 2024 (`argentina_copa2024_NN`);
  Espanha campeã da Copa do Mundo 2026 com a taça, **sem políticos na imagem** (`espanha_copa2026_NN`); Rúben Amorim como técnico do
  United (`amorim_utd_NN`).
- **Prints (navegador, sem login em conta do Rafa):** `images/print_comentario_vini.png` (o comentário do Garnacho no post do
  Vini Jr., maio de 2024, com o post e o comentário legíveis; vale print de site de notícia que mostre o comentário inteiro) e
  `images/print_foto_messi.png` (a foto do Garnacho abraçado com o Messi depois da final da Copa América 2024).

## Descartados nesta revisão (não baixar)
- **Marca d'água, bug de TV, legenda ou botão na tela:** `tw2m_HLBh3g`, `yPWHyg0ej24`, `eQ2YNMALzIY`, `uSxjTJ0lAdo`, `R1x8Fhgk-d0`,
  `1u-pffAZHi4`, `WUw2HBxXDk8`, `Khbf986Xt7g`, `NqBLcCeSxcs`, `XpDaVA9nuDI`, `spJ-RMxUhSM`, `QCYvzK2JRJ0`, `VZcvz3MWsq8`,
  `brMCU4NHSZg`, `W8QzGIAK4gU`, `VHCgQo1poeg`, `R7THil2gyg4`, `mtsjlaYYVkU` (KineMaster), `nMtYVfbWrho`, `x0evYKiG1qM`,
  `rIJX1QuZ1iw`, `Zl0jNrXLDMI`, `VvIY0PuL4Co`, `5C5vmvkTvyI`, `7iavowHRvu0`, `BZA5fTs1bpU`, `1gx2mz2Ut6g`, `dvlaTlBCLsw`,
  `iM4R6uE_1dE`, `pAQO5KXI6yo`, `tup5D-F9DCk`, `xxvtmtf1_5A`, `Js-rrXiasAM`, `iNT24QrC0jE`, `IxJcHxTDPms`, `WcyrnU-tC2c`.
- **Transmissão ou canal oficial com logo (alto risco de reivindicação ou strike):** `xkvlhwqNPNY`, `9SpJfjyr2Rs`, `kIL296fz8VM`, `9KP9TIxre7k`, `Lgf6QCtKG44`, `Vhb5PfQbnS4`, `6HaHNYjnghE`, `TymjE9cRrXI`,
  `cXxAEVVE8dI`, `1XiE9BcNws8`, `pxjtMJpHr10`, `JtW_5wmyoNA`, `-_BWG_6cUcI`, `h7MeBsgfEH8`, `QXzOiHA-zbU`, `HEqP82UnGXs`,
  `mpmV1un7iAo`, `JvI9Ooz218s`, `bHx--kGaoG4` (exceto os 3 lances-chave 21–23).
- **Marca d'água translúcida no meio da imagem:** `Lgf6QCtKG44`.
- **Bordas pretas, vertical ou selfie:** `byQnB4hBHkQ`, `LiXF8i6INqg`, `e1dZCTYV6Ms`, `-5VrIZf4d_c`, `hAjacdPHR78`, `WRNi0QCHwzA`,
  `IfOzbAfHSNM`, `UysUBNJ7Pl8`.
- **Marcados como Creative Commons no YouTube, mas são reupload de transmissão** (a licença de quem republicou não vale para imagem
  de terceiros): `UVAstfAODfs`, `Lx8D28TgUL4`, `AG_PzyZTZXY`, `FhGCbUCdqyg`.

## O que fica sem vídeo (cobrir com foto do Commons + card)
Fora os 3 lances-chave 🔴, estes momentos ficam sem vídeo limpo:
- Garnacho criança no Atlético e a final da FA Youth Cup;
- a entrevista do Cristiano ao Piers Morgan;
- o treino com o Messi e o vestiário da Copa América;
- o primeiro treino do Amorim e a final de Bilbao em campo (o único vídeo sem logo de canto, `Lgf6QCtKG44`, tem marca d'água
  translúcida "BriNa…" no meio da imagem: descartado);
- a coletiva e o gol pelo Chelsea, e a bronca do Palmer;
- a final da Copa de 2026 e o estádio do Getafe.

Nesses trechos, usar uma foto do Garnacho do Commons (com Ken Burns) e o card do fato, os prints abaixo ou cards em tela cheia
do modelo Placar.

## Prints para capturar (não são vídeos)
Salvar em `images/` com estes nomes (PNG, tela cheia, sem barra do navegador). Os prints de posts entram com recorte, borda e card
por cima, poucos segundos cada:
- `print_instagram_idolo.png`: post do Garnacho depois do primeiro gol (novembro de 2022), com a foto ao lado do Cristiano e o agradecimento ao "ídolo"
- `print_comentario_vini.png`: o comentário do Garnacho no post do Vini Jr. (maio de 2024): "melhor jogador do mundo"
- `print_foto_messi.png`: a foto do Garnacho abraçado com o Messi depois da final da Copa América 2024
- `print_irmao_leoes.png`: o post do irmão do Garnacho na noite da final de Bilbao ("jogado aos leões")
- Opcionais: `print_the_sun_lideres.png` (matéria do The Sun sobre os líderes do vestiário), `print_daily_mail_rezar.png` (matéria do Daily Mail com o "é melhor rezar"), `print_lista_argentina.png` (lista final da Argentina para a Copa de 2026)
- **Revisão 3 — marca d'água, texto, reação ou vertical:** `o4GgYe3uaec`, `wvqv80Z9iw8`, `JftIhUzKEfg`, `Yt-7lS_IP90`, `ydKDtKqB26M`,
  `rHWUENTBsGM`, `i6B8_H2A9js`, `xRvJT8sRnII`, `RZaVKNl0LdI`, `JD78lKCrSsc`, `VFGMISrytgM`, `2Vo4AgfETkA`, `iBwpX0V0-S0`,
  `9vKg6y0J2dI`, `BgXpnyhKsBg`, `7G5GKV7sXgc`, `K0YvSCdKud4`, `NpApZ8YgDCM`, `jOqcRvDS6es`, `v6S_rMNzPa0`, `NwNnlQRPDQw`,
  `Q4W3bOnG_2o`, `WmLM3cUC46M`, `cRw090auT4U`, `RBGkY-IJbTw`, `htvMe5y9-UE`, `QVftJWEhfIs`, `mnKASF3KcMY`, `wqVvo-RIprw`,
  `WhzG4uO5ueU`, `DDiopKeEw2o`, `y4Dx6o6abMY`, `9gtj0BmgZVw`, `qxew5rcz8tk`, `64fP9I9FM4A`, `CTocvJ1soMk`, `RAMegLG-rYo` (PowerDirector),
  `HLM_pz3nBCw`, `T4JdoRl4Et8`, `T2QpSkeEfjM` (políticos na imagem).

## Conferência dos cortes baixados (revisão 3, dezembro de 2026)
Conferidos quadro a quadro (cantos ampliados e detecção de cena). Não entram na edição:
- **24_1** (`0r77NrVZTqU`): montagem com corte a cada ~1 s, sem janela limpa de 2 s.
- **25_1** (`4mcG67hfEXU`): marca d'água "Alight Motion", barras laterais e baixa qualidade.
- **40_1 / 40_2** (`RWVCOQ_vxF8`): câmera tática aberta (jogador minúsculo) e marca d'água "VACABALL".
- **47_1** (`MUn8eKpfpOM`): treino da Argentina sem o Garnacho reconhecível.
- **57_1** (`9212nxRqB-4`): efeito de neve caindo sobre a entrevista do Casemiro e logo "nicosarante" (trocado pelo close do 58_1).
- **73_1** (`2obgeqA1hpU`): números de agência no canto e pessoas borradas.
- **37_1**: só 0:00–0:05 serve (banco e close dele no Villa); depois é plano aberto de transmissão.
Usados só em trechos limpos: 09_1 (só 0:35–0:38; o resto tem abertura/encerramento com logo do YouTube e placar), 12_1 (montagem: janelas de
2,5–3 s), 42_1 (logo "OLD STUFF 1961" recortado; trechos sem partículas: banco com o Messi 0:20–0:24 e a comemoração 0:55–1:00),
46_1 (recorte do logo em cima e embaixo), 58_1 (recorte da legenda e do logo do clube).
