# Modelo de produção dos vídeos (feito no vídeo do Garnacho, dezembro de 2026)

Este é o passo a passo que levou o vídeo do Garnacho à aprovação. Use-o como modelo nos próximos vídeos.
As regras de conteúdo e de estilo estão em `CLAUDE.md`, as de voz em `REGRAS_VOZ.md` e as de roteiro em `PADRAO_ROTEIRO.md`.
O exemplo completo de edição é `scripts/edl_garnacho.py`.

## 1. Narração
1. Gerar no ElevenLabs com a voz do Rafa, seguindo `REGRAS_VOZ.md`. Gerar um take por trecho, só com autorização.
2. Montar a narração com `scripts/montar_edicao.py`: pausas de ~0,3 s, limiar de -62 dB e crossfade, sem time-stretch.
   Mandar ao Rafa e esperar a aprovação antes de editar.
3. Transcrever por palavra com o Whisper (`scripts/transcribe.py`), gerando `transcripts/<jogador>_final_words.json`.
4. Comparar com o roteiro e registrar as diferenças em `deliverables/diferencas_roteiro_audio.md`. Cards e imagens seguem o áudio.

## 2. Pesquisa de imagens (da nuvem)
- **YouTube:** buscar com `scripts/yt_search.sh "<tag>" "<busca>" n` e conferir as miniaturas a 25/50/75% com
  `scripts/thumbs.py`. O download não funciona daqui.
- **Prioridade:**
  1. Freeclips, scenepacks sem logo, entrevistas e coletivas do jogador.
  2. Vídeo de torcedor filmado de perto.
  3. Pessoas citadas em entrevista.
  4. Transmissão só nos 2 ou 3 lances-chave.
- **Fotos:** Wikimedia Commons (`scripts/commons.py`, `scripts/baixar_fotos.py`), com crédito em `images/credits.jsonl`.
  Fotos sem licença livre ficam em `images/fontes_google.jsonl` e são avisadas ao Rafa. Fotos são no máximo 5% do vídeo.
- **Prints de redes sociais:** sem login nas contas do Rafa. Cobrir de preto logos de perfis que republicaram o post.

## 3. Lista de cortes e download
- Escrever `deliverables/lista_cortes_youtube.md`, uma linha por corte, no formato que `scripts/baixar_cortes.py` lê:
  `NN. https://youtu.be/ID?t=S — m:ss–m:ss | m:ss–m:ss — [bloco] 🟢/🟡/🔴 descrição (recortes, trechos a pular)`.
- O Rafa baixa em outro computador (`deliverables/prompt_download.md`). O script deixa 4 s de margem em cada ponta:
  tempo no arquivo = tempo original − (início − 4).
- Os cortes chegam em `footage/cuts/NN_k.mp4`, junto com o `manifest.json`.

## 4. Conferência dos cortes baixados (obrigatória)
- Fazer uma folha de contato de cada corte (um quadro a cada 1,5–3 s) e olhar os 4 cantos ampliados: marcas d'água,
  placar, legendas embutidas, logos, efeitos (neve, partículas, flash) e montagens com corte a cada segundo.
- **A detecção de cena não pega tudo:** transições rápidas, flashes e filtros de scenepack passam despercebidos.
  Nos trechos escolhidos, conferir quadro a quadro a cada 0,25 s e anotar onde cada cena começa e termina.
- **Conferir o conteúdo:** o jogador aparece mesmo (a jogada é dele?) e o lance citado está no trecho
  (a "bicicleta" tem que mostrar a bicicleta).
- **Registrar no fim da lista de cortes:** os cortes reprovados (e o motivo) e as janelas boas de cada corte usado.

## 5. Edição (EDL em Python: `scripts/edl_<jogador>.py`)
- `at("frase", depois_de, end=False)` acha o tempo da frase na transcrição. Toda cena e todo card começam numa palavra da fala.
- **Cenas:** `sh(t, clip(corte, ss, slow))`, `img(arquivo, fx, fy, z0, z1, fit="blur")`, `card(type=..., ...)`,
  `split((corte, ss, t), ...)` (painéis lado a lado que entram com o nome de cada pessoa) e
  `dict(k="insta", img=..., box=..., lines=..., tHl=...)` (print com zoom e marca-texto).
- **Sobreposições:** `ov(t0, t1, type=..., ...)` (A.lower, A.frase, A.age, A.status, B.scores, B.mini, B.checklist).
- **Freeclips do jogador:**
  - `g(t)` pega a fonte da fila menos usada.
  - `gx(t, corte)` escolhe a fonte (o trecho sai do `_LEN`).
  - `gs(t, corte, ss, slow)` usa um trecho exato e conta o uso.
  - Quando a fila acaba, a edição cai nas entrevistas. Conferir que a mesma entrevista não entra duas vezes seguidas.
- **Tabelas por corte:**
  - `WATERMARK_CROP`: recorte (x0, y0, x1, y1) com a mesma proporção nos dois eixos.
  - `EXCLUDE`: trechos proibidos.
  - `SOURCE`, `TIER`, `INTERVIEW`, `SUPPORT` e `SOURCE_MAX`: usos e direitos de cada fonte.
  - `PAUSES`: pausas longas, com batida grave e câmera lenta.
- **Checagem (`--sheet-only`):** `python3 scripts/montar_video.py scripts/edl_<jogador>.py saida.mp4 --sheet-only` confere:
  - duração mínima de 2 s;
  - 🔴 até 3 s e 🟡 até 4 s, com até 2 usos por fonte (ou o valor de `SOURCE_MAX`);
  - fotos até 5%;
  - repetição a menos de 60 s;
  - apoio curto;
  - alternância A/B.
  Também lista as cenas. Corrigir até ficar só "regras: ok" (ou só os avisos de A/B que o Rafa pediu).
- **Procurar à mão:** clipe seguido dele mesmo, ou o mesmo clipe voltando depois de uma cena.

## 6. Prévia, revisão e entrega
1. Renderizar com `python3 scripts/montar_video.py scripts/edl_<jogador>.py deliverables/<jogador>_previewN.mp4`.
   Saem também as folhas de contato (`_folha_*.jpg`) e o relatório.
2. Conferir as folhas: início, meio e fim de cada cena, cantos, cards (texto centralizado e parado) e se a imagem
   corresponde à fala.
3. Mandar a prévia em baixa (540p ou 720p, `ffmpeg -vf scale=960:540 -crf 27`).
4. O Rafa revisa por minutagem. **Depois que o ritmo foi aprovado, as correções não mexem em nenhum tempo:**
   - um clipe substituído entra com exatamente a mesma duração;
   - um trecho cortado é coberto esticando o clipe anterior ou o seguinte (câmera lenta leve);
   - conferir com `diff` na lista de cenas que só mudou o `ss` ou a fonte.
5. Entregar em 1080p; para o upload, usar `--final` (crf 17). Subir como não listado e esperar a verificação de direitos autorais.

## 7. Cards (mg/cards.html)
- **Modelo A, "Quadra":** `A.title`, `A.lower` (nome + linha embaixo, centralizada), `A.vs`, `A.status` ("RÓTULO: VALOR", tudo
  na mesma fonte e tamanho), `A.quote`, `A.frase` (rótulo + frase), `A.age` ("16 ANOS" + linha centralizada), `A.hype` e
  `A.subscribe`.
- **Modelo B, "Placar":** `B.title` (capítulos), `B.counter`, `B.vs`, `B.scores` (placar compacto no canto),
  `B.checklist` (em tela cheia ou sobreposto; com `fill=True`, um quadro por painel do split, com os das pontas nos cantos do
  vídeo), `B.mini` e `B.cta`.
- **Teste rápido de um card:** `node scripts/render_mg.js mg/cards.html out.png 30 --alpha --stills 2 --hash '<json>'`.
