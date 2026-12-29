# Play Football RF — padrão do canal

## Identidade visual (obrigatória em toda animação)
- Cores: **marrom escuro** (predominante; é o piso de uma quadra de futsal marrom escura), **preto** e **branco**.
  Tokens em `mg/common.js` (`C.brown #3a2215`, `C.brownDeep`, `C.brownMid`, `C.brownLight`, `C.black #0a0908`, `C.white #f6f2ea`).
- Fontes: Anton (títulos e números), Bebas Neue (rótulos espaçados), Archivo Black (reserva). Arquivos em `mg/fonts/`.

## Motion graphics: padrão = Modelo A + Modelo B intercalados
- **Modelo A — "Quadra"** (`mg/styleA.html`): fundo de parquet marrom com as linhas da quadra se desenhando em branco,
  "#N" gigante vazado, texto subindo por máscara, barra preta com contador, carimbo "NO PAPEL", wipe preto diagonal.
- **Modelo B — "Placar"** (`mg/styleB.html`): painel de LED branco sobre preto com moldura de madeira marrom,
  números em odômetro, barras segmentadas, faixa de texto correndo, placar "PROMESSA × REALIDADE".
- Intercalar: alterne A e B ao longo do vídeo (por exemplo, títulos de seção em A e dados/placares em B), sem repetir
  o mesmo estilo mais de duas vezes seguidas.
- O Modelo C ("Recorte") foi descartado.
- Renderização: `node scripts/render_mg.js <pagina.html> <saida.mp4> 30` (1920x1080, 30 fps). Página dos cards do vídeo: `mg/cards.html#<json>`.
  Card sobreposto: `--alpha` gera .mov com transparência em PNG (sem perda e ~4x menor que o qtrle; um card longo em qtrle passava de 100 MB).

## Composição dos vídeos
- ~85% clipes do YouTube (freeclips, entrevistas, coletivas, treinos e bastidores do jogador; transmissão só nos lances-chave),
  fotos e prints no máximo 5% e ~10% motion graphics. As imagens devem corresponder à fala; use o Whisper para alinhar
  (`scripts/transcribe.py`).
- Imagens da FIFA (finais, Copa Árabe, Intercontinental): no máximo 4 s por clipe, em câmera lenta e com gráfico por cima.
- Guerras e conflitos: só em texto ou card, nunca imagens de míssil ou explosão.
- Música: Biblioteca de Áudio do YouTube (nem todo vídeo tem música; quando tiver, o Rafa manda as faixas). Volume baixo, para não
  atrapalhar a voz. Nos trechos em P&B (piada dos nomes) a música corta seco e só volta quando a imagem volta a ter cor.
  A faixa de cada trecho segue o clima que o Rafa pedir. No vídeo do pai do Neymar (Claude_Duet 02) ficou assim:
  Defying Gravity no começo e, com The Great Pig In The Sty, nos momentos tensos; Duty Calls nos polêmicos; Beat Your
  Competition no fim, quando a história acalma. A troca de faixa cai no começo de uma frase da narração. Volume aprovado:
  0,30 com ducking sob a voz (0,22 ficou baixo demais). Se o vídeo já estiver pronto, a música entra sem renderizar de novo
  (MODELO_EDICAO.md, seção 6).
- Roteiros: os áudios recebidos já estão verificados; se o roteiro tiver trechos que não estão no áudio, siga o áudio.
- Créditos das fotos do Commons: `images/credits.jsonl` (vão para a descrição do vídeo).
- Para cumprir os 10% de motion graphics, cards que podem ficar por cima do vídeo (títulos de estádio, contadores, frases, placares
  de jogo, listas) entram como sobreposição transparente sobre o clipe; só ficam em tela cheia os capítulos, as comparações, a frase
  que resume o caso, o CTA, o card de perfil do personagem principal (A.perfil, no nome completo dele) e as listas que o Rafa pedir
  em tela cheia.
- Cada card deve começar junto com a fala do que ele mostra, nunca antes. Exceção: o nome de uma pessoa citada (A.lower) entra junto
  com a primeira imagem dela (ver as regras da revisão do Musiala).

## Regras de edição (obrigatórias)
- **Clipes contínuos:** um clipe nunca é cortado para voltar a ele mesmo logo em seguida. Não divida um clipe em dois cortes
  seguidos; se a cena é longa, deixe o trecho rodar contínuo ou troque por outro vídeo.
- **Sem cortes ou efeitos internos:** escolha trechos sem cortes de edição, transições ou efeitos do vídeo original
  (use detecção de cena para achar uma janela limpa do tamanho da cena).
- **Duração mínima de cena: 2 s.** Nenhuma imagem ou clipe pode aparecer e sumir em menos de 2 s.
- **Sem repetição próxima:** o mesmo trecho de vídeo não pode reaparecer pouco tempo depois (no mínimo ~60 s de distância
  e, de preferência, outro momento do clipe).
- **Nada parado:** nenhuma tela pode ficar estática (animação sem movimento ou imagem congelada). Fotos sempre com Ken Burns
  e cards com movimento contínuo até o fim.
- **Sem marcas d'água nem textos de terceiros:** nada de logos de canais, "The memories I make", PowerDirector, InShot,
  botões de inscrever, legendas embutidas ou caixas de texto do vídeo original. Use um zoom leve ou recorte para escondê-los;
  se não der, não use o trecho.
- **Sem bordas pretas**, sem a mão de quem filma tapando a imagem e sem pessoas falando para a câmera (entrevistas, vlogs
  em selfie) quando isso não tem relação com a fala.
- **A imagem tem que corresponder à fala.** Confira o que aparece de fato (ex.: "974 em construção" precisa ser o 974, não
  outro estádio). Não use fotos com políticos (ex.: Bolsonaro) nem imagens militares.
- **Momentos-chave pedem a imagem certa** (ex.: "Messi levantando a taça" mostra o Messi com a taça).

## Regras acrescentadas no vídeo do Musiala
- **Vídeo de jogador: o jogador aparece em quase todas as cenas** (treinos, entrevistas, coletivas, bastidores, jogadas).
  Pessoas citadas, estádios e cidade entram só como apoio curto; cards de texto ficam por cima do vídeo do jogador.
- **P&B = piada dos nomes:** quando o narrador não consegue pronunciar um nome, a imagem fica em preto e branco da
  primeira sílaba da tentativa até a primeira palavra do roteiro depois dela (marcar pelo Whisper com tempo por palavra e
  conferir transcrevendo o trecho isolado). Nesses momentos, mostrar a foto da pessoa citada, com o nome correto na tela.
  Por isso, cenas sensíveis usam cor fria e dessaturada, nunca P&B.
- **Pausas:** ~0,3 s entre frases (vídeo dinâmico). Nos momentos de tensão e dúvida, pausas de 1,2 a 2,5 s, que servem de
  intervalo para anúncio. A imagem nunca para durante a pausa (câmera lenta + batida grave). Vídeo com **no mínimo 8 min**.
- **O roteiro do repositório não é lido em voz alta palavra por palavra:** comparar com o áudio e registrar as diferenças
  em `deliverables/diferencas_roteiro_audio.md` (trechos cortados, nomes trocados). Os cards seguem o áudio.
- **Temas de epilepsia ou convulsão:** nenhum flash, estrobo ou piscada no vídeo inteiro.
- **Download de vídeos:** o YouTube bloqueia download e miniaturas completas a partir da nuvem. Daqui só é possível buscar
  (`scripts/yt_search.sh`) e conferir as miniaturas públicas (`scripts/thumbs.py`, a 25/50/75% do vídeo). O download é
  feito em outro computador com `scripts/baixar_cortes.py`, que lê `deliverables/lista_cortes_youtube.md`, ou, num Mac,
  pelo Terminal com os scripts gerados por `scripts/preparar_mac.py` (baixar e enviar para o GitHub; passo a passo em
  `MODELO_EDICAO.md`, seção 3). **Os dois scripts vão como arquivo** (`baixar_cortes_<slug>.sh` e `enviar_cortes_<slug>.sh`):
  gravados junto com a lista de cortes (`deliverables/mac/`; no Claude_Duet, `videos/<vídeo>/entregas/mac/`), enviados no
  chat como arquivo para o Rafa baixar e mencionados no resumo; nunca colados no chat como bloco `cat <<'FIM_DO_SCRIPT'`.
- **Download sem recomprimir** (aprendido no vídeo do Mundial, num Mac de 1,8 GHz dual-core): recodificar os cortes
  (`--force-keyframes-at-cuts` ou recompressão para caber em 95 MB) levaria de 1,5 a 3 dias. O script copia o trecho sem
  recodificar (minutos) e divide em partes, também sem recodificar, o corte acima de 95 MB (`NN_k.mp4`, `NN_k_2.mp4`...; o início
  de cada parte fica no `manifest.json`). A cópia começa no quadro-chave anterior, então o corte pode começar alguns segundos antes:
  os tempos da EDL saem sempre do arquivo baixado. No macOS o ffmpeg estático não acha os certificados ("certificate verify failed",
  erro 251): o script exporta os do sistema e passa `-ca_file`; se mesmo assim falhar, baixa o vídeo inteiro e corta no computador
  (plano B). O aviso "No supported JavaScript runtime" não impede o download (deno é opcional). Para parar: Ctrl+C ou fechar o
  Terminal com "Terminate"; ao rodar de novo, os cortes prontos são pulados. Nunca pedir cookies ou senha do YouTube.

## Animações (legibilidade)
- Textos pequenos nunca em LED pontilhado: no modelo Placar, títulos, rótulos e cabeçalhos usam fonte sólida (Anton/Bebas)
  com brilho. O LED pontilhado fica só para palavras muito grandes em tela cheia (o nome do capítulo); dentro de painéis menores
  (B.mini, opções do B.cta e o "X" entre elas) a palavra grande também é fonte sólida com brilho, porque em pontos fica
  ilegível ("ARTILHEIRO", "CONTRATO", "INACEITÁVEL"). Acento e til em LED usam pontos finos; se ainda ficarem estranhos, fonte sólida.
- Todo texto precisa caber na área do painel (reduza a fonte ou encurte) e ficar centralizado na vertical e na horizontal
  dentro de retângulos e faixas.
- A centralização vertical usa a altura das maiúsculas (`txtMid` em `mg/cards.html`): acento e til ficam acima e não empurram
  o texto para baixo ("DEUTERONÔMIO 32:4", "1 JOGO • CAMPEÃO"). Setas entre palavras (`→`) ficam no meio das maiúsculas (`txtArrow`).

## Áudio
- Narração gerada no ElevenLabs com a voz clonada do Rafa: seguir `REGRAS_VOZ.md` (configuração, escolha da versão
  comparando com a voz real e as regras de pronúncia do Rafa). A narração é enviada ao Rafa antes da edição.
- Encurtar as pausas da narração para ~0,3 s, deixando o vídeo dinâmico. Pausa longa só nos momentos que o Rafa considera
  dramáticos ou pede; no vídeo do Garnacho ele vetou pausa longa depois de "perguntou por ele", depois de "Então, ele destruiu a
  própria carreira?" e antes do "Então é isso. Fui!": nesses pontos, ritmo normal. Na dúvida, ritmo normal.
- **Nunca cortar o fim das palavras:** o "s" final decai devagar (até ~-55 dB) antes do silêncio real (~-75 dB). Cortes e
  encurtamento de pausas usam limiar de -62 dB, com crossfade, nunca silêncio digital emendado a seco
  (`scripts/montar_edicao.py`). Conferir depois que não há corte seco no fim de fala.
- **Não acelerar a voz com time-stretch** (rubberband/atempo): mesmo 2,5% deixou o timbre diferente, robótico e com estalos.
  Para deixar a narração mais rápida, encurtar as pausas (`pausa`/`pausa_depois` no config de `scripts/montar_edicao.py`).
  Quando o Rafa pedir aceleração numa narração já pronta (1,12x; no vídeo 09 ficou 1,10x), acelerar com o Rubber Band R3 (`"acelerar_com": "rubberband3"`, CLI
  `apt-get install rubberband-cli`, versão 3). No vídeo 09: o atempo acelerou de forma irregular (trechos de 40 ms a até 1,6x) e
  cortou sílabas ("não é novidade pra ele", "Roberto Carlos", "respondeu pra ele", o "e" de "10 e 35"); o PSOLA (Praat) criou
  ronco em 63 Hz (+6 dB), abafou o agudo e abriu buracos de 10 ms no começo de palavras; o R3 ficou uniforme (até 1,25x), sem
  buracos e com o timbre a ±0,5 dB do original. O rubberband do ffmpeg é o motor antigo (R2), que deixou a voz robótica.
- Deixar 1 s de silêncio depois da última fala; a música termina com fade-out de 4 s.
- **Mix da voz: só o básico** (pedido do Rafa em 29/12/2026: "a qualidade que vem do ElevenLabs já é boa"), **sem EQ, compressor,
  de-esser nem redução de ruído**. No vídeo 09 o EQ de casamento + compressão + presença + -14 LUFS mudou o timbre da voz e incomodou o Rafa.
  A EDL usa `VOZ_TRATADA = True` para o `montar_video.py` não tratar a voz.
- **Volume da narração: cada arquivo no volume original** (pedido do Rafa em 29/12/2026: "deixe todos arquivos no volume que estava no
  original e só mexa no ganho geral se necessário"). Nada de igualar arquivos nem de nivelar frase por frase: o nivelamento
  (`masterizar_narracao.py nivelar`) criou variações de volume que o Rafa não ouvia no original e foi reprovado. Só um ganho geral, e só
  quando precisa. Depois, o Rafa achou o trecho do KSI alto demais e a versão em -20 LUFS mais clara: ficou aprovado o ajuste lento
  (`masterizar_narracao.py suave`: só onde o volume de 3 s sai de ±1,5 dB da mediana, no máximo ±4 dB e ~1 dB/s, sem degrau entre
  frases) e o ganho geral até -20 LUFS (`final`).
- **Volume do vídeo:** a voz mono conta 3 dB a mais no estéreo. No vídeo 09 (narração em -20, mistura com música em -17), levar o
  vídeo a -14 LUFS (`masterizar_narracao.py final mistura.wav video.wav -14`) fez o limitador reduzir mais de 1 dB em 1,8% do tempo
  (no máximo 2,8 dB, só nos picos); a -16, 0,1%. Nunca levar o arquivo mono sozinho a -14: o limitador cortava até 12 dB em 27% da fala.
- **Música sob a voz:** `scripts/mixar_musica.py`, com o volume proporcional ao da voz: 0,30 com a voz em -16 LUFS (vídeo 02), 0,19 com a voz em -20 (vídeo 09). A música desce
  14 dB antes da voz, fica baixa nas pausas curtas (até 0,8 s) e sobe em 0,5 s só nas pausas de verdade. O sidechaincompress antigo
  (release de 400 ms) subia a música 16 dB em cada pausa de 0,3 s e cobria o fim das palavras fracas (o "trinta" do vídeo 09).

## Revisão antes de entregar
- Conferir os 4 cantos de cada clipe ampliados (marcas d'água pequenas como "4K Qatar Walks", "AA" da Anadolu, "J UTAH"
  só aparecem assim). Não usar vídeo de agência de notícias nem gravação de tela de transmissão (placar/bug de TV na tela).
- Antes de aprovar, gerar folha de contato de todas as cenas (início, meio e fim de cada uma) e conferir cada item destas
  regras e do roteiro (cards pedidos, imagens sugeridas, proporções: fotos até 5% e ~10% de motion graphics, regras FIFA/guerra).
  Só entregar depois disso.

## Regras acrescentadas no vídeo do Garnacho
- **Vídeos e imagens predominantemente do jogador:** clipes e fotos de outras pessoas (Cristiano, técnicos, companheiros) e de
  estádios só quando a fala cita alguém, como apoio curto de no máximo 2 a 3 s. No resto do tempo o jogador fica na tela com
  card por cima. As fotos do Commons também são, na maioria, do jogador.
- **Direitos autorais (ver `deliverables/direitos_autorais.md`):** priorizar vídeo de torcedor (arquibancada, beira de campo), entrevistas
  e treinos sem logo, fotos do Commons e prints. Transmissão de jogo só em 2 ou 3 lances-chave por vídeo (2–3 s por uso, câmera lenta, sem áudio original, recorte do logo e card por cima); canal oficial só sem logo na tela. "No copyright"/"scenepack"
  de jogo é imagem de transmissão: no máximo 3–4 s por uso, transformada, e no máximo 2 usos por fonte. Reupload marcado como
  Creative Commons não vale. Subir primeiro como não listado e esperar a verificação de direitos autorais do YouTube Studio.

## Regras acrescentadas na revisão do vídeo do Garnacho (dezembro de 2026)
- **Highlights de no máximo 4 s por uso** (freeclip, scenepack ou transmissão). Vídeo de jogador = predominância de freeclips de
  highlights, entrevistas e closes dele desde o primeiro segundo (a abertura já começa com ele, de preferência em campo).
- **Fotos: no máximo 5% do vídeo.** Quando a fala cita alguém (Cristiano, técnicos, companheiros, jornalistas), mostrar essa pessoa
  em vídeo (entrevista, coletiva, canal próprio, por exemplo o UR · Cristiano). A pessoa citada só aparece quando o nome dela é falado.
- **Torcida filmada de longe:** evitar (o jogador precisa ser reconhecível). Vídeo de beira de campo pode, mas em minoria.
- **Sem repetir vídeo nem imagem** no mesmo vídeo, sempre que der.
- **Cards sem número de camisa** (nada de "17", "18" no bloco do nome) e sem siglas soltas ("NOV", "CHE", "TV"): no bloco marrom vai o
  ano ou fica sem bloco.
- **Idade em card próprio:** quando a fala diz a idade ("com 16 anos"), um card sobreposto mostra só "16 ANOS" (e, se pedido, uma linha
  embaixo, como "ESTREIA" ou "EMPRESTADO AO ASTON VILLA"), entrando junto com a fala. Mesmo modelo em todas as idades.
- **Capítulos:** todos com o mesmo card (Placar, "CAPÍTULO N" centralizado no painel), com pelo menos ~4 s na tela; o capítulo começa
  na frase que abre o assunto (ex.: "Final da Liga Europa" abre o capítulo da final).
- **Placares de jogo:** compactos, sobrepostos no canto inferior esquerdo do vídeo, com o título (competição e data) colado em cima do
  placar e os nomes dos times bem distribuídos no retângulo.
- **Listas e checklists de pessoas:** sobrepostas na parte de baixo da tela, por cima dos vídeos das pessoas, sem título quando a
  narração já diz o que é. Cards de lista em tela cheia só quando o Rafa pedir (ex.: "SEGUNDO O THE SUN:" no topo).
- **Citações (A.frase):** rótulo + frase entre aspas; o texto fica pelo menos 1 s depois do fim da fala. Toda fala ou declaração de
  uma pessoa citada ("classificou como inaceitável", "pediu calma") usa A.frase com o nome no rótulo, nunca B.mini.
- **Instagram e redes sociais:** print do post ou comentário real, com zoom no comentário e efeito de marca-texto passando da esquerda
  para a direita no ritmo da fala; o resto do print escurece. Por cima, só a frase-chave em A.frase. Textos de sites seguem como estão.
- **Textos centralizados** dentro de cada retângulo ou área reservada (conferir em still ampliado) e **parados**: nenhuma letra pode
  tremer ou deslizar depois de entrar (posições inteiras, sem escala animada no texto, sem grão por cima de texto pequeno).
- O narrador pede animação "menor e sobreposta" quando o card é só um dado: preferir sobreposição a tela cheia nesses casos.
- **Posição do B.mini (quadro de dado sobreposto, retangular ou quadrado):** no canto inferior direito, baixo (padrão do
  `mg/cards.html`). O quadro retangular fica sempre na mesma altura, com ou sem a faixa branca embaixo (`sub`), para quadros seguidos
  não pularem; a faixa fica centralizada embaixo do quadro e termina a 34 px da borda de baixo (ver as regras do vídeo do Caça-Rato).

## Regras acrescentadas na aprovação do vídeo do Garnacho (dezembro de 2026)
- **Modelo de produção:** seguir `MODELO_EDICAO.md` (narração → transcrição → pesquisa → lista de cortes → conferência dos cortes
  baixados → EDL → checagem → prévia → correções → 1080p). O vídeo do Garnacho (`scripts/edl_garnacho.py`) é o exemplo aprovado.
- **Um vídeo por cena:** nenhum clipe pode mostrar dois vídeos ou fragmentos de menos de 1 s (scenepacks escondem cortes que a
  detecção de cena não pega). Conferir quadro a quadro a cada 0,25 s, principalmente na abertura. Se sobrar um fragmento, esticar o
  trecho anterior (câmera lenta leve) para cobrir o espaço dele.
- **O lance tem que ser do jogador e o lance citado tem que aparecer** ("acerta uma bicicleta" mostra a bicicleta acontecendo).
- **A.status:** cada linha no formato "RÓTULO: VALOR" ("GOLEIROS RESERVAS: 2", "GARNACHO: FORA"), com rótulo e valor na mesma
  fonte e no mesmo tamanho. Todas as linhas do card no mesmo tamanho; o quadro cresce até 1000 px e, se a linha ainda ficar pequena,
  resumir o texto ("CUNHADO DO PRESIDENTE DO PAÍS"). Sem os dois pontos (`sep=" "`) só quando o Rafa pedir.
- **Linhas de apoio dos cards** (a linha embaixo do nome no A.lower, a linha embaixo da idade no A.age) ficam centralizadas na faixa
  reservada para elas.
- **Nomes sobre um split de vídeos:** um quadro por painel, encaixado na largura do vídeo daquela pessoa e sem invadir o painel
  vizinho; os quadros das pontas encostam nos cantos do vídeo (`B.checklist` com `fill=True`).
- **Correções depois de aprovar o ritmo:** não mudar a posição de nada. Um clipe substituído entra com exatamente a mesma duração e
  um trecho cortado é compensado pelo clipe anterior ou pelo seguinte, para que narração, imagens e cards continuem no mesmo lugar.
- **Prévias sempre em 540p** (pedido do Rafa em 15/12/2026; vale para todas, inteiras, por trecho ou só com as correções); a
  versão corrigida final vai em 1080p.

## Regras acrescentadas na revisão do vídeo do Musiala (dezembro de 2026)
- **Legibilidade dos cards:** toda palavra precisa ser lida de primeira no celular. Nada de LED pontilhado em painel pequeno (ver
  "Animações"). Num card de várias linhas (rótulo, palavra grande, linha de apoio), o espaço entre as linhas é igual e o bloco fica
  centralizado no quadro.
- **Tempo de leitura:** card sobreposto com dado ou palavra fica pelo menos ~3,5 s na tela (1,5 s foi rápido demais).
- **Nome de pessoa citada (A.lower):** entra junto com a primeira imagem da pessoa e sai quando o vídeo dela sai, para o nome ficar
  o tempo todo em que ela aparece.
- **Split de pessoas:** cada pessoa centralizada no seu painel (rosto no meio do painel, sem ficar cortada na divisória).
- **Textos de sites e redes sociais sempre em português:** o print entra traduzido com a mesma diagramação do site (como a tradução
  automática do navegador; `scripts/traduzir_print.js`) ou, quando o texto é curto, com a tradução na tela (A.frase, como no post que
  o Olise curtiu). Vale para legendas de post, comunicados e notas oficiais.
- **Marca-texto:** grifa o trecho com as palavras inteiras (nunca metade da primeira ou da última palavra) e termina antes de a imagem
  mudar. Em página de fundo escuro, marca-texto amarelo com o texto escurecido por cima.
- **Frase que resume o caso:** uma frase só vira um card com a frase inteira escrita (A.sentence), cada trecho entrando junto com a
  fala e a palavra-chave carimbada. Não dividir a frase num card de comparação.
- **A animação segue o sentido da fala:** B.mini é para um dado ou uma palavra; não usar "?" como palavra grande. Contraste com dúvida
  ("o talento continua ali, mas o corpo deixa?") vira painéis com ✓ e ? (B.checklist sobreposto).
- **Evento ou lugar citado num vídeo de jogador** ("na Eurocopa de 2024, em casa"): mostrar o jogador naquele evento, não o estádio
  ou a torcida. Se o trecho bom for curto, esticar com câmera lenta interpolada (`clip(..., interp=True)`), sem congelar.
- **Fim do vídeo:** a imagem termina com fade-out no último segundo.
- **Correções:** antes de renderizar, comparar o início de todas as cenas com a versão anterior (têm que ser iguais) e mandar ao
  Rafa um arquivo só com os trechos corrigidos para ele aprovar.

## Regras acrescentadas no vídeo do Mundial injusto (dezembro de 2026)
- **Texto dos quadros de dado (B.mini):** a linha de cima continua na palavra grande e na linha de baixo, formando uma frase
  ("O MUNDIAL COM / 5 / INJUSTIÇAS", "PALMEIRAS TEVE / 2 / JOGOS EM 3 DIAS", "O MAMELODI TEM"), ou termina com dois pontos quando o dado é o
  valor de algo ("SAFONOV:", "ESTÊVÃO → CHELSEA:", "RECEITA DO PALMEIRAS EM 2025:"). Quadros desse tipo lado a lado ficam alinhados
  na mesma altura e com o texto branco centralizado.
- **Rótulos de cima do A.vs com dois pontos** quando apresentam o valor de baixo ("SUL-AMERICANO:", "EUROPEU:", "PALMEIRAS:", "PSG:").
  Conferir os outros cards do vídeo e aplicar o mesmo padrão em todos.
- **Card com muito texto:** reduzir a fonte só naquele card (`scale=0.82` no B.mini) e só quando o Rafa pedir; o padrão continua igual.
- **Valor em moeda estrangeira:** a conversão para reais vem entre parênteses ("€ 837 MI" e, embaixo, "(CERCA DE R$ 5,3 BI)"), com o câmbio
  usado na pesquisa do roteiro.
- **Separadores em títulos e linhas de apoio:** "•" entre as partes, inclusive antes da data ("SÁBADO • 05/12/2026").
- **Opinião do narrador:** o card se chama "MINHA OPINIÃO" (não "PRA MIM").
- **Parentesco explícito no A.lower:** escrever a relação inteira ("O FILHO DO PRESIDENTE DA CAF • COMANDA O MAMELODI").
- **Sequência de datas com intervalo curto** ("campeão no dia 30, de novo 8 dias depois e estreou 3 dias depois"): usar
  `B.timeline` sobreposto, com os pontos acendendo junto com a fala e os intervalos ("8 DIAS", "3 DIAS") escritos na linha. Aprovado
  pelo Rafa no card do Botafogo 2024; preferir a linha do tempo a checklist, lista de status ou quadro de dado nesses casos.
- **Revisão dos cards:** mandar folhas com o quadro final de cada card (não o meio da animação) e, depois das correções, só os cards
  alterados.

## Regras acrescentadas no vídeo Neymar x Caça-Rato (dezembro de 2026)
- **Placares compactos simétricos (B.scores sobreposto):** o espaço entre o nome do time e o número é igual dos dois lados
  ("SANTA CRUZ 1" e "1 BETIM"), medido pela tinta das letras, e a margem entre o texto e a borda também. O tamanho da letra dos nomes
  não muda: é a largura do quadro que se ajusta ao texto (fica mais estreito com nomes curtos, nunca menor que o título colado em cima).
  `pad` (margem, 44) e `gap` (nome ↔ número, 56) só mudam quando pedido.
- **B.mini mais baixo:** o quadro retangular desceu 40 px; a faixa branca (`sub`) fica 18 px abaixo do quadro, com 62 px de altura.
  `tSub` escolhe quando a faixa entra (padrão 1,3 s).
- **"+" na palavra grande** ("160 + GOLS"): o "+" fica no meio, entre o número e a palavra, com espaço igual dos dois lados e
  centrado na altura das maiúsculas (no Anton ele fica baixo; o `B.mini` sobe ele sozinho quando a palavra tem " + ").

## Regras acrescentadas no vídeo Grêmio x Mirassol (dezembro de 2026)
- **Ponto de interrogação nos cards:** a frase que é pergunta sempre termina com "?" ("POR QUE NÃO QUIS EMPATAR?",
  "COMO UM JOGO MUDOU A REGRA?"), em vez do ícone "?" na frente dela. Pedido do Rafa em 21/12/2026.
- **Fluxo de produção:** seguir a seção 0 do `MODELO_EDICAO.md` (roteiro → texto da voz no chat → narração 1,12x aprovada →
  transcrição → cards e simulações aprovados → cortes → edição → correções em 540p → 1080p final).
- **Card de número** entra junto com a fala do número.
- **Cards sobrepostos:** card ao lado do placar fica menor e com a base alinhada à base do placar; dois cards na tela saem juntos;
  o card sai quando o clipe troca. Se um card cobre o assunto do clipe, trocar o clipe.
- **Escolha dos clipes:**
  - Dar preferência a vídeo oficial, coletiva e treino; evitar vídeo de torcida e vídeo filmado por torcedor.
  - Nada de estádio filmado de longe nem de encher o trecho com vídeos de estádio ou torcida; não repetir o mesmo clipe.
  - Nenhum clipe com logo de emissora ou tarja de nome de TV ou site; nada de criança ou pessoa aleatória em destaque.
  - Jogador enquadrado mais alto na tela (não muito embaixo) e sem zoom exagerado.
  - Clipe de gol termina quando a bola toca a rede; "mostre o gol" é o gol de fato, não a comemoração.
  - Pessoa citada: antes da fala dela, outros vídeos dela; quando entra o card com a frase, mostrar ela falando naquela entrevista.
  - Quando o narrador fala como santista, o trecho fica em P&B (mesma piada da regra dos nomes).
  - Conferir no vídeo final, com detecção de cena, que nenhum clipe ficou com menos de 1 s (a regra continua sendo 2 s por cena).
- **Música por capítulo:** começa com Beat Your Competition e só troca na virada de capítulo, quando o clima muda: Defying Gravity
  no começo, The Great Pig In The Sty nos tensos, Duty Calls nos polêmicos, Beat Your Competition nos calmos e no fim. Like That
  não tem clima definido. No vídeo 09 (Speed) o Rafa pediu preferência para Like That e Beat Your Competition (começa e termina com
  Beat Your Competition, que continua no capítulo 1; Like That do capítulo 2 ao 4, e a Beat Your Competition volta do começo
  no último capítulo); não precisa trocar em toda virada de capítulo, mas toda troca cai numa virada.
- **Card do versículo:** segue o modelo do card do vídeo dos 1000 gols do CR7 (Claude_Duet 05), que o Rafa mostrou em prints em
  29/12/2026: é o `A.frase` **por cima do vídeo** (barra marrom, a referência no rótulo preto, o versículo numa linha em Anton e o
  traço branco embaixo), não um card de tela cheia (`A.verse` e `A.sentence` com título não são esse modelo). Versículo longo fica em
  dois cards seguidos, com a mesma referência e o mesmo tamanho de letra (`tSize`); as aspas abrem no primeiro e fecham no último.
- **Correções:** mexer só nos trechos que o Rafa citou; nenhum outro clipe muda de lugar. Antes de renderizar o final, conferir o
  vídeo inteiro e renderizar uma vez só (abaixo de 500 MB, −14 LUFS).
