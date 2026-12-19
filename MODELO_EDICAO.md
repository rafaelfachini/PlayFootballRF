# Modelo de produção dos vídeos (feito no vídeo do Garnacho e revisado no do Musiala, dezembro de 2026)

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
- **Prints de redes sociais e sites:** sem login nas contas do Rafa. Cobrir de preto logos de perfis que republicaram o post.
  Texto em outra língua entra traduzido: escrever um `scripts/prints/<nome>_pt.json` (blocos a apagar, fonte, tamanho, cor e o
  texto traduzido; trecho do marca-texto em `hl`) e rodar `node scripts/traduzir_print.js scripts/prints/<nome>_pt.json
  images/<nome>_pt.png`, que devolve os retângulos do marca-texto já com as palavras inteiras. Título claro sobre fundo com
  detalhes: apagar antes com `scripts/prints/limpar_titulo.py` (inpaint). Comparar lado a lado com o original (mesma altura das linhas).

## 3. Lista de cortes e download
- Escrever `deliverables/lista_cortes_youtube.md`, uma linha por corte, no formato que `scripts/baixar_cortes.py` lê:
  `NN. https://youtu.be/ID?t=S — m:ss–m:ss | m:ss–m:ss — [bloco] 🟢/🟡/🔴 descrição (recortes, trechos a pular)`.
- O Rafa baixa em outro computador (`deliverables/prompt_download.md`). O script deixa 4 s de margem em cada ponta e copia o
  trecho sem recodificar: a cópia começa no quadro-chave anterior, então tempo no arquivo ≈ tempo original − (início − 4) mais
  alguns segundos. Conferir o tempo exato no próprio arquivo (folha de contato da seção 4) antes de escrever a EDL.
- Os cortes chegam em `footage/cuts/NN_k.mp4`, junto com o `manifest.json`. Um corte acima de 95 MB vem em partes
  (`NN_k.mp4`, `NN_k_2.mp4`...); em `parts` do manifest, `offset` é o início de cada parte dentro do corte (tempo na parte =
  tempo no corte − offset). Se não precisar de nada nesse corte além do que está numa parte, usar só ela.
- **Download dos cortes no Mac pelo Terminal** (método do vídeo do Mundial; não precisa instalar Python, pip nem Homebrew):
  1. Daqui, gerar os dois scripts: `python3 scripts/preparar_mac.py <slug> "<título>" <repositório> <branch> <pasta dos cortes>`.
     Eles saem em `deliverables/mac/` (`baixar_cortes_<slug>.sh` e `enviar_cortes_<slug>.sh`, feitos a partir de `scripts/mac/`)
     e vão para o Rafa como arquivo: conferir (finais de linha LF, nenhum marcador `@@` sobrando, `bash -n` sem erro, número de
     cortes igual ao da lista), gravar no repositório junto com a lista (no Claude_Duet, `videos/<vídeo>/entregas/mac/`), fazer
     commit e push e enviar os dois arquivos no chat. Não colar o conteúdo no chat como bloco `cat <<'FIM_DO_SCRIPT'`.
  2. No Mac, o Rafa salva os dois na pasta onde quer os cortes (pode ser um HD externo), abre o Terminal, digita `bash ` (com
     espaço), arrasta o `baixar_cortes_<slug>.sh` para a janela e aperta Enter. Na primeira vez ele baixa sozinho o yt-dlp, o
     ffmpeg e o deno para a pasta `ferramentas/`. Os cortes saem em `cortes/`, sem recomprimir; acima de 95 MB viram partes
     (`NN_k_2.mp4`...) com os inícios em `cortes/partes.txt`. Se o ffmpeg não abrir o YouTube (certificados), baixa o vídeo
     inteiro e corta no Mac. Pode rodar de novo: o que já baixou é pulado.
  3. Depois, do mesmo jeito, roda o `enviar_cortes_<slug>.sh`: ele sobe os cortes para o GitHub em lotes de ~400 MB (lotes de
     1,5 GB davam "HTTP 400"), baixa só a pasta dos cortes do repositório, pula o que já está lá e retoma um lote que falhou.
     Na primeira vez o macOS pode pedir para instalar as ferramentas de linha de comando (git): clicar em Instalar e rodar de novo.
  4. Nunca pedir cookies, senha do YouTube ou o token do GitHub no chat: o git do Mac pede o login sozinho.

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
  `insta(img, box, lines, tHl, hlDur, color=..., dark=True)` (print com zoom e marca-texto; `dark` para página escura, com
  marca-texto amarelo `#ffd93b`). O marca-texto termina antes do fim da cena.
- **Câmera lenta forte num trecho curto:** `clip(corte, ss, slow, interp=True)` cria quadros intermediários (minterpolate).
- **Sobreposições:** `ov(t0, t1, type=..., ...)` (A.lower, A.frase, A.age, A.status, B.scores, B.mini, B.checklist, B.timeline).
  O A.lower de uma pessoa citada vai do início da imagem dela até a troca de vídeo; card de dado fica pelo menos ~3,5 s.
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
   Vídeo com música: `--music trilha.wav` (ducking sob a voz, volume baixo, fade-out de 4 s). A trilha tem silêncio total nos
   trechos `bw` do GRADE (corte seco na entrada do P&B e volta seca quando a cor volta); conferir o nível da trilha nesses trechos.
   **Música num vídeo já pronto, sem renderizar de novo** (feito no vídeo do pai do Neymar, Claude_Duet 02):
   - No EDL: `MUSICA = dict(volume=0.30, faixas={nome: (arquivo, fim_util)}, partes=[(0, nome), (at("começo da frase"), nome), ...])`.
     Cada parte começa no início de uma frase da narração, e a faixa de cada trecho segue o clima que o Rafa pediu.
     O `volume` no EDL é só anotação: o volume que vale é o do comando da mistura abaixo (o `montar_video.py --music` ainda usa 0,22).
     `fim_util` é o segundo em que a faixa acaba de verdade, antes do fade e do silêncio do fim do arquivo.
   - Trilha: `python3 scripts/trilha_musica.py <edl> trilha.wav`.
   - Mistura sobre o vídeo final, copiando a imagem. A narração é a já tratada, com os mesmos cortes do vídeo; T é a duração
     do vídeo:
     ```
     ffmpeg -i final.mp4 -i narracao.m4a -i trilha.wav -filter_complex "[1:a]aresample=48000,apad[v];[2:a]aresample=48000,atrim=0:T,afade=t=in:d=1,afade=t=out:st=<T-4>:d=4,volume=0.30[mus];[v]asplit[n1][n2];[mus][n1]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400[duck];[n2][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 320k -ar 48000 -t T -movflags +faststart final_musica.mp4
     ```
   - Conferir: −14 LUFS no total (`ebur128`) e a música audível nos trechos sem voz.
     No vídeo 02, o fim só com música ficou em −33 dB com o volume 0,30; com 0,22 ficava em −35,5 dB, baixo demais.
     Para mudar o volume, refazer só a mistura.
2. Conferir as folhas: início, meio e fim de cada cena, cantos, cards (texto centralizado e parado) e se a imagem
   corresponde à fala.
3. Mandar a prévia sempre em 540p (`ffmpeg -vf scale=960:540 -crf 27`), inteira, por trecho ou só com as correções.
4. O Rafa revisa por minutagem. **Depois que o ritmo foi aprovado, as correções não mexem em nenhum tempo:**
   - um clipe substituído entra com exatamente a mesma duração;
   - um trecho cortado é coberto esticando o clipe anterior ou o seguinte (câmera lenta leve);
   - antes de renderizar, comparar o início de todas as cenas com a versão anterior (têm que ser iguais) e conferir com `diff`
     na lista de cenas que só mudou o `ss` ou a fonte;
   - mandar ao Rafa um arquivo só com os trechos corrigidos (cada um com alguns segundos antes e depois e a minutagem na tela).
5. Entregar em 1080p; para o upload, usar `--final` (crf 17). Subir como não listado e esperar a verificação de direitos autorais.

## 7. Cards (mg/cards.html)
- **Modelo A, "Quadra":** `A.title`, `A.lower` (nome + linha embaixo, centralizada), `A.vs` (`ltop`/`rtop` com dois pontos quando
  apresentam o valor de baixo), `A.status` ("RÓTULO: VALOR", tudo na mesma fonte e no mesmo tamanho em todas as linhas; `sep=" "`
  tira os dois pontos, só quando pedido), `A.quote`, `A.frase` (rótulo + frase), `A.age` ("16 ANOS" + linha centralizada), `A.hype` e
  `A.subscribe`; `A.sentence` (a frase inteira em tela cheia, cada linha entrando com a fala, `box` = linha carimbada).
- **`A.perfil`** (card de perfil em tela cheia, aprovado no vídeo do pai do Neymar, Claude_Duet 02): fundo de quadra, a pessoa num
  retângulo de moldura branca à esquerda (vídeo ou foto, com aproximação lenta) e o nome ao lado em duas linhas (`l1`, `l2`). Serve
  para apresentar o personagem principal quando a narração diz o nome completo dele, no lugar do A.lower. Com `tS` (segundos desde
  o início do card, na fala da segunda pessoa) o retângulo troca para a segunda pessoa numa varredura, a palavra `drop` sai da
  segunda linha e entra a faixa branca `tag`. Exemplo: `l1="NEYMAR DA SILVA"`, `l2="SANTOS"`, `drop="JÚNIOR"`, `tag="(NEYMAR PAI)"`.
  - Quadros: `a`/`na` (pasta e número de quadros da 1ª pessoa, `0001.jpg`... a 30 fps; foto parada = um quadro só, `na=1`),
    `rateA` (abaixo de 1 desacelera o vídeo da 1ª pessoa para durar até a troca), `b`/`nb` (2ª pessoa). Extrair recortado no rosto,
    na proporção do retângulo (660x800), com a cabeça inteira e um pouco de ombro:
    `ffmpeg -ss <início> -i <corte> -t <s> -vf "crop=<w>:<h>:<x>:<y>,scale=660:800:flags=lanczos,fps=30" -q:v 2 <pasta>/%04d.jpg`
    (`h = w × 800/660`; o rosto no meio na horizontal e perto de 1/3 da altura).
  - Duração: da fala do nome até a cena seguinte. O card abre com a varredura preta (`wipeInA`) e fecha com `wipeOutA`.
- **Modelo B, "Placar":** `B.title` (capítulos), `B.counter`, `B.vs`, `B.scores` (placar compacto no canto, simétrico, com a largura
  ajustada aos nomes; `pad`/`gap` só quando pedido),
  `B.checklist` (em tela cheia ou sobreposto; com `fill=True`, um quadro por painel do split, com os das pontas nos cantos do
  vídeo; `ok=None` mostra "?" no lugar de ✓/✗), `B.mini` (um dado ou uma palavra, em fonte sólida, linhas com espaço igual: `head` em cima,
  `n` (número em odômetro) ou `big` no meio, `label` embaixo e `sub` na faixa branca centralizada embaixo do quadro, entrando em `tSub`; um " + " no `big` fica no meio das maiúsculas; fica sempre na
  mesma altura, sem precisar de `y`; `scale=0.82` diminui as letras de um card com muito texto, só quando pedido; `→` no `head` fica
  no meio das maiúsculas), `B.timeline` e `B.cta`.
- **`B.timeline`** (linha do tempo sobreposta na parte de baixo, para datas seguidas com intervalos):
  `points=[["LIBERTADORES", "CAMPEÃO • 30/11"], ["BRASILEIRÃO", "CAMPEÃO • 08/12"], ["CATAR", "ESTREIA • 11/12"]]` (nome em Anton,
  todos no mesmo tamanho; detalhe em Bebas), `gaps=["8 DIAS", "3 DIAS"]` (escritos na linha entre os pontos), `pos=[0, 8/11, 1]`
  (posição de cada ponto de 0 a 1, proporcional aos dias; sem `pos`, espaço igual), `title="BOTAFOGO • 2024"` (etiqueta branca colada
  em cima, à esquerda, opcional) e `cue={"ptT.0": at(...), "ptT.1": at(...), ...}` (cada ponto acende com a fala; a linha acesa
  cresce até ele no 0,7 s anterior). Exemplo aprovado: card de 3:27 do vídeo do Mundial injusto.
- **Centralização:** `txtMid` centraliza pela altura das maiúsculas (acentos não empurram o texto) e `txtArrow` sobe a seta `→`
  para o meio das letras.
- O vídeo termina com fade-out da imagem no último segundo (o montador faz sozinho).
- **Teste rápido de um card:** `node scripts/render_mg.js mg/cards.html out.png 30 --alpha --stills 2 --hash '<json>'`.
- **Mudou o `mg/cards.html`?** O nome de cada card renderizado leva o código compartilhado (`mg/common.js` e o que não é função
  de tipo) mais só a função do próprio tipo (`scripts/card_hash.py`). Mexeu só no `lower`? Só os A.lower renderizam de novo.
  Mexeu num ajudante compartilhado (bgA, frameB, ticker...)? Todos renderizam de novo. Depois apagar os arquivos que sobraram.
