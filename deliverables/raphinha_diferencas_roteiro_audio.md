# Raphinha — o recorde impossível de Messi — o que mudou entre o roteiro e o áudio

Comparação de `roteiros/roteiro_raphinha_recorde_messi.md` com a narração do ElevenLabs, transcrita com o Whisper (medium, com
tempo por palavra). **A edição segue o áudio** (padrão do canal): cards e textos na tela usam o que foi falado.

Tempos de **vídeo** = posição na narração montada (`audio/raphinha_narracao.mp3`, blocos 1 a 4, 5:27,2), feita por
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

## Montagem

| vídeo | fala | origem |
|---|---|---|
| 0:00,0–0:22,1 | "Cinquenta. … Chamam de impossível." | parte 1 |
| 0:22,4–0:27,9 | "Só que, neste momento, … naquele ano." | **correção 1** |
| 0:28,2–0:40,4 | "E não é um centroavante. … camisa 9." | parte 1 |
| 0:40,7–0:46,9 | "O nome dele é Raphinha. … Campeonato Espanhol." | **correção 1** |
| 0:47,2–1:05,6 | "Hoje a gente vai fazer as contas … roteiro de filme." | parte 1 |
| 1:06,0–1:13,3 | "Pra entender o tamanho disso … no Barcelona." | parte 2 |
| 1:13,7–1:26,2 | "O Messi tem 24 anos … tem jogo de quatro gols." | **correção 2** |
| 1:26,3–2:23,8 | "Pra você ter uma ideia … quase nem tava mais no Barcelona." | parte 2 |
| 2:24,2–3:15,5 | "Dois anos atrás … ficou sem centroavante." | parte 3 |
| 3:15,6–3:19,1 | "Tentou o Julián Álvarez, e o Atlético não vendeu." | **correção 3** |
| 3:19,4–3:51,7 | "No último dia de mercado … de um Campeonato Espanhol." | parte 3 |
| 3:51,7–3:53,5 | **pausa de anúncio, 1,8 s** (bloco 3, antes de "E guarda o nome dele") | — |
| 3:53,5–3:58,6 | "E guarda o nome dele … Cristiano Ronaldo." | parte 3 |
| 3:58,9–4:19,1 | "Mas como um ponta vira … quando ninguém tá olhando." | parte 4 |
| 4:19,4–4:37,1 | "E do lado direito tem o Lamine Yamal … tem mais." | **correção 4.1** |
| 4:37,4–4:53,9 | "Olha o que aconteceu em La Coruña … depois de um passe do Lamine." | parte 4 |
| 4:54,2–4:56,5 | "O chamado hat-trick perfeito." | **correção 4.2** |
| 4:56,8–4:59,2 | "Três dias depois, Camp Nou." | **correção 4.1** |
| 4:59,7–5:03,8 | "Barcelona contra Atlético de Madrid, os dois brigando pela liderança." | parte 4 |
| 5:04,1–5:06,2 | "O Lamine passa por dois marcadores." | **correção 4.1** |
| 5:06,6–5:07,7 | "O Koke derruba." | **correção 4.3** |
| 5:08,2–5:12,8 | "Pênalti. O estádio fica em silêncio. Quem pega a bola é o capitão." | **correção 4.1** |
| 5:12,8–5:15,2 | **pausa de anúncio, 2,0 s** (bloco 4, antes de "Gol.") | — |
| 5:15,2–5:15,5 | "Gol." | **correção 4.4** |
| 5:15,9–5:26,2 | "O Barcelona vence por 2 a 1 … aquela cena muda as contas." | parte 4 |

- **Parte 4 com várias correções da mesma fala:** usei sempre a versão mais recente (4.1 → 4.2 → 4.3 → 4.4). Assim, "hat-trick
  perfeito" vem da 4.2, "O Koke derruba" da 4.3 e "Gol" da 4.4; o resto das falas regravadas vem da 4.1. Se preferir outra versão de
  alguma fala, é só trocar o arquivo daquele trecho no config.
- Volume: a correção 1 veio ~2,5 dB mais baixa e entrou com +2 dB (`ganho_db`). As outras correções já vieram no volume das partes (no bloco 4, a voz de cada trecho fica entre −18 e −15,5 dB, como nas partes).
  Conferido na narração montada: cada correção fica a no máximo 0,5 LU das frases vizinhas.
- Pausas: as comuns ficam entre 0,1 e 0,34 s de silêncio real; as longas são só as de anúncio (bloco 3, 1,8 s; bloco 4, 2,0 s). Nenhum fim de palavra cortado nas emendas.

## Diferenças do roteiro (os cards seguem o áudio)

- **"São quatro passos: o muro, o jogador, o segredo e as contas."** (fim do bloco 1): **cortada de propósito** (o Rafa não gostou
  e não gerou). Não entra card dos quatro passos. Os capítulos continuam com os cards "CAPÍTULO N", sem a lista dos passos.
- Bloco 1: "neste momento" → **"nesse momento"** (correção 1, pelo Whisper).
- Bloco 2: na correção, **"joga de falso 9, no meio de tudo" → "joga de falso 9"** (sem "no meio de tudo") e **"Tem jogo de quatro."
  → "Tem jogo de quatro gols."**
- Bloco 3: "A própria torcida dividia opinião" → **"dividia a opinião"**.
- Bloco 4: "como o ponta que sempre foi" → **"como ponta que sempre foi"** (sem o "o").
- As reticências ("Mbappé…", "CR7…", "desse número…") ficaram com o ritmo normal (~0,3 s).
