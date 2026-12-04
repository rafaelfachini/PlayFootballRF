# Vídeos virais de futebol em canais pequenos

Página com os 10 vídeos de futebol mais vistos por idioma (pt, en, es, it, fr) na semana, nos últimos 3 dias
e nas últimas 24 horas. Critérios: canal com menos de 7.000 inscritos, vídeo com mais de 150 mil views, sem
highlights de jogadores nem melhores momentos, sem canais que postam mais de 1 vídeo por dia.

## Como rodar (precisa da chave da YouTube Data API)

A chave fica no ambiente da sessão: variável `YOUTUBE_API_KEY`, ou network secret de `www.googleapis.com`
no cabeçalho `X-Goog-Api-Key`.

```bash
pip install -q requests langdetect
python3 virais/api_collect.py virais/dados/candidatos_2026-12-04.json /tmp/api.json
python3 virais/build_page.py /tmp/api.json virais/index.html
```

- `collect.py` / `ytsearch.py`: busca inicial no YouTube (500 buscas por termos de futebol nos 5 idiomas,
  vídeos longos e Shorts). Resultado já salvo em `dados/candidatos_2026-12-04.json` (vídeos com 120 mil+ views).
- `api_collect.py`: confere pela API views, inscritos, data de publicação e frequência de postagem, e faz
  buscas extras por idioma (~7 mil unidades da cota diária de 10 mil).
- `build_page.py` + `template.html`: aplica os filtros e gera a página (`build_page.py dados.json saida.html [bloqueio.json]`,
  onde `bloqueio.json` é uma lista de IDs descartados na revisão manual).
