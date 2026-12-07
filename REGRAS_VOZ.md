# Regras de geração de voz — PlayFootballRF

Regras para gerar a narração dos vídeos do canal no **ElevenLabs** com a voz profissional clonada do Rafa. Valem para todos os vídeos. O roteiro do repositório continua com a grafia correta. Estas trocas são feitas **só no texto que vai para o ElevenLabs** (arquivo `deliverables/<video>_texto_voz.md`).

> Divisão dos documentos: `PADRAO_ROTEIRO.md` (roteiro), `CLAUDE.md` (edição e áudio) e este arquivo (geração da voz).

---

## 1. Configuração no ElevenLabs

| Item | Valor |
|---|---|
| Voz | **Rafa** (voz profissional clonada) |
| Modelo | **Eleven v4** |
| Estabilidade | **50%** |
| Similaridade | **100%** |
| Intensidade da clonagem | **100%** |
| Idioma | Português do Brasil |
| Velocidade | 1,0 (só ajustar 5–10% se o vídeo passar de 11 min, ver `PADRAO_ROTEIRO.md`) |

- Como gerar pelo conector do ElevenLabs (Claude): voz **Rafa** = `voice_id Fzjbv7nWQV8LEibmDIT8` (a voz profissional da conta, PT-BR; não confundir com as vozes "Rafa" da biblioteca, que são de outras pessoas). Criar um fluxo, um nó `tts` por trecho com `model_id eleven_v4`, `language_code pt` e `voice_settings {"stability": 0.5, "similarity": 1.0}`, e rodar **uma única vez**, sem passar `generations_count` (fica no padrão: o ElevenLabs já entrega 2 versões para escolher, sem custo extra; escolher a mais parecida com a voz real).
- **Nunca gerar narração no ElevenLabs por conta própria.** A geração só acontece quando o Rafa pedir explicitamente; o normal é entregar o texto da voz (`deliverables/<video>_texto_voz.md`) para ele gerar.
- **Nunca** gerar mais de uma versão por trecho (nada de `generations_count` 3 ou mais) e nunca rodar de novo um trecho já gerado sem o Rafa autorizar. No vídeo do Garnacho foram geradas 3 versões por trecho (~24 mil créditos), e isso não pode se repetir. A ferramenta rápida (`creative_generate_speech`) não aceita os ajustes de voz: usar os nós.
- **Intensidade da clonagem:** o Eleven v4 pelo conector só expõe estabilidade e similaridade. Se for um ajuste do site, conferir no fluxo (no navegador) se ele está em 100%.
- Se a ferramenta usar outro nome para algum desses ajustes, confirme qual é antes de gerar e anote aqui.
- **Não usar** tags de emoção entre colchetes (`[excited]` etc.) a não ser que o Rafa peça. A interpretação vem da pontuação: reticências (…) para pausas dramáticas, frases curtas para ritmo.

## 2. Escolha da versão (a voz às vezes sai diferente)

O ElevenLabs às vezes entrega, entre as opções geradas, uma voz bem diferente da do Rafa. Por isso:

1. Gerar o texto **por bloco** (um trecho por bloco do roteiro), **uma única geração por trecho** (o ElevenLabs entrega 2 versões sem custo extra). Antes de gerar, informar ao Rafa a estimativa de créditos (`estimate_only`).
2. Comparar cada versão com **áudios de vídeos anteriores do canal gravados com a voz real do Rafa**. Se não houver nenhum na sessão, pedir ao Rafa antes de escolher (o YouTube bloqueia download a partir da nuvem, então o áudio tem que vir dele). As amostras originais da voz clonada não são acessíveis pelo conector.
3. Comparação objetiva, já que o agente não ouve o áudio:
   - **semelhança de locutor** (embedding de voz, por exemplo `resemblyzer` ou ECAPA do `speechbrain`, similaridade de cosseno com a média dos áudios reais);
   - **tom médio (F0)** e faixa de variação, comparados com a voz real;
   - **transcrição com Whisper** para conferir que o texto saiu inteiro, sem palavra trocada ou engolida, e com as pronúncias destas regras.
4. Descartar qualquer versão com semelhança claramente abaixo das outras ou com tom fora da faixa da voz real. Entre as boas, escolher a de maior semelhança. Se nenhuma for boa, gerar de novo.
5. Juntar os trechos escolhidos num arquivo só (`audio/<video>_narracao.mp3`) e **enviar ao Rafa para aprovação antes da edição**, junto com uma tabela simples: trecho, versão escolhida, semelhança e observações.

## 3. Pronúncia do Rafa (aplicar sempre)

### 3.1. Verbos terminados em R: tirar o R
Só em **verbos** (infinitivo, futuro do subjuntivo e formas como "quer"). A última vogal ganha acento para a voz manter a sílaba tônica:

| Terminação | Vira | Exemplos |
|---|---|---|
| -ar | -á | falar → **falá**, chamar → **chamá**, jogar → **jogá**, provar → **prová** |
| -er | -ê | fazer → **fazê**, entender → **entendê**, ser → **sê**, ter → **tê** |
| -ir | -í | sair → **saí**, decidir → **decidí**, fugir → **fugí** |
| -or (pôr e derivados) | -ô | pôr → **pô**, compor → **compô** |
| quer | qué | ele quer → ele **qué** |

**Não mudam** (não são verbos): jogador, melhor, pior, maior, defensor, lugar, placar, **jantar** (o substantivo: "pagá um jantar"), mar, amor, por (preposição), nomes próprios (Manchester, Leicester, Palmer, Premier League).

### 3.2. Palavras terminadas em Z: "i" antes do Z, que vira S
Quando a última sílaba é tônica: arroz → **arrois**, paz → **pais**, vez → **veis**, fez → **feis**, faz → **fais**, dez → **déis**, talvez → **talveis**, voz → **vois**, capaz → **capais**. Se já houver "i" antes do Z, só troca o Z: diz → **dis**.
Nomes estrangeiros com a última sílaba átona ficam como estão (Martínez, Fernández).

### 3.3. Verbo "estar": sem o "es"
está → **tá** · estão → **tão** · estou → **tô** · estava → **tava** · estavam → **tavam** · estive → **tive** · esteve → **teve** · estiveram → **tiveram** · estivesse → **tivesse** · estando → **tando** · estar → **tá** (também cai o R).
Só o verbo. Não mexer em estádio, estrela, Estados Unidos, estreia etc.

### 3.4. "Vamos" e "nós"
- vamos → **vamo**, sempre.
- nós (pronome) → **nóis**. O "nos" sem acento ("nos mostra") não muda.

### 3.5. "Este" e "neste" viram "esse" e "nesse"
O Rafa fala "esse", nunca "este": este → **esse**, esta → **essa**, estes → **esses**, estas → **essas**, neste → **nesse**, nesta → **nessa**, deste → **desse**, desta → **dessa** (e os plurais). Não confundir com o verbo **está** (com acento), que segue a regra 3.3.

### 3.6. Nomes, siglas e números
- Cada roteiro traz uma **tabela de pronúncia** dos nomes estrangeiros (ex.: Garnacho → Garnátcho). Aplicar no texto da voz e conferir na transcrição.
- Siglas que a voz pode soletrar errado vão escritas como se falam: CR7 → **cê érre sete**, Vini Jr. → **Vini Júnior**.
- Números e símbolos: seguir `PADRAO_ROTEIRO.md` (por extenso quando houver risco, nunca £, €, %, x ou 2-1).

## 4. Checklist antes de enviar a narração

- [ ] Modelo, voz e ajustes da seção 1
- [ ] Texto da voz com todas as regras da seção 3 (verbos, Z, estar, vamo, nóis, esse/nesse, nomes)
- [ ] Uma geração (2 versões) por trecho, comparadas com a voz real; estimativa de créditos aprovada pelo Rafa
- [ ] Transcrição conferida: nenhuma frase faltando ou trocada
- [ ] Narração completa enviada ao Rafa **antes** de começar a edição
