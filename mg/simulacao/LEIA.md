# Simulações dos pênaltis (vídeo "O que acontece se ninguém errar nos pênaltis?")

> ⚠️ O motor de desenho em Python (`scripts/motor/`) só deve ser usado se o Rafa pedir.

Animações desenhadas em Python (vista de cima, gramado, personagens, placar do canal), 1920x1080, 30 fps.
Regras de estilo e de uso: `REGRAS_SIMULACAO.md`, na raiz do repositório.

- `clipes/`: as 37 animações usadas no vídeo final, já renderizadas (sem som).
- `scripts/anim_gramado.py`: campo, câmera, arquibancada, goleiros e placar (base de tudo).
- `scripts/anim_etapa4.py`: personagens (camisa e número), juiz e cartões; gera `etapa4_semfade` com `NOFADE=1`.
- `scripts/anim_lib.py`: biblioteca das cenas (atores, chutes, cartões, balões, placar).
- `scripts/anim_cenas.py` e `scripts/anim_cenas2.py`: as cenas do vídeo, uma função por cena (lista em `SCENES`).
- `scripts/anim_jogo.py`: jogo com bola rolando (passes, relógio no placar, "E SE…", congelar, cards por cima e vários campos
  no mesmo horário), feito no vídeo Grêmio x Mirassol. Times e cores configuráveis. Regras em `REGRAS_SIMULACAO.md`.
- `sons/sons.py`: efeitos sintetizados (apito, chute, rede, defesa, trave); `sons/eventos.py` gera `sons/eventos.json`
  com o tempo de cada efeito dentro de cada cena.

## Como gerar
Precisa de Python 3 com numpy e Pillow, ffmpeg e as bibliotecas cairo, harfbuzz e freetype do sistema.
O desenho usa o motor de desenho em `scripts/motor/` (`canvas.py` + `cards.py`, cópia em Python do `mg/cards.html`).
**⚠️ Usar o motor em Python somente se o Rafa pedir.** Ver `scripts/motor/LEIA.md`.

```
cd scripts
python3 anim_cenas2.py enrola saida.mp4            # renderiza uma cena
python3 anim_cenas2.py enrola quadro.png 1.0,3.5   # só os quadros nesses tempos
python3 anim_jogo.py exemplo saida.mp4            # jogo com bola rolando (exemplo com times genéricos)
NOFADE=1 python3 anim_etapa4.py etapa4_semfade.mp4
python3 ../sons/eventos.py                         # atualiza os tempos dos efeitos
```
