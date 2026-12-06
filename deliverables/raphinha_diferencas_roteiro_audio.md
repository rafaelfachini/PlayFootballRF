# Raphinha — o recorde impossível de Messi — o que mudou entre o roteiro e o áudio

Comparação de `roteiros/roteiro_raphinha_recorde_messi.md` com a narração do ElevenLabs, transcrita com o Whisper (medium, com
tempo por palavra). **A edição segue o áudio** (padrão do canal): cards e textos na tela usam o que foi falado.

Tempos de **vídeo** = posição na narração montada (`audio/raphinha_narracao.mp3`, narração completa, **8:02,8, acelerada 1,16x**), feita por
`scripts/montar_edicao.py` com `deliverables/raphinha_narracao_config.json`. Transcrição: `transcripts/raphinha_narracao.json`.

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

## Montagem

**Velocidade 1,16x só neste vídeo** (teste de retenção do Rafa, não é regra do canal). O Rafa pediu 1,2x, mas sem as pausas longas a
narração tem 9:19,8 e a 1,2x ficaria com 7:46,5, abaixo do mínimo de 8 min; 1,16x dá 8:02,8. Acelerada com `atempo` (ffmpeg), não com
o rubberband que deixou a voz robótica no Garnacho. Volume com ganho fixo e limitador (o loudnorm dinâmico subia o volume em até
+3 dB depois de cada pausa longa, e era isso que deixava o som "diferente" voltando aos poucos ao normal em 7:43).

| vídeo | fala | origem |
|---|---|---|
| 0:00,0–0:19,1 | "Cinquenta. … Chamam de impossível." | parte 1 |
| 0:19,3–0:24,0 | "Só que, neste momento, … naquele ano." | **correção 1** |
| 0:24,3–0:34,9 | "E não é um centroavante. … camisa 9." | parte 1 |
| 0:35,2–0:40,6 | "O nome dele é Raphinha. … Campeonato Espanhol." | **correção 1** |
| 0:40,8–0:56,6 | "Hoje a gente vai fazer as contas … roteiro de filme." | parte 1 |
| 0:56,8–1:03,2 | "Pra entender o tamanho disso … no Barcelona." | parte 2 |
| 1:03,6–1:14,3 | "O Messi tem 24 anos … tem jogo de quatro gols." | **correção 2** |
| 1:14,4–2:03,9 | "Pra você ter uma ideia … quase nem tava mais no Barcelona." | parte 2 |
| 2:04,3–2:48,3 | "Dois anos atrás … ficou sem centroavante." | parte 3 |
| 2:48,6–2:51,6 | "Tentou o Julián Álvarez, e o Atlético não vendeu." | **correção 3** |
| 2:51,9–3:19,8 | "No último dia de mercado … de um Campeonato Espanhol." | parte 3 |
| 3:20,1–3:24,4 | "E guarda o nome dele … Cristiano Ronaldo." | parte 3 |
| 3:24,7–3:42,0 | "Mas como um ponta vira … quando ninguém tá olhando." | parte 4 |
| 3:42,0–3:57,6 | "E do lado direito tem o Lamine Yamal … tem mais." | **correção 4.1** |
| 3:57,8–4:12,1 | "Olha o que aconteceu em La Coruña … depois de um passe do Lamine." | parte 4 |
| 4:12,4–4:14,4 | "O chamado hat-trick perfeito." | **correção 4.2** |
| 4:14,7–4:16,6 | "Três dias depois, Camp Nou." | **correção 4.1** |
| 4:17,0–4:20,6 | "Barcelona contra Atlético de Madrid, os dois brigando pela liderança." | parte 4 |
| 4:20,8–4:22,7 | "O Lamine passa por dois marcadores." | **correção 4.1** |
| 4:23,0–4:24,0 | "O Koke derruba." | **correção 4.3** |
| 4:24,4–4:28,5 | "Pênalti. O estádio fica em silêncio. Quem pega a bola é o capitão." | **correção 4.1** |
| 4:28,5–4:30,4 | **pausa de anúncio, 1,7 s** (bloco 4, antes de "Gol."; 2,0 s antes de acelerar) | — |
| 4:30,4–4:30,9 | "Gol." | **correção 4.4** |
| 4:31,0–4:39,9 | "O Barcelona vence por 2 a 1 … aquela cena muda as contas." | parte 4 |
| 4:39,9–4:47,2 | "Então vamos fazer as contas … Faltam 22 rodadas." | parte 5 |
| 4:47,5–4:53,3 | "E aproveita pra comentar aí embaixo … esse vídeo?" | **correção 5** |
| 4:53,5–5:12,0 | "Se ele mantiver exatamente esse ritmo … com um jogo a menos." | parte 5 |
| 5:12,3–6:31,2 | "E mesmo assim… não chegou. … o número impossível tá ali." | parte 5 |
| 6:31,2–6:35,0 | "Mas eu falei que tinha uma coincidência que parece roteiro de filme." | **correção 5** |
| 6:35,2–7:08,1 | "No ano dos 50 gols do Messi, quem foi campeão espanhol … correndo atrás dos 50." | parte 6 |
| 7:08,4–7:12,3 | "A diferença é que, dessa vez, quem tá na frente é o Barcelona." | **correção 6.2** |
| 7:12,9–7:15,0 | "Seis pontos acima do Real do Mourinho." | **correção 6.1** |
| 7:15,2–7:49,8 | "E aí a pergunta muda. … Comenta aqui: CHEGA ou PARA." | parte 6 |
| 7:49,8–8:00,0 | "Deixa seu like … que ajuda muito." | **correção 6.1** |
| 8:00,4–8:01,6 | "Então é isso. Fui!" (sem pausa longa antes, regra do Garnacho) | **correção 6.3** |

- **Parte 4 com várias correções da mesma fala:** usei sempre a versão mais recente (4.1 → 4.2 → 4.3 → 4.4). Assim, "hat-trick
  perfeito" vem da 4.2, "O Koke derruba" da 4.3 e "Gol" da 4.4; o resto das falas regravadas vem da 4.1. Se preferir outra versão de
  alguma fala, é só trocar o arquivo daquele trecho no config.
- **Parte 6, mesma lógica:** "A diferença é que…" vem da 6.2 (a mais recente com essa frase), "Seis pontos acima do Real do Mourinho" e o
  CTA vêm da 6.1 (a 6.2 não regravou essas falas) e o "Então é isso. Fui!" vem da 6.3, o final.
- Volume: as correções 1 e 6.1 vieram ~2,5 dB mais baixas e entraram com +2 dB (`ganho_db`). As outras correções já vieram no volume das partes (no bloco 4, a voz de cada trecho fica entre −18 e −15,5 dB, como nas partes).
  Conferido na narração montada: cada correção fica a no máximo 0,5 LU das frases vizinhas.
- Pausas: as comuns ficam entre 0,1 e 0,34 s de silêncio real; a única longa é a do "Gol" (1,7 s depois de acelerar); as de 3:51, 6:03 e 7:43 da versão anterior saíram a pedido do Rafa. Nenhum fim de palavra cortado nas emendas.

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
- ⚠️ **"Seis pontos acima do Real do Mourinho"** considera vitória do Real sobre o Athletic (domingo, 6 de dezembro). Se o Real empatar
  ("Oito pontos") ou perder ("Nove pontos"), essa fala (7:12,9–7:15,0) precisa ser regravada; a nova entra no mesmo lugar.
- As reticências ("Mbappé…", "CR7…", "desse número…") ficaram com o ritmo normal (~0,3 s).
