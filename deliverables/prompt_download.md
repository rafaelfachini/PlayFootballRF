# Prompt para o Claude Code do outro computador (vídeo do Musiala, rodada 2: lista complementar)

Copie o bloco abaixo inteiro no Claude Code aberto na pasta do repositório PlayFootballRF.

```
Preciso baixar a segunda rodada de cortes do vídeo do Musiala do canal PlayFootballRF e subir para a branch claude/peaceful-rubin-g3mrzu. Faça nesta ordem e me avise de qualquer falha:

1. Prepare o repositório:
   git fetch origin claude/peaceful-rubin-g3mrzu && git checkout claude/peaceful-rubin-g3mrzu && git pull
   Confira que existem deliverables/lista_cortes_youtube.md (com a seção "Lista complementar (cortes 44–87)") e scripts/baixar_cortes.py.
   Os cortes da primeira rodada (01 a 43) já estão em footage/cuts/ e não precisam ser baixados de novo.

2. Dependências: confira se ffmpeg está no PATH (se não estiver, me diga como instalar no meu sistema antes de seguir). Depois rode:
   python3 -m pip install -U yt-dlp

3. Baixe os cortes novos:
   python3 scripts/baixar_cortes.py
   O script lê a lista inteira, pula os arquivos que já existem e baixa só os novos: 44 vídeos, 56 cortes (footage/cuts/44_1.mp4 até 87_1.mp4). Ele também regrava footage/cuts/manifest.json e divide sozinho, sem recomprimir, qualquer corte acima de 95 MB (NN_k.mp4, NN_k_2.mp4...).
   - Se algum corte falhar, rode o script de novo (ele pula o que já foi baixado).
   - O vídeo 64 (4-IAhCohU6c) tem restrição de idade, e outros podem pedir "Sign in to confirm you're not a bot". Nesses casos, rode com os cookies do navegador onde eu já estou logado no YouTube: adicione "--cookies-from-browser", "chrome" (ou o meu navegador) na lista de argumentos do yt-dlp dentro do script, só nesta execução, sem fazer commit dessa mudança. Não faça login em nenhuma conta minha.
   - Se um vídeo tiver sido removido ou estiver privado, não procure substituto: anote o número dele para me avisar.
   - No fim, confira: nenhum arquivo em footage/cuts/ pode ter mais de 95 MB (find footage/cuts -size +95M deve vir vazio).

4. Prints que ainda faltam (se você tiver um navegador que eu possa acompanhar; senão, me peça para eu tirar e salvar). Salve em images/ em PNG, tela cheia, sem barra do navegador:
   - images/print_comunicado_bayern.png (obrigatório): comunicado conjunto do FC Bayern e da agência do Musiala (fim de novembro de 2026), no site do clube
   - images/print_stern.png (opcional): matéria da revista Stern sobre o bônus de assinatura do Musiala
   Os outros prints (Instagram do Musiala, curtida do Olise, Sky/Rummenigge, FIFPro) já estão em images/.

5. Commit e push (images/ e footage/ estão no .gitignore, por isso o -f):
   git add -f footage/cuts images
   git commit -m "Musiala: cortes da lista complementar (44 a 87) e prints"
   git push origin claude/peaceful-rubin-g3mrzu
   Se o push recusar por tamanho, mostre o erro e quais arquivos estão grandes; não use git lfs nem force-push sem me perguntar.

6. No fim, me dê um resumo: quantos cortes novos baixaram, quais números falharam e por quê, e quais prints foram salvos.
```
