# O caso Musiala — o que mudou entre o roteiro e o áudio

Comparação de `deliverables/roteiro_musiala.md` com a narração (`Musiala_Video_YT.mp3`, transcrita com Whisper large-v3, com tempo por palavra).
**A edição segue o áudio** (padrão do canal). Cards e textos na tela usam o que foi falado, não o que estava no roteiro.

Tempos em dois formatos:
- **áudio**: posição no MP3 original (8:17)
- **vídeo**: posição na narração montada (`audio/musiala_narracao.mp3`, 8:13,9), já com as pausas de ~0,3 s e as pausas para anúncio. Este é o tempo que vale para a edição (`transcripts/musiala_final_words.json`).

---

## 1. Momentos em PRETO E BRANCO (nomes que você não conseguiu pronunciar)

Regra: a imagem fica P&B a partir da primeira sílaba da tentativa e volta à cor **na primeira palavra do roteiro depois da brincadeira**. Os cortes caem nos pequenos silêncios da fala (conferidos pela energia do áudio e transcrevendo cada trecho isolado).

| # | vídeo: P&B começa | vídeo: cor volta | áudio original | o que você fala | nome no roteiro |
|---|---|---|---|---|---|
| 1 | **4:12.65** (252,65 s) | **4:15.19** (255,19 s) | 255,34 → 258,10 | "…presidente de honra do clube, **[tentativa de 'Uli Hoeness'] eu não sei pronunciar o nome dele**" → volta em "Já tinha dito em público" | Uli Hoeness |
| 2 | **5:13.76** (313,76 s) | **5:18.11** (318,11 s) | 313,40 → 317,88 | "No começo de novembro, **o Raunes… alguém me ensina a pronunciar o nome desse cara aqui, eu tô sem internet**" → volta em "Disse numa rádio" | Hoeness |
| 3 | **5:26.13** (326,13 s) | **5:29.97** (329,97 s) | 325,98 → 329,96 | "Semanas depois, foi a vez de **Carol Hines-Rumen… misericórdia o nome desses caras**" → volta em "Na Sky" | Karl-Heinz Rummenigge |

Conferido na narração nova (dezembro de 2026): cada fronteira cai num silêncio da fala (energia do áudio) e foi confirmada transcrevendo os trechos isolados: "O presidente de honra do clube…" | "Eu não sei pronunciar o nome dele." | "já tinha dito em público"; "No começo de novembro…" | "O Raunes? Alguém me ensina… eu tô sem internet." | "disse numa rádio"; "Semanas depois, foi a vez de…" | [tentativa] "Misericórdia o nome desses caras." | "Na Sky".

Detalhes de cada um:
- **#1:** "do clube" termina com um silêncio curto (252,57–252,65 s). Logo depois vem a tentativa do nome (o Whisper escreve "Wihonens") e "eu não sei pronunciar o nome dele", até 254,83 s. "Já tinha dito em público" começa em 255,19 s. O P&B não pega "do clube".
- **#2:** "No começo de novembro" fica em cor e o P&B entra no "o Raunes" (silêncio de 313,68 a 313,76 s; o "o" sai colado no nome, por isso entra junto). "Internet" termina em 317,49 s e "Disse" começa em 318,11 s.
- **#3:** "foi a vez de" fica em cor e o P&B entra em "Carol" (silêncio de 326,01 a 326,13 s). "Caras" termina em 329,64 s e "Na Sky" começa em 329,97 s.
- Os momentos 2 e 3 estão a 8 s um do outro. Entre eles ("Disse numa rádio… foi a vez de") a imagem fica **colorida**.
- **"Wohler" (Völler), em 7:21 (441,1 s):** a pronúncia saiu diferente, mas você não parou nem comentou, então **não** entra em P&B. Se quiser, dá para colocar.
- **Para o P&B ficar só com a piada:** as quedas do Musiala (agosto de 2026) **não** usam P&B, mesmo o padrão de imagens sensíveis permitindo. Nelas uso cor fria e dessaturada, câmera lenta e corte antes da queda.

## 2. Trechos do roteiro que não foram gravados

| bloco | roteiro | áudio | efeito na edição |
|---|---|---|---|
| 2 | "O 'golden child' do Bayern." | não falado | sem card "golden child" |
| 4 | "Poucos dias depois, **contra o Heidenheim**, ele entra no segundo tempo…" | "…ele entra no segundo tempo **de um jogo** e cai de novo" | o card não cita o Heidenheim |
| 7 | "o diretor-executivo **Jan-Christian Dreesen** garantiu…" | "o diretor executivo garantiu…" | a imagem dele aparece com o crachá "DIRETOR-EXECUTIVO", sem o nome falado |
| 9 | Parágrafo inteiro: "Hoje, o Musiala está fora até 2027. Segundo a Sky alemã, podem ser até oito semanas, porque o Bayern quer que ele volte sem pressa." | não falado | o vídeo vai direto do Kane para "Tem uma frase que resume esse caso". "Fora até 2027" já foi dito no bloco 6, então a informação não se perde |
| 9 | "Responde só SIM ou NÃO **aqui** nos comentários." | "Responde sim ou não nos comentários." | o card do CTA fica "SIM ou NÃO" |

## 3. Nomes encurtados ou trocados

| roteiro | áudio | texto na tela |
|---|---|---|
| Florian Wirtz | "Wirtz" | WIRTZ |
| Vincent Kompany | "Kompany" | KOMPANY |
| Uli Hoeness (2×) | P&B #1 e #2 | ULI HOENESS (o nome correto vai na tela, para a piada funcionar) |
| Karl-Heinz Rummenigge | P&B #3 | KARL-HEINZ RUMMENIGGE |
| Joshua Kimmich | "o Kimmich" | KIMMICH |
| Michael Olise | "o Olise" | OLISE |
| Rudi Völler | "Wohler" | RUDI VÖLLER |

## 4. Mudanças pequenas de texto (não afetam a edição)

- Bloco 1: "não está claro" → "não tá claro"; "Pedri **e** Bukayo Saka" → "Pedri, Bukayo Saka".
- Bloco 2: "Era aquele tipo de jogador" → "**Ele** era aquele tipo de jogador".
- Bloco 4: "**ele se envolve** num acidente" → "**eles se envolvem** em um acidente" (dá para entender como ele e a irmã; não precisa regravar). "vai **ao** Instagram" → "vai **no** Instagram".
- Bloco 5: frases mantidas, só com o ritmo mais solto.
- Bloco 7: entrou "**E mais,** na mesma semana em que teve uma nova crise".
- Bloco 8: "mas **não é** maior que a pessoa" → "mas não maior que a pessoa".
- Bloco 9: "Mas o corpo deixa?" foi dito sem entonação de pergunta clara. O card põe o "?" para manter a dúvida. "ainda volta a jogar" → "ainda **pode voltar** a jogar".
- Encerramento: "Deixa seu like" → "**Também** deixa seu like"; "**ativa** o sininho" → "**ative** o sininho" (o padrão pede o "você" informal, "ativa"; é bom lembrar na próxima gravação). "Então é isso. Fui!" ficou colado, como pede o padrão.

## 5. Pausas (vídeo dinâmico, com mais de 8 min)

Narração refeita em dezembro de 2026 com o modelo aprovado no vídeo do Garnacho (`scripts/montar_edicao.py`, config em `deliverables/musiala_narracao_config.json`): corte só em silêncio real (limiar de -62 dB; a gravação tem noise gate, com fundo entre -89 e -180 dB), pausas encurtadas com crossfade, sem silêncio digital emendado a seco e sem time-stretch. As respirações entre as frases ficaram (a voz soa natural) e por isso a narração ficou um pouco mais longa que a versão anterior.

- Pausas comuns encurtadas para **~0,3 s**.
- **12 pausas maiores (1,5 a 2,5 s) nos momentos de tensão e dúvida**, pedidas por você, que servem também de intervalo para anúncio. Na edição, cada uma tem batida grave e câmera lenta (a imagem nunca para).

| vídeo | pausa | depois de | anúncio |
|---|---|---|---|
| 0:27.9 | 1,5 s | "…o que vai acontecer com ele." | |
| 1:28.0 | 1,5 s | "…voltar um ano e meio no tempo." | |
| 2:33.6 | 1,8 s | "Seis meses fora." | **2:34.5** |
| 2:46.1 | 1,8 s | "O lado dele nunca confirmou." | |
| 3:14.2 | 2,0 s | "Duas quedas em quatro dias na frente de todo mundo." | **3:15.2** |
| 3:56.4 | 1,5 s | "…veio mais uma crise." | |
| 4:21.8 | 2,0 s | "…só se controla com remédio." | **4:22.8** |
| 5:03.8 | 1,5 s | "Fora até 2027." | |
| 5:09.6 | 2,5 s | "É aqui que o caso deixa de ser médico e fica sombrio." | **5:10.9** |
| 6:16.0 | 2,0 s | "Saiu de lá com outra lesão." | **6:17.0** |
| 7:05.2 | 1,5 s | "…tratado a portas fechadas." | |
| 7:49.4 | 2,0 s | "O talento continua ali, mas o corpo deixa?" | **7:50.4** |

- **Ritmo normal (0,3 s)**, pela regra do vídeo do Garnacho ("na dúvida, ritmo normal"), onde a versão anterior tinha pausa maior: depois de "…com um menino doente no meio", depois da pergunta do CTA ("…como antes?") e entre "Então é isso." e "Fui!".
- Resultado: o áudio de 8:17 vira **8:13,9** (493,9 s), acima do mínimo de 8:00, com 1,1 s de silêncio depois do "Fui".
- Foi removido um estalo/respiração no começo do arquivo (antes de 2,7 s). O vídeo abre direto em "O caso do Musiala…".
- Arquivos: `audio/musiala_narracao.mp3` (narração), `transcripts/musiala_final_words.json` (Whisper com tempo por palavra, na narração nova) e `transcripts/timemap.json` (conversão áudio original → narração, gerada por `scripts/timemap_edicao.py`).
