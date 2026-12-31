# Edição: vídeo do Diógenes (Santos)

Vídeo específico. **Nada desta pasta vai para o main**, a pedido do Rafa (30/12/2026). Música: só as duas que ele enviou em 31/12/2026.

| Arquivo | O que é |
|---|---|
| `edl_diogenes.py` | A edição: 164 cenas e 71 cards, com os tempos tirados da transcrição da narração |
| `crops.json` | Enquadramento de cada cena (tira o logo e deixa o rosto inteiro), gerado por `ferramentas/autocrop.py` |
| `ferramentas/prep.py` e `ferramentas/trechos_derivados.sh` | Recriam os trechos derivados dos cortes (fotos com movimento, vídeos verticais recortados, logos apagados) |
| `ferramentas/verifica_cards.py` | Acusa card na frente de rosto ou de bola |
| `ferramentas/folha_cards.py`, `folha_shots.py`, `olha.py` | Folhas para revisar cards e cenas |

## Como montar de novo

1. Criar uma pasta com links para `mg/`, `scripts/` e os cortes de `videos/diogenes_santos/cortes/` em `footage/cuts/`; copiar para ela a EDL, o `crops.json`, as ferramentas e os dois arquivos da narração.
2. Para as ferramentas de checagem: instalar `opencv-python-headless` e pôr os modelos `yunet.onnx` (rosto) e `yolov8m.onnx` (bola) na pasta `mod/`, ao lado da pasta da edição. Rodar `prep.py` e `trechos_derivados.sh`. As fotos do card de abertura ficam na pasta `perfil/` (168 quadros).
3. Prévia: `PREVIA=1 python3 scripts/montar_rapido.py edl_diogenes.py build/diogenes.mp4` e reduzir para 540p.
4. Versão final em 1080p: o mesmo comando sem `PREVIA=1` e com `--final`. `CENAS=4` faz 4 cenas ao mesmo tempo.

Neste branch, `mg/cards.html` ganhou o parâmetro `tf` (`{"s": tamanho, "x": px, "y": px}`), que muda o tamanho e a posição de um card sobreposto sem mexer no modelo.

## Decisões deste vídeo

- Sem preto e branco em "Eu, que sou santista": é uma homenagem, e o P&B é piada do canal.
- Os nomes dos capítulos estão em fonte sólida, e o capítulo 1 é "O INÍCIO".
- O chute do John Kennedy não existe nos vídeos recebidos; nesse trecho entra outra imagem do Diógenes.
- Correções da prévia, em 31/12/2026: saiu a frase "Uma das defesas mais espetaculares do campeonato" (com o card e o clipe) e entrou a foto do irmão aos 8:49. O resto não mudou de posição.
- Música só deste vídeo, quase inteira para não trocar muito: Good Gig In the Clouds (Joel Cummins) em 0:00, 3:59 e 7:42; Bright Tones (Syntropy) em 2:06 e 6:02. Volume 0,202 com ducking (ajustado pelo Rafa a partir de 0,30: -3 dB, -0,6 dB e +0,3 dB). Os arquivos ficam em `mus/`, fora do repositório; `ferramentas/mistura_musica.sh` refaz só o áudio.
- 1080p final: 580 MB. O Rafa pediu sem compactar, em duas partes para ele juntar, com o corte num ponto parado e sem voz: `ferramentas/divide_final.sh` (corte em 6:02, no começo do card do capítulo 6). `ferramentas/confere_final.py` compara o final com a prévia aprovada, quadro a quadro.
- Cuca: só imagens da coletiva. O Rafa recusou o vídeo dele de óculos escuros no vestiário.
