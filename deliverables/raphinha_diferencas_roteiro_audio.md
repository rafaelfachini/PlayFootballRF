# Raphinha — o recorde impossível de Messi — o que mudou entre o roteiro e o áudio

Comparação de `roteiros/roteiro_raphinha_recorde_messi.md` com a narração do ElevenLabs, transcrita com o Whisper (medium, com
tempo por palavra). **A edição segue o áudio** (padrão do canal): cards e textos na tela usam o que foi falado.

Tempos de **vídeo** = posição na narração montada (`audio/raphinha_narracao.mp3`, narração completa, **8:20,0, acelerada 1,12x**), feita por
`scripts/montar_edicao.py` com `deliverables/raphinha_narracao_config.json`. Transcrição final (large-v3, tempo por palavra): `transcripts/raphinha_final_words.json`.

## Áudios recebidos

| arquivo | conteúdo |
|---|---|
| `raphinha_parte1.mp3` (65,7 s) | bloco 1, de "Cinquenta." até "…parece roteiro de filme." |
| `raphinha_parte1_correcao.mp3` (12,1 s) | 2 falas regravadas do bloco 1 |
| `raphinha_parte2.mp3` (79,2 s) | bloco 2, de "Pra entender o tamanho disso" até "…quase nem tava mais no Barcelona." |
| `raphinha_parte2_correcao.mp3` (12,7 s) | 3 frases regravadas do bloco 2 |
| `raphinha_parte3.mp3` (92,8 s) | bloco 3, de "Dois anos atrás" até "…Cristiano Ronaldo." |
| `raphinha_parte3_correcao.mp3` (3,9 s) | 1 frase regravada do bloco 3 |
| `raphinha_parte4.mp3` (87,0 s) | bloco 4, de "Mas como um ponta" até "…muda as contas." |
| `raphinha_parte4_correcao1.mp3` (33,9 s) | 7 falas regravadas do bloco 4 (de "E do lado direito" até "Gol") |
| `raphinha_parte4_correcao2.mp3` (4,7 s) | "O chamado hat-trick perfeito." / "O Koke derruba." / "Gol." de novo |
| `raphinha_parte4_correcao3.mp3` (1,4 s) | "O Koke derruba." de novo |
| `raphinha_parte4_correcao4.mp3` (0,8 s) | "Gol." de novo |
| `raphinha_parte5.mp3` (133,5 s) | bloco 5, de "Então vamos fazer as contas" até "…parece roteiro de filme." |
| `raphinha_parte5_correcao.mp3` (11,8 s) | "E aproveita pra comentar aí embaixo…" e "Mas eu falei que tinha uma coincidência…" |
| `raphinha_parte6.mp3` (100,0 s) | bloco 6, de "No ano dos 50 gols do Messi" até "Então é isso. Fui!" |
| `raphinha_parte6_correcao1.mp3` (21,4 s) | "A diferença é que… Seis pontos acima do Real do Mourinho.", o CTA ("Deixa seu like…") e "Então é isso. Fui!" |
| `raphinha_parte6_correcao2.mp3` (6,9 s) | "A diferença é que, dessa vez, quem tá na frente é o Barcelona." e "Então é isso. Fui!" de novo |
| `raphinha_parte6_correcao3.mp3` (1,9 s) | "Então é isso. Fui!" (o final) |
| `raphinha_parte6_correcao4.mp3` (2,8 s) | "Oito pontos acima do Real do Mourinho." (o Real empatou com o Athletic em 6/12) |

## Montagem

**Velocidade 1,12x só neste vídeo** (teste de retenção do Rafa, não é regra do canal). O Rafa pediu 1,2x, mas sem as pausas longas a
narração tem 9:19,8 e a 1,2x ficaria com 7:46,5, abaixo do mínimo de 8 min; o Rafa escolheu 1,12x, que dá 8:20,0. Acelerada com `atempo` (ffmpeg), não com
o rubberband que deixou a voz robótica no Garnacho. Volume com ganho fixo e limitador (o loudnorm dinâmico subia o volume em até
+3 dB depois de cada pausa longa, e era isso que deixava o som "diferente" voltando aos poucos ao normal em 7:43).

| vídeo | fala | origem |
|---|---|---|
| 0:00,0–0:19,8 | "Cinquenta. … Chamam de impossível." | parte 1 |
| 0:20,0–0:24,9 | "Só que, neste momento, … naquele ano." | **correção 1** |
| 0:25,2–0:36,1 | "E não é um centroavante. … camisa 9." | parte 1 |
| 0:36,5–0:42,0 | "O nome dele é Raphinha. … Campeonato Espanhol." | **correção 1** |
| 0:42,3–0:58,6 | "Hoje a gente vai fazer as contas … roteiro de filme." | parte 1 |
| 0:58,8–1:05,5 | "Pra entender o tamanho disso … no Barcelona." | parte 2 |
| 1:05,9–1:17,0 | "O Messi tem 24 anos … tem jogo de quatro gols." | **correção 2** |
| 1:17,1–2:08,3 | "Pra você ter uma ideia … quase nem tava mais no Barcelona." | parte 2 |
| 2:08,7–2:54,3 | "Dois anos atrás … ficou sem centroavante." | parte 3 |
| 2:54,6–2:57,7 | "Tentou o Julián Álvarez, e o Atlético não vendeu." | **correção 3** |
| 2:58,0–3:26,9 | "No último dia de mercado … de um Campeonato Espanhol." | parte 3 |
| 3:27,2–3:31,7 | "E guarda o nome dele … Cristiano Ronaldo." | parte 3 |
| 3:32,0–3:49,9 | "Mas como um ponta vira … quando ninguém tá olhando." | parte 4 |
| 3:49,9–4:06,1 | "E do lado direito tem o Lamine Yamal … tem mais." | **correção 4.1** |
| 4:06,3–4:21,1 | "Olha o que aconteceu em La Coruña … depois de um passe do Lamine." | parte 4 |
| 4:21,4–4:23,5 | "O chamado hat-trick perfeito." | **correção 4.2** |
| 4:23,8–4:25,8 | "Três dias depois, Camp Nou." | **correção 4.1** |
| 4:26,2–4:29,9 | "Barcelona contra Atlético de Madrid, os dois brigando pela liderança." | parte 4 |
| 4:30,1–4:32,1 | "O Lamine passa por dois marcadores." | **correção 4.1** |
| 4:32,4–4:33,4 | "O Koke derruba." | **correção 4.3** |
| 4:33,8–4:38,1 | "Pênalti. O estádio fica em silêncio. Quem pega a bola é o capitão." | **correção 4.1** |
| 4:38,1–4:40,1 | **pausa de anúncio, 1,8 s** (bloco 4, antes de "Gol."; 2,0 s antes de acelerar) | — |
| 4:40,1–4:40,6 | "Gol." | **correção 4.4** |
| 4:40,7–4:49,9 | "O Barcelona vence por 2 a 1 … aquela cena muda as contas." | parte 4 |
| 4:49,9–4:57,5 | "Então vamos fazer as contas … Faltam 22 rodadas." | parte 5 |
| 4:57,8–5:03,8 | "E aproveita pra comentar aí embaixo … esse vídeo?" | **correção 5** |
| 5:04,0–5:23,1 | "Se ele mantiver exatamente esse ritmo … com um jogo a menos." | parte 5 |
| 5:23,5–6:45,2 | "E mesmo assim… não chegou. … o número impossível tá ali." | parte 5 |
| 6:45,2–6:49,1 | "Mas eu falei que tinha uma coincidência que parece roteiro de filme." | **correção 5** |
| 6:49,3–7:23,4 | "No ano dos 50 gols do Messi, quem foi campeão espanhol … correndo atrás dos 50." | parte 6 |
| 7:23,7–7:27,7 | "A diferença é que, dessa vez, quem tá na frente é o Barcelona." | **correção 6.2** |
| 7:28,4–7:30,5 | "Oito pontos acima do Real do Mourinho." | **correção 6.4** |
| 7:30,7–8:06,6 | "E aí a pergunta muda. … Comenta aqui: CHEGA ou PARA." | parte 6 |
| 8:06,6–8:17,1 | "Deixa seu like … que ajuda muito." | **correção 6.1** |
| 8:17,6–8:18,8 | "Então é isso. Fui!" (sem pausa longa antes, regra do Garnacho) | **correção 6.3** |

- **Parte 4 com várias correções da mesma fala:** usei sempre a versão mais recente (4.1 → 4.2 → 4.3 → 4.4). Assim, "hat-trick
  perfeito" vem da 4.2, "O Koke derruba" da 4.3 e "Gol" da 4.4; o resto das falas regravadas vem da 4.1. Se preferir outra versão de
  alguma fala, é só trocar o arquivo daquele trecho no config.
- **Parte 6, mesma lógica:** "A diferença é que…" vem da 6.2 (a mais recente com essa frase), o CTA vem da 6.1 (a 6.2 não regravou essas falas) e o "Então é isso. Fui!" vem da 6.3, o final.
- Volume: as correções 1 e 6.1 vieram ~2,5 dB mais baixas e entraram com +2 dB (`ganho_db`). As outras correções já vieram no volume das partes (no bloco 4, a voz de cada trecho fica entre −18 e −15,5 dB, como nas partes).
  Conferido na narração montada: cada correção fica a no máximo 0,5 LU das frases vizinhas.
- Pausas: as comuns ficam entre 0,1 e 0,34 s de silêncio real; a única longa é a do "Gol" (1,8 s depois de acelerar); as de 3:51, 6:03 e 7:43 da versão anterior saíram a pedido do Rafa. Nenhum fim de palavra cortado nas emendas.

## Diferenças do roteiro (os cards seguem o áudio)

- **"São quatro passos: o muro, o jogador, o segredo e as contas."** (fim do bloco 1): **cortada de propósito** (o Rafa não gostou
  e não gerou). Não entra card dos quatro passos. Os capítulos continuam com os cards "CAPÍTULO N", sem a lista dos passos.
- Bloco 1: "neste momento" → **"nesse momento"** (correção 1, pelo Whisper).
- Bloco 2: na correção, **"joga de falso 9, no meio de tudo" → "joga de falso 9"** (sem "no meio de tudo") e **"Tem jogo de quatro."
  → "Tem jogo de quatro gols."**
- Bloco 3: "A própria torcida dividia opinião" → **"dividia a opinião"**.
- Bloco 4: "como o ponta que sempre foi" → **"como ponta que sempre foi"** (sem o "o").
- **Bloco 5: "E ele tem quatro inimigos" → "E ele tem três inimigos".** O inimigo da idade ("O terceiro é a idade. Com 30 anos…
  mas o corpo cobra.") **não está no áudio**, e "E o quarto é o próprio Messi" virou **"O terceiro é o próprio Messi"**. Os cards
  dos inimigos ficam com 3 itens: Lamine, calendário e o próprio Messi.
- Bloco 6: "o Raphinha chega aos 50 gols" → **"chega nos 50 gols"**.
- **O Real empatou com o Athletic (6/12):** a fala do roteiro "Seis pontos acima do Real do Mourinho." virou **"Oito pontos acima do Real
  do Mourinho."** (correção 6.4, no mesmo lugar, 7:28,4–7:30,5, com −2 dB para ficar no volume das frases vizinhas). O card mostra 8 pontos.
  A fala de 4:40 ("abre 6 pontos na liderança") continua, porque fala da vantagem logo depois do 2 a 1 no Atlético (2/12).
- As reticências ("Mbappé…", "CR7…", "desse número…") ficaram com o ritmo normal (~0,3 s).
