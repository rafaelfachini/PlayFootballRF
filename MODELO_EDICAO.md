# Modelo de produção dos vídeos (feito no vídeo do Garnacho e revisado no do Musiala, dezembro de 2026)

Este é o passo a passo que levou o vídeo do Garnacho à aprovação. Use-o como modelo nos próximos vídeos.
As regras de conteúdo e de estilo estão em `CLAUDE.md`, as de voz em `REGRAS_VOZ.md` e as de roteiro em `PADRAO_ROTEIRO.md`.
O exemplo completo de edição é `scripts/edl_garnacho.py`.

## 0. Fluxo de produção (regra; definido no vídeo Grêmio x Mirassol, dezembro de 2026)

Ordem obrigatória de todo vídeo novo. Foi o jeito mais rápido de fechar um vídeo; as seções 1 a 7 detalham cada etapa e, onde
alguma delas divergir deste fluxo, vale o fluxo. No Claude_Duet cada etapa tem a sua pasta em `videos/NN_nome/` (copiar `_modelo/`).

1. **Roteiro** (`PADRAO_ROTEIRO.md`): no padrão de retenção dos vídeos que deram certo, sem frase com cara de texto de IA e sem
   indicação de cena. No fim, checagem dos fatos e fontes. Versículo depois do CTA, diferente dos já usados (`versiculos_usados.md`).
   Vai para `roteiro/` junto com o texto da voz e os títulos.
2. **Texto da voz no chat:** dividido em trechos, cada um no seu bloco de código (o botão de copiar facilita colar). O Rafa grava
   e sobe os trechos em `audios/narracao_bruta/`. Trecho já gravado não muda; correção de roteiro entra nos trechos que faltam.
   Nunca gerar narração no ElevenLabs sem o Rafa pedir.
3. **Narração montada:** pelo método de edição de áudio da seção 1 (partes na ordem, 0,3 s entre elas, 1,12x mantendo o tom,
   volume igualado por parte). Mandar a prévia para aprovação; a aprovada vai para `audios/narracao_final/`.
4. **Transcrição:** Whisper com tempo por palavra, em `transcricao/`. Se a narração foi editada direto pelo Claude Code, ele mesmo
   faz a transcrição pelo Whisper. Se o áudio foi editado primeiro pelo Claude Duet, o áudio editado é enviado ao Claude Code para
   ele gerar a transcrição. Cards, cenas e simulações seguem a transcrição (o áudio manda sobre o texto do roteiro).
5. **Cards e simulações primeiro, na nuvem:** a partir da transcrição, com o tempo de cada um. Mandar folhas com o quadro final de
   cada card e a prévia das simulações. **Nada de edição antes da aprovação.** Nas correções, mandar só os cards alterados.
6. **Cortes:** lista de cortes (seção 3). O Rafa baixa no PC e sobe em `cortes/` (acima de 95 MB em partes, com `partes.txt`).
   Conferir os cortes (seção 4) antes de escrever a EDL.
7. **Edição na nuvem:** EDL com os cards e simulações aprovados e a música por capítulo (`CLAUDE.md`). Para correções rápidas:
   renderizar a base cena por cena com cache (trocar um clipe renderiza só aquela cena) e montar os cards por cima depois;
   a prévia de uma correção renderiza só a janela do trecho.
8. **Correções e entrega:** o Rafa revisa por minutagem. Mexer só nos trechos que ele citou (nenhum outro clipe muda de lugar),
   clipe substituto com a mesma duração. Prévia em 540p só com os trechos corrigidos, com a minutagem na tela. Depois da aprovação,
   conferir o vídeo inteiro (folhas, cortes curtos com detecção de cena, cards) e renderizar o 1080p final uma vez só: abaixo de
   500 MB e em −14 LUFS. Mandar só o 1080p quando ele pedir só o 1080p.
9. **Publicação, quando pedida:** descrição, tags e comentário no padrão da seção 8 do `PADRAO_ROTEIRO.md`.

## 1. Narração (método de edição de áudio)

Este é o método de edição da narração. Ele substitui o anterior (pausas encurtadas com `scripts/montar_edicao.py`, sem aceleração).

1. **Gerar:** no ElevenLabs com a voz do Rafa, seguindo `REGRAS_VOZ.md`, só quando ele pedir. Normalmente ele mesmo grava e manda
   as partes (`parte_01.mp3`, `parte_02.mp3`... ou o nome que ele der), que ficam em `audios/narracao_bruta/`.
2. **Conferir as partes:** duração, formato e volume de cada uma (`ffprobe`, `volumedetect`) e onde estão os silêncios
   (`silencedetect=n=-40dB:d=0.25`). Não cortar nada do conteúdo nem mexer nas pausas internas sem o Rafa pedir.
3. **Aparar só as pontas de cada parte:** tirar o silêncio do começo e do fim com limiar de -45 dB, deixando 0,08 s de folga
   depois da última fala para não comer o fim das palavras (o "s" final decai devagar antes do silêncio real).
4. **Igualar o volume por parte:** normalizar cada parte separadamente (`loudnorm=I=-16:TP=-1.5:LRA=11`), para nenhuma soar mais
   alta que a outra. Ajuste de volume é sempre por parte ou por frase inteira, nunca palavra por palavra.
5. **Juntar na ordem:** partes em ordem com 0,3 s de silêncio entre elas (concat do ffmpeg, mono, 44,1 kHz). Guardar essa base
   sem aceleração (`*_1x.wav`) para refazer qualquer velocidade sem perder qualidade.
6. **Acelerar mantendo o tom:** `atempo=1.12` (padrão 1,12x, salvo outro valor pedido pelo Rafa), seguido de
   `loudnorm=I=-16:TP=-1.5:LRA=11` no arquivo inteiro. Exportar em MP3 192 kbps.
7. **Prévia para aprovação:** mandar a prévia com a duração. Nada vai para o repositório antes da aprovação. A aprovada vai para
   `audios/narracao_final/<video>_completa_112x.mp3`.

Comando de referência (uma parte e depois a montagem):

```bash
# cada parte: apara as pontas e normaliza
ffmpeg -i parte_01.mp3 -af "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 -ac 1 p01.wav
# 0,3 s de silêncio entre as partes
ffmpeg -f lavfi -i anullsrc=r=44100:cl=mono -t 0.3 gap.wav
# lista.txt: p01.wav, gap.wav, p02.wav, gap.wav ... (sem gap depois da última)
ffmpeg -f concat -safe 0 -i lista.txt -c copy narracao_1x.wav
ffmpeg -i narracao_1x.wav -af "atempo=1.12,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 -ac 1 -c:a libmp3lame -b:a 192k narracao_112x.mp3
```

**Ajustes e correções**
- **Pausa pedida pelo Rafa:** ajustar em passos de 0,1 s no ponto que ele indicar, medida como o silêncio antes da próxima frase.
- **Troca de uma parte:** substituir só aquela parte e refazer a montagem (passos 3 a 6); as outras partes, os 0,3 s e a
  velocidade ficam iguais.
- **Correção numa narração já aprovada:** só por emenda ou ganho local no trecho citado, sem refazer o resto.

**Transcrição**
- Whisper com tempo por palavra (`scripts/transcribe.py`), gerando `transcricao/<video>_final_words.json`.
- Se a narração foi editada direto pelo Claude Code, ele mesmo faz a transcrição pelo Whisper.
- Se o áudio foi editado primeiro pelo Claude Duet, o áudio editado é enviado ao Claude Code para ele gerar a transcrição.
- Comparar com o roteiro e registrar as diferenças em `deliverables/diferencas_roteiro_audio.md`. Cards e imagens seguem o áudio.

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

## 5.1 Montagem e checagem usadas no vídeo do campeão rebaixado (Claude_Duet 13, dezembro de 2026)
Edição aprovada quase sem correções. É o exemplo mais recente: `videos/13_campeao_rebaixado_champions/edicao/` no Claude_Duet.
- **Montar com `scripts/montar_rapido.py <edl.py> build/<nome>.mp4`** no lugar do `montar_video.py`: mesmo motor, com cache por cena e
  por trecho (~12 trechos). Trocar um clipe ou um card refaz só o trecho dele. Também gera a trilha e mistura a voz só com o básico.
- **Corte escondido que não é corte:** quando a detecção de cena acusa um flash ou uma fusão dentro de uma janela boa, o montador troca a janela
  por outra e avisa ("janela pedida X -> Y"). Ler esse aviso sempre. Se os quadros mostram que não há corte, acertar o `ss` ou liberar o ponto
  em `SCENE_IGNORE = {corte: [(a, b)]}`.
- **Simulações no EDL:** uma função `sim(nome, t0, t1, motor, **p)` registra a cena e os tempos da fala; `edicao/simulacoes.py` renderiza cada uma
  em `footage/cuts/sim_<nome>.mp4` e só refaz a que mudou. Regras e modelos em `REGRAS_SIMULACAO.md`.
- **Checagem das cenas prontas** (`build/<nome>/shots/`), antes de mandar a prévia:
  `python3 scripts/conferir_cenas.py <edl.py> build/<nome> cantos|bordas|cortes [início fim]`
  - `cantos`: folha com os 4 cantos ampliados de cada clipe (marca d'água pequena, placar, tarja);
  - `bordas`: fusão ou flash do vídeo original nos primeiros e nos últimos quadros da cena;
  - `cortes`: troca de plano, quadro preto ou imagem parada no meio da cena.
  O que ele acusa é para olhar quadro a quadro: câmera rápida e flash de fotógrafo também aparecem.
- **Card e clipe trocam juntos:** nome, lista de status e linha do tempo saem na troca do clipe. Capítulo fica pelo menos ~4 s.
- **Final:** 1 s de silêncio depois da última fala, com a imagem em fade-out e a música descendo em 4 s.
- **Correções:** comparar o EDL novo com o aprovado (início de todas as cenas igual, lista do que mudou em cenas e em cards) e conferir que só
  mudou o que o Rafa pediu. `scripts/trechos_correcoes.py` monta o arquivo só com os trechos corrigidos.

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
- **Modelo A, "Quadra":** `A.title`, `A.lower` (nome + linha embaixo, as duas centralizadas; `num` põe o ano no bloco marrom), `A.vs` (`ltop`/`rtop` com dois pontos quando
  apresentam o valor de baixo), `A.status` ("RÓTULO: VALOR", tudo na mesma fonte e no mesmo tamanho em todas as linhas; `sep=" "`
  tira os dois pontos, só quando pedido), `A.quote`, `A.frase` (rótulo + frase; `noBar=True` tira a barra, `ly=24` aproxima o rótulo da frase e encurta a barra), `A.age` ("16 ANOS" + linha centralizada), `A.hype` e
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
- **Novos no vídeo Grêmio x Mirassol (dezembro de 2026):**
  - `A.stamps` (carimbos grandes e tortos no meio da tela, um por fala: `words`, `times`, `rots`): `color="#e0241b"` deixa só o
    contorno duplo e o texto nessa cor, sem a caixa escura; `noDim=True` não escurece o vídeo por baixo. Sobreposto.
  - `A.topo` (faixa preta com o texto centralizado no alto, abrindo do meio, como "NO MESMO HORÁRIO"): `text`, `size` (64), `y` (70).
    Por cima de vídeo ou de simulação.
  - `A.interroga` (ponto de interrogação gigante no meio da tela, entra grande e diminui até sumir; `dur` = tempo total). Para a
    pergunta que fica no ar; não substitui o "?" no fim do texto dos cards.
  - `A.frase`: `ly` desce o rótulo e encurta a barra marrom, `twExtra` dá mais largura ao texto branco, `ty`/`tSize` mudam a
    posição e o tamanho do texto. Só no card em que o Rafa pedir.
  - `B.checklist` sobreposto: `ok="none"` deixa só o texto centralizado, sem ✓, ✗ ou "?".
  - `B.mini`: `h` muda a altura do quadro, `tNum`/`numDur` dizem quando o odômetro começa e quanto tempo leva para chegar ao número
    (para subir junto com a fala); "ª" e "º" no `big` e no `label` saem menores e no alto, como ordinal ("38ª", "2ª RODADA").
    Ao lado do placar, o mini fica menor (`w=600, h=250, scale=.76`) e com a base alinhada à base do placar.
  - `B.tabela` (tabela comparando dois times no modelo Placar, sobreposta): `title` centralizado no alto, `l`/`r` (nomes nas
    colunas), `rows=[[rótulo, valor esq., valor dir., destaque, tamanho], ...]` com `destaque="win"` (linha branca com ✓),
    `rowT` (cada linha entra com a fala; a anterior escurece, `dim=False` desliga), `w` (920). Serve para critérios de desempate.
  - Os mesmos tipos existem no motor em Python das simulações (`mg/simulacao/scripts/motor/cards.py`; usar só se o Rafa pedir).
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
