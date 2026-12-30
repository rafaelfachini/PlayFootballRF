# Regras das simulações (animações de jogo)

> ⚠️ **Motor de desenho em Python** (`canvas.py` + `cards.py`, na pasta `scripts/motor/` das animações):
> usar em Python somente se o Rafa pedir. O padrão continua sendo o `mg/cards.html` renderizado pelo `scripts/render_mg.js`.

Definidas no vídeo "O que acontece se ninguém errar nos pênaltis?" (dezembro de 2026). Valem para toda simulação animada
de jogo, como a disputa de pênaltis da final imaginária.

## Quando usar
- Vídeo real primeiro. A simulação entra só nos momentos explicativos que não têm uma cena real de exemplo
  (situação hipotética, regra que nunca aconteceu num jogo, a "nossa final").
- Casos reais citados na fala (Neymar x Croácia, Kepa, Julián Álvarez, recordes) usam o vídeo real, não a simulação.
- Nada de vídeo de torcida filmada de longe, estádio genérico, campo filmado de longe ou cena fora do estádio para
  preencher espaço. No lugar, uma simulação no estilo do canal, um card de tela cheia ou um vídeo real que mostre o que é falado.
- Quando faltar vídeo de um jogo citado, card de tela cheia com animação diferente dos outros.

## Visual
- Vista de cima, no gramado (faixas de grama), com as linhas do campo em branco.
- Câmera perto: a área, o gol, o goleiro, a marca do pênalti e o batedor grandes na tela. Câmera de longe ficou ruim.
- Em volta do campo, arquibancada e placas nas cores do canal (marrom, preto e branco).
- Personagens vistos de cima, com camisa e número. Juiz de preto, com cartão amarelo ou vermelho quando a cena pedir.
- Times da final imaginária: "SEU TIME" (de branco) contra o Boca Juniors, de roxo (#5b2d8c).
- Placar da disputa no modelo do canal (B.scores, "FINAL DA LIBERTADORES • PÊNALTIS"), com o odômetro girando só no dígito
  que muda. Dados da cena (por exemplo "CADA TIME COM 10 JOGADORES") em B.mini.
- Selo pequeno "FINAL IMAGINÁRIA" no canto de cima, em todas as cenas da final inventada. Some nos casos reais.
- Texto dentro da animação segue as regras de legibilidade do CLAUDE.md (fonte sólida, centralizado, parado depois de entrar).

## Pênaltis
- Todo pênalti aparece inteiro: da corrida até a bola tocar a rede ou a defesa acontecer, e mais pelo menos 0,6 s depois disso
  antes de trocar de imagem. Esse trecho pode avançar sobre a cena seguinte, mas animações, cards e clipes-chave de exemplo
  mantêm o início exato.
- O lance mostrado tem que ser o que a fala descreve (goleiro adiantado, paradinha, trave e costas do goleiro, troca de lugar
  com o goleiro, expulsão etc.).

## Jogo com bola rolando (definido no vídeo Grêmio x Mirassol, dezembro de 2026)
Módulo `anim_jogo.py` (junto das animações dos pênaltis: `mg/simulacao/scripts/` no playfootballrf e
`videos/04_penaltis/animacoes/scripts/` no Claude_Duet). Exemplos: `python3 anim_jogo.py exemplo saida.mp4` e `campos`.
- Os dois times com as cores dos clubes (`times(casa=..., fora=...)`: camisa, número e goleiro). Nada de nome de time inventado
  quando o caso é real.
- Placar do canal com o relógio do jogo no título ("BRASILEIRÃO • 2ºT 22:16"); cada dígito numa casa fixa, para não tremer.
  O relógio pode parar no lance, andar normal ou acelerar até o tempo real (`relogio`), sempre batendo com a fala.
- Passes: a bola fica no pé de quem recebe. Posse sem objetivo = toques de lado entre os zagueiros e o goleiro, com o risco de
  cada passe na cor do time formando um emaranhado e um contador no canto que acelera até o número real, com a fonte embaixo
  quando chega nele.
- Lance marcado: anel pulsando no jogador e rótulo preso a ele (ex.: "ÚLTIMO TOQUE • 2ºT 22:16"); o tempo pode congelar no lance.
- "Não fazer nada": tudo congela e só o relógio anda.
- Situação hipotética: rótulo "E SE…" no canto de cima, gol com a rede balançando e o goleiro caindo, e o card com a consequência.
- Card por cima da simulação (`card_no_campo`): B.mini menor e alinhado à base do placar; B.checklist acima do placar. Quando o card
  ocupa o canto, o placar vai para o meio (`center=True`).
- Jogos no mesmo horário (`Campos`): dois campos grandes que viram todos os jogos da rodada, com o relógio sincronizado, o jogo
  principal destacado e linhas tracejadas levando os resultados ao banco "ao vivo".
- Câmera perto, sem zoom exagerado (entre 1,4 e 2,5) e sempre em movimento leve: nenhuma simulação fica parada por muito tempo.
- Simulações e cards vão juntos para aprovação, antes da edição.

## Tabela e vagas (definido no vídeo do campeão rebaixado, dezembro de 2026)
Páginas em HTML no estilo do canal, renderizadas pelo `scripts/render_mg.js`. Modelo: `mg/simulacao/exemplos/tabela_e_vagas.html` (copiar para a
`edicao/` do vídeo e trocar os dados). Aprovadas pelo Rafa sem correção.
- **Quando usar:** posição na tabela, zona de rebaixamento, número de vagas, quem entra e quem sai, sequência de casos com ano do título e
  ano da queda. No meio de vídeo real, no lugar de clipe genérico.
- **Situação hipotética:** selo "SIMULAÇÃO" no canto de cima e só o time do vídeo com nome; os outros ficam como linhas sem nome.
  **Caso real:** a tabela real, com as posições conferidas na pesquisa e sem o selo.
- **O movimento é a explicação:** a linha do time desce para a zona, a quinta vaga acende, o quarto colocado sai quando o campeão entra. Cada
  movimento acontece na fala dele e o resultado é carimbado na palavra-chave.
- Fundo de quadra marrom com movimento leve até o fim; texto parado depois de entrar; ordinais ("17º") menores e no alto.
- **Duração:** do começo da frase até a cena seguinte (de 3 a 8,5 s). Espalhar pelo vídeo, com vídeo real entre elas; duas seguidas só
  quando uma completa a outra (o time ganha a final e, na frase seguinte, cai na tabela).
- **Taça:** desenho próprio só com formas, sem copiar o desenho nem a marca de ninguém.
- **Final imaginária com bola rolando:** `anim_jogo.py` com as cores do clube do vídeo e o adversário sem nome; exemplo em
  `mg/simulacao/exemplos/jogo_final_imaginaria.py`.

## Som
- Efeitos sintetizados da própria animação: apito, chute, rede, defesa e trave (`sons/sons.py`, tempos em `sons/eventos.json`).
- Os efeitos ficam bem abaixo da voz (cerca de 12 dB abaixo na mediana). Apitos a menos de 0,9 s um do outro viram um só.

## Na edição
- Todas as animações aprovadas ficam no vídeo; correções não mudam a posição delas.
