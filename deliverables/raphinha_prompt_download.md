# Prompt para o Claude Code do outro computador (vídeo do Raphinha: cortes, fotos e prints)

Copie o bloco abaixo inteiro no Claude Code aberto na pasta do repositório PlayFootballRF.

```
Preciso baixar os cortes do vídeo do Raphinha ("O recorde impossível de Messi está em perigo") do canal PlayFootballRF e subir para a branch claude/determined-babbage-h47yrc. Faça nesta ordem e me avise de qualquer falha:

1. Prepare o repositório:
   git fetch origin claude/determined-babbage-h47yrc && git checkout claude/determined-babbage-h47yrc && git pull
   Confira que existem deliverables/raphinha_lista_cortes_youtube.md, deliverables/raphinha_fotos.json, scripts/baixar_cortes.py e scripts/baixar_fotos.py.

2. Dependências: confira se ffmpeg está no PATH (se não estiver, me diga como instalar no meu sistema antes de seguir). Depois rode:
   python3 -m pip install -U yt-dlp

3. Baixe os cortes (pasta própria, separada dos cortes do Musiala em footage/cuts):
   python3 scripts/baixar_cortes.py deliverables/raphinha_lista_cortes_youtube.md footage/raphinha
   São 68 vídeos e 85 cortes (footage/raphinha/01_1.mp4 até 68_1.mp4). O script grava footage/raphinha/manifest.json e recomprime sozinho qualquer arquivo acima de 95 MB.
   - Se algum corte falhar, rode o mesmo comando de novo (ele pula o que já foi baixado).
   - Se aparecer "Sign in to confirm you're not a bot" ou restrição de idade, rode com os cookies do navegador onde eu já estou logado no YouTube: adicione "--cookies-from-browser", "chrome" (ou o meu navegador) na lista de argumentos do yt-dlp dentro do script, só nesta execução, sem fazer commit dessa mudança. Não faça login em nenhuma conta minha.
   - Se um vídeo tiver sido removido ou estiver privado, não procure substituto: anote o número dele para me avisar.
   - No fim, confira: find footage/raphinha -size +95M deve vir vazio.

4. Fotos livres do Wikimedia Commons (a nuvem é bloqueada pelo limite de acessos do Commons, por isso baixe daqui):
   python3 scripts/baixar_fotos.py deliverables/raphinha_fotos.json images/raphinha
   Ele baixa Telmo Zarra, Hugo Sánchez, Raphinha (2) e Messi 2012 e acrescenta os créditos em images/credits.jsonl. Se alguma busca não achar foto, só me avise.

5. Prints (se você tiver um navegador que eu possa acompanhar; senão, me peça para eu tirar e salvar). Salve em images/raphinha/ em PNG, tela cheia, sem barra do navegador:
   - print_ge_dupla.png: levantamento do ge sobre Raphinha e Lamine Yamal, 56 participações em gol (a dupla mais decisiva das 5 grandes ligas)
   - print_deco.png: matéria do Flashscore "Deco exalta Raphinha como camisa 9: nem nós esperávamos esse nível"
   - print_abola.png: matéria d'A Bola "Flick mudou-me de dispensável a capitão"
   - print_statsfoot.png (opcional): o dado do Stats Foot sobre os 19 gols em 15 jogos (primeiro desde o Cristiano em 2014/15)

6. Commit e push (images/ e footage/ estão no .gitignore, por isso o -f):
   git add -f footage/raphinha images
   git commit -m "Raphinha: cortes do YouTube, fotos e prints"
   git push origin claude/determined-babbage-h47yrc
   Se o push recusar por tamanho, mostre o erro e quais arquivos estão grandes; não use git lfs nem force-push sem me perguntar. Se o push for grande demais de uma vez, faça em partes (por exemplo, cortes 01–34 num commit e 35–68 em outro).

7. No fim, me dê um resumo: quantos cortes baixaram, quais números falharam e por quê, quais fotos e quais prints foram salvos.
```
