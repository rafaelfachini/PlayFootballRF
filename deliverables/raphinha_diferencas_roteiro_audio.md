# Raphinha — o recorde impossível de Messi — o que mudou entre o roteiro e o áudio

Comparação de `roteiros/roteiro_raphinha_recorde_messi.md` com a narração do ElevenLabs, transcrita com o Whisper (medium, com
tempo por palavra). **A edição segue o áudio** (padrão do canal): cards e textos na tela usam o que foi falado.

Tempos de **vídeo** = posição na narração montada (`audio/raphinha_narracao_parte1.mp3`, 66,7 s, montada por
`scripts/montar_edicao.py` com `deliverables/raphinha_narracao_config.json`).

## Parte 1 (bloco 1 — O NÚMERO)

Áudios recebidos:
- `raphinha_parte1.mp3` (ElevenLabs, 65,7 s): bloco 1 de "Cinquenta." até "…parece roteiro de filme."
- `raphinha_parte1_correcao.mp3` (ElevenLabs, 12,1 s): duas falas regravadas, que **substituem** as mesmas falas da parte 1.

| vídeo | fala | origem |
|---|---|---|
| 0:00,0–0:22,1 | "Cinquenta. … Chamam de impossível." | parte 1 (0,00–22,41) |
| 0:22,4–0:27,9 | "Só que, neste momento, tem um brasileiro indo mais rápido do que o Messi foi naquele ano." | **correção** (0,00–5,70) |
| 0:28,2–0:40,4 | "E não é um centroavante. … nunca tinha jogado de camisa 9." | parte 1 (28,28–40,65) |
| 0:40,7–0:46,9 | "O nome dele é Raphinha. E ele tem 21 gols em 15 jogos no Campeonato Espanhol." | **correção** (5,79–12,12) |
| 0:47,2–0:65,6 | "Hoje a gente vai fazer as contas … parece roteiro de filme." | parte 1 (47,08–65,69) |

A correção veio ~2,5 dB mais baixa que a parte 1 e entrou com +2 dB (`ganho_db`), para o volume ficar igual ao das frases vizinhas
(conferido: −17,5 e −17,4 LUFS nas correções contra −17,3 e −16,9 LUFS em volta). Pausas nas emendas: ~0,25–0,28 s de silêncio
real, como as outras pausas do bloco. Nenhum fim de palavra cortado (o "s" de "espanhol" decai até −69 dB antes da emenda).

Diferenças do roteiro:
- **"São quatro passos: o muro, o jogador, o segredo e as contas."** (última frase do bloco 1) **não está no áudio da parte 1.**
  Se ela vier no começo da parte 2, entra normalmente; se não vier, o card dos quatro passos sai do vídeo.
- **"neste momento" → provavelmente "nesse momento"** na correção (o Whisper ouve "nesse"; na parte 1 ouvia "neste"). Não muda card.
- Não há pausa longa no bloco 1 (as pausas de anúncio do roteiro ficam nos blocos 3 a 6). As reticências de "Mbappé…" e
  "CR7…" ficaram com o ritmo normal (~0,3 s).
