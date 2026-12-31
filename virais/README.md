# Vídeos virais de futebol em canais pequenos

Página com os 50 vídeos de futebol mais vistos por idioma (pt, en, es, it, fr) na semana, nos últimos 3 dias
e nas últimas 24 horas. Critérios: canal com menos de 10.000 inscritos, vídeo com mais de 120 mil views, sem
highlights de jogadores nem melhores momentos, sem Shorts. Canais que postam mais de 1 vídeo por dia são aceitos.
Os limites ficam no topo de `api_collect.py` (`MIN_VIEWS`, `MAX_SUBS`) e de `build_page.py` (`TOP`, `MAX_UPLOADS_7D`);
`api_collect.py ... --max-subs 5000 --min-views 120000` muda os limites numa coleta, e a página lê os limites usados no arquivo.
De 14/12 a 20/12/2026 o limite foi de 5.000 inscritos; a partir de 22/12/2026, volta a ser de 10.000 (`--max-subs 10000`).
Regra das 24 horas: só a lista das últimas 24 horas aceita vídeos a partir de 30 mil views (`MIN_VIEWS_24H`,
`--min-views-24h`); semana e 3 dias continuam com 120 mil.

## Por que buscar por tema

A busca do YouTube devolve no máximo ~350 resultados por termo, e um termo genérico ("futebol", "fútbol") enche essa lista
com canais grandes e Shorts. Teste de 4/12/2026: "futebol" ordenado por views na semana não traz o vídeo do Efeito Mandela
(808 mil views, "futebol" no título), mas "musiala" e "garnacho" trazem os virais de canais pequenos em 1º lugar.
Por isso a coleta principal é `collect_temas.py`: ~300 temas por idioma (jogadores, técnicos, clubes, seleções, formatos
narrativos e os assuntos da semana tirados dos títulos já coletados), com o filtro de duração da busca (4–20 min e +20 min),
que já tira os Shorts. Limitação: vídeos de 3 a 4 min ficam fora desse filtro.

## Como rodar (precisa da chave da YouTube Data API)

A chave fica no ambiente da sessão: variável `YOUTUBE_API_KEY`, ou network secret de `www.googleapis.com`
no cabeçalho `X-Goog-Api-Key`.

```bash
pip install -q requests langdetect
```

```bash
python3 virais/collect.py /tmp/raw.json
```

```bash
python3 virais/collect_temas.py /tmp/temas.json /tmp/raw.json
```

```bash
python3 virais/api_collect.py /tmp/raw.json,/tmp/temas.json /tmp/api.json --no-search --sem-envios
```

```bash
python3 virais/build_page.py /tmp/api.json virais/index.html virais/dados/revisao_AAAA-MM-DD.json
```

Se o `langdetect` não compilar, rode antes `pip install --ignore-installed setuptools wheel`.

- `collect.py` / `ytsearch.py`: busca inicial no YouTube (500 buscas por termos de futebol nos 5 idiomas,
  vídeos longos e Shorts). Resultado já salvo em `dados/candidatos_2026-12-04.json` (vídeos com 120 mil+ views).
- `api_collect.py`: confere pela API views, inscritos, data de publicação e frequência de postagem, e faz
  buscas extras por idioma (~7 mil unidades da cota diária de 10 mil).
- `build_page.py` + `template.html`: aplica os filtros e gera a página (`build_page.py dados.json saida.html [bloqueio.json]`,
  onde `bloqueio.json` é uma lista de IDs descartados na revisão manual, ou `{"bloqueio": {id: motivo}, "idioma": {id: "en"}}`).
- `api_temas.py saida.json`: busca por tema pela API oficial (81 buscas, ~8.100 unidades), para quando a busca do site
  estiver bloqueada. Saída no formato `{"videos": [{"id", "hits"}]}`, aceita por `api_collect.py`.
- Na revisão, `"nota": "..."` vira um item a mais em "Como a lista foi feita".
- `collect.py --extra`: segunda rodada de buscas em italiano e francês.
- `collect.py --longos` e `--longos2`: rodadas só de vídeos longos nos 5 idiomas (react, podcast, notícias de clube, vlog, live…).
- `api_collect.py` aceita vários arquivos separados por vírgula, inclusive uma saída anterior dele mesmo (reaproveita os IDs).
- Shorts: `api_collect.py` marca `short` (até 3 min e vertical, pela miniatura `oardefault` ou pela nitidez da `hqdefault`);
  `api_collect.py dados.json saida.json --shorts-only` refaz a marcação num arquivo já coletado, sem gastar cota.

## Coleta de 4 de dezembro de 2026

- `dados/api_2026-12-04.json`: dados da API, 699 vídeos de canais com menos de 10 mil inscritos e mais de 120 mil views.
- `dados/candidatos_temas_2026-12-04.json`: busca por tema (4.878 buscas; vídeos com 60 mil+ views na busca).
- `dados/revisao_2026-12-04.json`: revisão manual pelas miniaturas (motivo de cada descarte e idiomas corrigidos).
- Cota usada: ~9.300 unidades (as buscas no site do YouTube não gastam cota; só a conferência pela API).
- Semana: português 32, espanhol 31, inglês 11, francês 2, italiano 0. Em inglês, quase tudo que viraliza em canal pequeno
  são lives de simulação, ASMR e outros assuntos; em italiano e francês a busca devolve quase só conteúdo de outros idiomas.

## Coleta de 14 de dezembro de 2026 (canais com até 5 mil inscritos)

- `dados/candidatos_2026-12-14.json`: busca geral no site (`collect.py`, vídeos com 60 mil+ views na busca).
- A busca por tema no site (`collect_temas.py`) foi bloqueada pelo YouTube (HTTP 403) depois de ~1.000 das 4.881 buscas, e o
  resultado parcial se perdeu. No lugar dela: `api_temas.py` → `dados/api_temas_2026-12-14.json` (81 buscas, 2.845 IDs).
- `dados/api_2026-12-14.json`: dados da API (`--max-subs 5000`); `dados/revisao_2026-12-14.json`: revisão manual.
- Cota usada: ~8.200 unidades.
- Semana: português 23, espanhol 20, inglês 11, francês 1, italiano 0. Cobertura menor que a de 4/12 por causa do bloqueio.

## Atualização automática (toda segunda-feira, 6h de Brasília)

Uma tarefa agendada desta sessão refaz a lista com os mesmos critérios (até 10.000 inscritos, 120 mil views, 30 mil nas 24 h):

1. `collect.py` (busca geral no site) e `collect_temas.py` (busca por tema no site). Se o site responder 403, não insistir:
   usar `api_temas.py` (gasta ~8.100 unidades da cota).
2. `api_collect.py geral.json,temas.json api.json --no-search --sem-envios --max-subs 10000`.
3. Revisão manual: copiar a última `dados/revisao_*.json` para a data do dia (os bloqueios se acumulam), olhar as miniaturas
   dos vídeos novos e bloquear highlights/transmissões, videogame/simulação, outros esportes e assuntos; corrigir idiomas;
   trocar ou apagar a `nota`.
4. `build_page.py`, conferir as capturas, republicar o artifact "Virais de Futebol", atualizar este README e enviar ao branch.

## Atualização de 17 de dezembro de 2026 (automática)

- Busca do site liberada de novo: `collect.py` (500 buscas, 15.093 vídeos) e `collect_temas.py` (4.881 buscas, 73.536 vídeos)
  completas, sem 403. `dados/candidatos_2026-12-17.json`: vídeos com 60 mil+ views na busca.
- `dados/api_2026-12-17.json`: 286 vídeos de canais com até 5 mil inscritos; `dados/revisao_2026-12-17.json`: revisão manual
  (114 vídeos novos descartados, quase todos simulações "Messi vs Ronaldo", ASMR, filmes e lances de jogo).
- Cota usada: ~430 unidades.
- Semana: português 18, espanhol 30, inglês 17, francês 1, italiano 0. Últimas 24 horas: espanhol 9, português 4, inglês 1.

## Atualização de 20 de dezembro de 2026 (a de sexta, 18/12, chegou com atraso)

- Busca do site completa, sem 403: `collect.py` (14.837 vídeos) e `collect_temas.py` (4.881 buscas, 72.971 vídeos).
  `dados/candidatos_2026-12-20.json`: vídeos com 60 mil+ views na busca.
- `dados/api_2026-12-20.json`: 272 vídeos de canais com até 5 mil inscritos; `dados/revisao_2026-12-20.json`: 99 vídeos
  novos descartados (simulações "Messi vs Ronaldo", ASMR, filmes, transmissões ao vivo e lances de jogo).
- Cota usada: ~420 unidades.
- Semana: português 16, espanhol 25, inglês 14, italiano 1, francês 1. Últimas 24 horas: espanhol 14, português 6, italiano 2.

## Atualização de 22 de dezembro de 2026 (volta ao limite de 10 mil inscritos)

- `collect.py` completa (14.721 vídeos). `collect_temas.py` levou 403 do site perto do fim (depois de ~4.500 das 4.881 buscas)
  e parou sozinha, salvando o parcial: 55.553 vídeos. `dados/candidatos_2026-12-22.json`: vídeos com 60 mil+ views na busca.
- `dados/api_2026-12-22.json`: 354 vídeos de canais com até 10 mil inscritos; `dados/revisao_2026-12-22.json`: 97 vídeos
  novos descartados (simulações "Messi vs Ronaldo", ASMR, beisebol, música, transmissões e lances de jogo).
- Cota usada: ~340 unidades.
- Semana: português 25, espanhol 38, inglês 22, francês 3, italiano 1. Últimas 24 horas: espanhol 19, português 9.

## Atualização de 24 de dezembro de 2026 (automática, chegou ~9 h atrasada)

- Busca do site completa, sem 403: `collect.py` (15.364 vídeos) e `collect_temas.py` (4.881 buscas, 72.517 vídeos).
  `dados/candidatos_2026-12-24.json`: vídeos com 60 mil+ views na busca.
- `dados/api_2026-12-24.json`: 428 vídeos de canais com até 10 mil inscritos; `dados/revisao_2026-12-24.json`: 115 vídeos
  novos descartados (simulações "Messi vs Ronaldo", ASMR, filmes, boxe, ciclismo, transmissões e compilações de lances).
- Cota usada: ~415 unidades.
- Semana: português 25, espanhol 38, inglês 42, francês 3, italiano 0. Últimas 24 horas: espanhol 11, português 9.

## Atualização de 31 de dezembro de 2026 (automática, no horário)

- `collect.py`: 15.281 vídeos. `collect_temas.py` foi bloqueado (403) perto do fim, com o parcial guardado (51.465 vídeos);
  a busca pela API não foi necessária porque o parcial já cobria quase todos os temas.
- `dados/api_2026-12-31.json`: 415 vídeos de canais com até 10 mil inscritos; `dados/revisao_2026-12-31.json`: 199 vídeos
  novos descartados (31 simulações "Messi vs Ronaldo", 5 highlights e jogos, filmes, música, política, notícias de celebridade,
  vídeos em indonésio); 4 vídeos de River Plate marcados como espanhol.
- Cota usada: ~334 unidades.
- Semana: português 34, inglês 36, espanhol 30, italiano 1, francês 0. Três dias: espanhol 10, inglês 9, português 8.
  Últimas 24 horas: português 13, espanhol 12, inglês 3, francês 1.
- A morte do goleiro Diógenes (Santos) domina o português: 6 vídeos, incluindo o 1º da semana (827 mil views).

## Atualização de 25 de dezembro de 2026 (automática, no horário)

- `collect.py`: 15.349 vídeos. `collect_temas.py` foi bloqueado (403) perto do fim, com o parcial guardado (53.806 vídeos);
  a busca pela API não foi necessária porque o parcial já cobria quase todos os temas.
- `dados/api_2026-12-25.json`: 383 vídeos de canais com até 10 mil inscritos; `dados/revisao_2026-12-25.json`: 62 vídeos
  novos descartados (simulações "Messi vs Ronaldo", ASMR, música, filmes, Papai Noel ao vivo, transmissões).
- Cota usada: ~343 unidades.
- Semana: português 24, espanhol 35, inglês 28, francês 3, italiano 0. Últimas 24 horas: espanhol 10, português 4, inglês 4.

## Busca especial de 26 de dezembro de 2026 (pedido avulso, fora da agenda)

- Critérios só desta vez: canais com até 40.000 inscritos, vídeos a partir de 50 mil views, só os períodos de 3 dias e 24 horas,
  até 100 vídeos por idioma. A página das quintas e sextas não mudou.
- `collect.py` completa (15.198 vídeos). `collect_temas.py` levou 403 perto do fim e parou sozinha, salvando o parcial (52.159
  vídeos); a busca pela API não foi necessária.
- `api_collect.py ... --max-subs 40000 --min-views 50000 --min-views-24h 50000 --raw-min 35000` → `dados/api_especial_2026-12-26.json`
  (1.342 vídeos de canais pequenos; cota ~400 unidades). `--raw-min` é opção nova: o piso do pré-filtro da busca (padrão 60 mil).
- Revisão: `dados/revisao_especial_2026-12-26.json` (parte da de 25/12; 264 vídeos novos olhados, 177 descartados).
- `build_page.py ... --top 100 --periodos 3dias,24h` (opções novas; sem elas a página continua igual) → `especial_2026-12-26.html`,
  num artifact separado ("Virais de Futebol — busca especial de 26/12").
- 3 dias: português 28, inglês 32, espanhol 35, italiano 4, francês 2. Últimas 24 horas: inglês 8, português 4, espanhol 4.
