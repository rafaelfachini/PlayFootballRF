# Prompt para o Claude Code do outro computador (revisão 3 do vídeo do Garnacho)

Copie o bloco abaixo inteiro no Claude Code aberto na pasta do repositório PlayFootballRF.

```
Preciso baixar o material novo do vídeo do Garnacho (revisão 3) do canal PlayFootballRF e subir para a branch claude/lucid-johnson-hcl8b9. Faça nesta ordem e me avise de qualquer falha:

1. Atualize o repositório:
   git fetch origin claude/lucid-johnson-hcl8b9 && git checkout claude/lucid-johnson-hcl8b9 && git pull
   Confira que deliverables/lista_cortes_youtube.md tem a seção "Revisão 3" (cortes 24 a 77).

2. Dependências: ffmpeg no PATH e python3 -m pip install -U yt-dlp pillow

3. Baixe os cortes:
   python3 scripts/baixar_cortes.py
   O script pula o que já existe em footage/cuts/ e baixa só o que falta: os cortes 09, 10_1, 11 e 12 (que ficaram de fora da primeira vez) e os novos 24 a 77.
   - Se der "Sign in to confirm you're not a bot", rode com cookies do navegador onde eu uso o YouTube ("--cookies-from-browser", "chrome" na lista de argumentos do yt-dlp dentro do script), só nesta execução, sem commit dessa mudança.
   - Vídeo removido ou privado: não procure substituto, só anote o número.
   - Nenhum arquivo pode passar de 95 MB (find footage/cuts -size +95M deve vir vazio).
   - Conferência: para cada corte novo, extraia 3 quadros (início, meio e fim) e confira que mostra o que a lista diz (pessoa certa, jogo certo).
     Nos cortes marcados com "recorte" o logo/placar/texto num canto é esperado (sai na edição); descarte só se houver marca d'água ou texto
     no meio da imagem. Se descartar algum, apague o arquivo, tire do manifest.json e me avise o número.

4. Fotos (Wikimedia Commons, só licença CC ou domínio público):
   python3 scripts/commons.py images "Argentina Copa América 2024 trophy celebration" 3 argentina_copa2024
   python3 scripts/commons.py images "Spain 2026 FIFA World Cup champions trophy" 3 espanha_copa2026
   python3 scripts/commons.py images "Rúben Amorim Manchester United" 2 amorim_utd
   Abra cada foto e apague a que não mostrar o que o nome diz, ou que tenha político (presidente, ministro) ou imagem militar; remova a linha dela de images/credits.jsonl. Se a Copa 2026 não tiver foto livre, me avise.

5. Prints (num navegador que eu possa acompanhar; sem login em conta minha). PNG, sem barra do navegador, em images/:
   - images/print_comentario_vini.png: o comentário do Garnacho no post do Vini Jr. (maio de 2024, chamando de melhor jogador do mundo), com o post e o comentário legíveis. Pode ser o print que algum site de notícia publicou, desde que o comentário apareça inteiro e nítido.
   - images/print_foto_messi.png: a foto do Garnacho abraçado com o Messi que ele postou depois da final da Copa América 2024 (a foto, sem a interface do Instagram, ou o post inteiro).
   Se não conseguir algum, me diga qual.

6. Suba tudo (os arquivos de footage/ e images/ estão no .gitignore, então use -f):
   git add -f footage/cuts images && git commit -m "Garnacho: cortes e fotos da revisão 3" && git push origin claude/lucid-johnson-hcl8b9
   Se o push recusar por tamanho, divida em commits menores (até ~10 arquivos por commit).
   No fim, me diga quantos cortes foram baixados, quais falharam ou foram descartados e quais fotos/prints faltaram.
```
