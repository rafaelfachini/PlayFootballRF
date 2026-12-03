# Prompt para o Claude Code do outro computador (baixar cortes e fotos do vídeo do Garnacho)

Copie o bloco abaixo inteiro no Claude Code aberto na pasta do repositório PlayFootballRF.

```
Preciso baixar o material do vídeo do Garnacho do canal PlayFootballRF e subir para a branch claude/lucid-johnson-hcl8b9. Faça nesta ordem e me avise de qualquer falha:

1. Prepare o repositório:
   git fetch origin claude/lucid-johnson-hcl8b9 && git checkout claude/lucid-johnson-hcl8b9 && git pull
   Confira que existem deliverables/lista_cortes_youtube.md, scripts/baixar_cortes.py e scripts/baixar_fotos.py.

2. Dependências: confira se ffmpeg está no PATH (se não estiver, me diga como instalar no meu sistema antes de seguir). Depois rode:
   python3 -m pip install -U yt-dlp pillow

3. Baixe os cortes do YouTube:
   python3 scripts/baixar_cortes.py
   O script lê deliverables/lista_cortes_youtube.md (23 vídeos, 28 cortes), grava footage/cuts/NN_k.mp4 e footage/cuts/manifest.json e recomprime sozinho qualquer arquivo acima de 95 MB.
   - Se algum corte falhar, rode o script de novo (ele pula o que já foi baixado). Se o erro for "Sign in to confirm you're not a bot", rode com cookies do navegador onde eu uso o YouTube: adicione "--cookies-from-browser", "chrome" (ou o meu navegador) na lista de argumentos do yt-dlp dentro do script, só nesta execução, sem fazer commit dessa mudança.
   - Se um vídeo tiver sido removido ou estiver privado, não procure substituto: anote o número dele para me avisar.
   - No fim, confira: nenhum arquivo em footage/cuts/ pode ter mais de 95 MB (find footage/cuts -size +95M deve vir vazio).
   - Conferência de marca d'água: para cada corte, extraia 3 quadros (início, meio e fim) com ffmpeg e olhe os 4 cantos ampliados
     (logo de canal, bug de TV, placar, legenda embutida, botão de inscrever, marca de app de edição). Se algum corte tiver, apague o
     arquivo, tire a entrada dele do manifest.json e me avise o número. Não procure substituto por conta própria.
     Exceção: os cortes 21, 22 e 23 são lances de transmissão escolhidos de propósito; neles o escudo ou placar no canto é esperado
     (vai sair com recorte na edição). Só descarte esses se houver marca d'água no meio da imagem.

4. Baixe as fotos livres:
   python3 scripts/baixar_fotos.py
   As fotos têm que ser predominantemente do Garnacho (United, Argentina, Chelsea e Aston Villa): neste vídeo elas cobrem vários momentos que ficaram sem vídeo, então quanto mais fotos boas dele, melhor (meta: 20 ou mais). Abra cada foto nova em images/ e confira se mostra a pessoa certa: Garnacho (arquivos garnacho_*) e, só como apoio, Cristiano Ronaldo, Bruno Fernandes, Casemiro, Harry Maguire, Diogo Dalot, Lisandro Martínez, Paul Scholes, Ángel Di María, Rúben Amorim, Enzo Maresca, Cole Palmer, Unai Emery e Piers Morgan. Apague as erradas (por exemplo, uma foto "do Garnacho" em que ele não aparece ou aparece pequeno no fundo) e remova a linha delas de images/credits.jsonl.
   Se ficarem menos de 20 fotos do Garnacho, busque mais com: python3 scripts/commons.py images "Garnacho <clube, seleção ou ano>" 3 garnacho_extraN (troque N a cada busca; o script já pula fotos repetidas). Descarte fotos em que ele aparece pequeno, de costas ou cortado.
   Para quem ficar sem foto, rode de novo com outra busca: python3 scripts/commons.py images "<nome> <clube ou ano>" 1 <prefixo>. Não use fotos que não sejam da Wikimedia Commons com licença CC ou domínio público.

5. Prints (se você tiver um navegador que eu possa acompanhar; senão, me peça para eu tirar e salvar). Salve em images/ em PNG, tela cheia, sem barra do navegador:
   - images/print_instagram_idolo.png: post do Garnacho depois do primeiro gol (novembro de 2022), com a foto ao lado do Cristiano e o agradecimento ao "ídolo"
   - images/print_comentario_vini.png: o comentário do Garnacho no post do Vini Jr. (maio de 2024): "melhor jogador do mundo"
   - images/print_foto_messi.png: a foto do Garnacho abraçado com o Messi depois da final da Copa América 2024
   - images/print_irmao_leoes.png: o post do irmão do Garnacho na noite da final de Bilbao, em maio de 2025
   - Opcionais: images/print_the_sun_lideres.png, images/print_daily_mail_rezar.png, images/print_lista_argentina.png
   Não faça login em nenhuma conta minha para isso.

6. Commit e push (images/ e footage/ estão no .gitignore, por isso o -f). Se forem muitos arquivos grandes, divida em vários commits (por exemplo, 5 a 10 cortes por commit) e faça push depois de cada um:
   git add -f footage/cuts images
   git commit -m "Garnacho: cortes do YouTube, fotos do Commons e prints"
   git push origin claude/lucid-johnson-hcl8b9
   Se o push recusar por tamanho, mostre o erro e quais arquivos estão grandes; não use git lfs nem force-push sem me perguntar.

7. No fim, me dê um resumo: quantos cortes baixaram, quais números falharam e por quê, quantas fotos do Garnacho ficaram, quais fotos de apoio ficaram faltando e quais prints foram salvos.
```
