# Motor de desenho em Python

> ## ⚠️ Usar em Python somente se o Rafa pedir.
> O padrão do canal continua sendo o `mg/cards.html` renderizado pelo `scripts/render_mg.js` (Node + Chromium).

Cópia em Python do `mg/cards.html` + `mg/common.js` (Modelo A "Quadra" e Modelo B "Placar"), com os mesmos parâmetros JSON.
Foi usada nas simulações e nos cards do vídeo dos pênaltis.

- `canvas.py`: Canvas 2D desenhado com cairo, harfbuzz e freetype do sistema (via ctypes). As fontes ficam em `fonts/`.
- `cards.py`: os cards. `python3 cards.py '<json>' saida.mov` (com `overlay:true` gera .mov PNG com transparência, como o `--alpha`).
- `grain_tiles.npy`: textura de grão usada pelos cards.

As animações em `../` procuram o motor nesta pasta, ou na pasta indicada em `MOTOR_CARDS`.
