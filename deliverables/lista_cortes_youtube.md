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
