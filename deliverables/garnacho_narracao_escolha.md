# Narração do Garnacho — escolha das versões

Arquivo: `audio/garnacho_narracao.mp3` (8:53, pausas já ajustadas, volume de prévia -17,6 LUFS; o tratamento de voz e o -14 LUFS
entram na mixagem final).

## Como foi escolhido (REGRAS_VOZ.md, seção 2)
- 30 versões geradas no ElevenLabs (10 trechos × 3; **24.097 créditos**: não repetir, a regra agora é uma única geração por trecho).
- Voz real de referência: `5 minutos - 104 - ORIGINAL.mp3` (6 min, voz sem música) e, como conferência, a narração do vídeo do Musiala
  com a música removida (demucs).
- **Semelhança de locutor** (ECAPA, cosseno): para calibrar, a voz real comparada com ela mesma dá 0,976 (metade × metade do ORIGINAL)
  e 0,928 (ORIGINAL × Musiala). As versões do clone ficam entre 0,80 e 0,85, todas na mesma faixa: **nenhuma saiu com outra voz**.
  A diferença para a voz real é a esperada de um clone (timbre sintético e outro microfone), não de outra pessoa.
- **Tom (F0):** voz real 188 Hz (ORIGINAL) e 170 Hz (Musiala); versões escolhidas entre 166 e 188 Hz.
- **Transcrição (Whisper):** nenhuma frase faltando em nenhuma versão. As diferenças são de grafia do Whisper (vamos/vamo, CR7, 1 0).

## Versões escolhidas

| Trecho | Escolhida | Semelhança com o ORIGINAL (v1 / v2 / v3) | Com o Musiala | Tom | Observação |
|---|---|---|---|---|---|
| 01 — O banco vazio | v2 | 0.822 / **0.837** / 0.819 | 0.797 | 178 Hz |  |
| 02 — O menino que queria ser o Cristiano | v1 | **0.827** / 0.820 / 0.820 | 0.789 | 188 Hz |  |
| 03 — O aviso | v3 | 0.838 / 0.830 / **0.841** | 0.807 | 178 Hz |  |
| 04 — O herói de Old Trafford | v1 | **0.815** / 0.812 / 0.822 | 0.773 | 188 Hz | v3 tinha semelhança um pouco maior, mas engoliu "imitar o Cristiano" |
| 05 — No país do Messi | v3 | 0.799 / 0.816 / **0.823** | 0.784 | 186 Hz |  |
| 06 — O técnico que não deixou passar | v1 | **0.823** / 0.822 / 0.812 | 0.777 | 176 Hz | única das 3 sem troca em "pra conversá" |
| 07 — A noite de Bilbao | v1 | **0.819** / 0.817 / 0.804 | 0.763 | 168 Hz |  |
| 08 — A mesma cabeça em Londres | v2 | 0.809 / **0.816** / 0.796 | 0.779 | 178 Hz |  |
| 09 — A Copa que ele viu de casa | v3 | 0.709 / 0.731 / **0.748** | 0.706 | 187 Hz | trecho curto (12 s): semelhança naturalmente mais baixa |
| 10 — De volta ao começo | v2 | 0.837 / **0.833** / 0.846 | 0.787 | 184 Hz | v3 tinha semelhança um pouco maior, mas o "cê érre sete" saiu como "série sete" |

## Pausas aplicadas
- Pausa entre frases: ~0,3 s (mediana medida 0,36 s); 0,6 s entre blocos.
- Pausas para anúncio (1,6–1,8 s): depois de "E esse… ele não copiou.", "E o Garnátcho… não ouve.", "E a Espanha vence na prorrogação."
  e antes de "O Rretáfe.".
- Pausa dramática depois de "Então, ele destruiu a própria carreira?" (~1,2 s) e antes do "Fui!" (~1,2 s).
- 1 s de silêncio depois da última fala.

## Para o Rafa conferir ouvindo
O agente não ouve o áudio. Estes pontos o Whisper não consegue confirmar:
- "Garnátcho": o Whisper transcreve "Garnatio/Garnaccio" em todas as versões. Conferir se a voz fala "Garnátcho".
- "City" (escrito "Síri" no texto da voz): o Whisper entendeu "Sítio" no trecho 4 ("contra o City do Guardiola").
- "Rretáfe" (Getafe), "Ípsuitch", "Tóterram", "Pól Scôuls" e "cê érre sete".
Se algum trecho estiver ruim, me diga qual: uso outra das versões já geradas, sem gastar créditos.
