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

## Som
- Efeitos sintetizados da própria animação: apito, chute, rede, defesa e trave (`sons/sons.py`, tempos em `sons/eventos.json`).
- Os efeitos ficam bem abaixo da voz (cerca de 12 dB abaixo na mediana). Apitos a menos de 0,9 s um do outro viram um só.

## Na edição
- Todas as animações aprovadas ficam no vídeo; correções não mudam a posição delas.
