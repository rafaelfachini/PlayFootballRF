# Prompt para o Claude Code do outro computador (baixar cortes e fotos do vídeo do Musiala)

Copie o bloco abaixo inteiro no Claude Code aberto na pasta do repositório PlayFootballRF.

```
Preciso baixar o material do vídeo do Musiala do canal PlayFootballRF e subir para a branch claude/peaceful-rubin-g3mrzu. Faça nesta ordem e me avise de qualquer falha:

1. Prepare o repositório:
   git fetch origin claude/peaceful-rubin-g3mrzu && git checkout claude/peaceful-rubin-g3mrzu && git pull
   Confira que existem deliverables/lista_cortes_youtube.md, scripts/baixar_cortes.py e scripts/baixar_fotos.py.

2. Dependências: confira se ffmpeg está no PATH (se não estiver, me diga como instalar no meu sistema antes de seguir). Depois rode:
   python3 -m pip install -U yt-dlp pillow

3. Baixe os cortes do YouTube:
   python3 scripts/baixar_cortes.py
   O script lê deliverables/lista_cortes_youtube.md (42 vídeos, 58 cortes), grava footage/cuts/NN_k.mp4 e footage/cuts/manifest.json e recomprime sozinho qualquer arquivo acima de 95 MB.
   - Se algum corte falhar, rode o script de novo (ele pula o que já foi baixado). Se o erro for "Sign in to confirm you're not a bot", rode com cookies do navegador onde eu uso o YouTube: adicione "--cookies-from-browser", "chrome" (ou o meu navegador) na lista de argumentos do yt-dlp dentro do script, só nesta execução, sem fazer commit dessa mudança.
   - Se um vídeo tiver sido removido ou estiver privado, não procure substituto: anote o número dele para me avisar.
   - No fim, confira: nenhum arquivo em footage/cuts/ pode ter mais de 95 MB (find footage/cuts -size +95M deve vir vazio).

4. Baixe as fotos livres:
   python3 scripts/baixar_fotos.py
   Depois abra cada foto nova em images/ e confira se mostra a pessoa ou o lugar certo (Bellingham, Wirtz, Saka, Uli Hoeneß, Karl-Heinz Rummenigge, Kompany, Kimmich, Olise, Rudi Völler, Harry Kane, Donnarumma, Jan-Christian Dreesen, Mercedes-Benz Stadium em Atlanta e o Justizpalast de Munique). Apague as erradas e remova a linha delas de images/credits.jsonl. Para quem ficar sem foto, rode de novo com outra busca: python3 scripts/commons.py images "<nome> <clube ou ano>" 1 <prefixo>. Não use fotos que não sejam da Wikimedia Commons com licença CC ou domínio público.

5. Prints (se você tiver um navegador que eu possa acompanhar; senão, me peça para eu tirar e salvar). Salve em images/ em PNG, tela cheia, sem barra do navegador:
   - images/print_instagram_musiala.png: post do Musiala no Instagram (agosto de 2026) contando o diagnóstico
   - images/print_comunicado_bayern.png: comunicado conjunto do FC Bayern e da agência do Musiala (fim de novembro de 2026), no site do clube
   - images/print_olise_curtida.png: a publicação "o Bayern tem de respeitar Musiala" com a curtida do Olise
   - Opcionais: images/print_sky_rummenigge.png, images/print_stern.png, images/print_fifpro.png
   Não faça login em nenhuma conta minha para isso.

6. Commit e push (images/ e footage/ estão no .gitignore, por isso o -f):
   git add -f footage/cuts images
   git commit -m "Musiala: cortes do YouTube, fotos do Commons e prints"
   git push origin claude/peaceful-rubin-g3mrzu
   Se o push recusar por tamanho, mostre o erro e quais arquivos estão grandes; não use git lfs nem force-push sem me perguntar.

7. No fim, me dê um resumo: quantos cortes baixaram, quais números falharam e por quê, quais fotos ficaram faltando e quais prints foram salvos.
```
