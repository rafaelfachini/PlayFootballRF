# Vídeos virais de futebol em canais pequenos

Página com os 50 vídeos de futebol mais vistos por idioma (pt, en, es, it, fr) na semana, nos últimos 3 dias
e nas últimas 24 horas. Critérios: canal com menos de 10.000 inscritos, vídeo com mais de 120 mil views, sem
highlights de jogadores nem melhores momentos, sem Shorts. Canais que postam mais de 1 vídeo por dia são aceitos.
Os limites ficam no topo de `api_collect.py` (`MIN_VIEWS`, `MAX_SUBS`) e de `build_page.py` (`TOP`, `MAX_UPLOADS_7D`).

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
