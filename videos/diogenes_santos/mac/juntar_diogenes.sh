#!/bin/bash
# Junta as duas partes do vídeo do Diógenes num arquivo só, sem recomprimir a imagem.
# Como usar: abra o Terminal, digite "bash " (com espaço), arraste este arquivo para a janela e aperte Enter.
# As duas partes podem estar na mesma pasta deste arquivo ou em Downloads. Elas não são alteradas.

PASTA="$(cd "$(dirname "$0")" && pwd)"
FERR="$PASTA/ferramentas"
export PATH="$FERR:$PATH"

acha() { # acha a parte $1, mesmo que o navegador tenha mudado o nome para "... (1).mp4"
  for D in "$PASTA" "$HOME/Downloads" "$HOME/Desktop"; do
    for F in "$D"/*DIOGENES_1080p_PARTE_"$1"*.mp4; do [ -s "$F" ] && { echo "$F"; return; }; done
  done
}
P1="$(acha 1)"; P2="$(acha 2)"
[ -n "$P1" ] || { echo "Não achei a PARTE 1. Coloque o arquivo na mesma pasta deste script: $PASTA"; exit 1; }
[ -n "$P2" ] || { echo "Não achei a PARTE 2. Coloque o arquivo na mesma pasta deste script: $PASTA"; exit 1; }
echo "Parte 1: $P1"; echo "Parte 2: $P2"

if ! ffmpeg -version >/dev/null 2>&1; then
  echo "Baixando o ffmpeg (só na primeira vez)..."
  mkdir -p "$FERR" || { echo "Não consegui criar a pasta $FERR"; exit 1; }
  if [ "$(uname -m)" = "arm64" ]; then ARQ=arm64; else ARQ=amd64; fi
  curl -fL --retry 3 --progress-bar "https://ffmpeg.martin-riedl.de/redirect/latest/macos/$ARQ/release/ffmpeg.zip" -o "$FERR/ffmpeg.zip" || { echo "Falhou ao baixar o ffmpeg (internet ok?)"; exit 1; }
  unzip -oq "$FERR/ffmpeg.zip" -d "$FERR" && rm -f "$FERR/ffmpeg.zip"
  chmod +x "$FERR/ffmpeg"; xattr -dr com.apple.quarantine "$FERR" 2>/dev/null
  ffmpeg -version >/dev/null 2>&1 || { echo "O ffmpeg não abriu neste Mac. Mande para o Claude uma foto desta tela."; exit 1; }
fi

FINAL="$PASTA/DIOGENES_FINAL_1080p.mp4"; LISTA="$PASTA/.juntar_diogenes.txt"
linha() { printf "file '%s'\n" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"; }
{ linha "$P1"; linha "$P2"; } > "$LISTA" || { echo "Não consegui gravar em $PASTA"; exit 1; }
echo "Juntando (menos de um minuto)..."
# imagem: copiada sem mudar nada; áudio: emendado na amostra exata do corte (6:02,333); o setts faz a imagem começar junto com o som
ffmpeg -v error -y -f concat -safe 0 -i "$LISTA" -i "$P1" -i "$P2" \
  -filter_complex "[1:a]atrim=end_sample=17392000,asetpts=N/SR/TB[a1];[2:a]atrim=end_sample=9766400,asetpts=N/SR/TB[a2];[a1][a2]concat=n=2:v=0:a=1[a]" \
  -map 0:v -map "[a]" -c:v copy -bsf:v "setts=pts=PTS-STARTPTS:dts=DTS-STARTPTS" -c:a aac -b:a 320k -movflags +faststart "$FINAL" </dev/null
OK=$?; rm -f "$LISTA"
DUR="$(ffmpeg -i "$FINAL" 2>&1 | awk '/Duration/{gsub(",","",$2); print $2; exit}')"
case "$OK $DUR" in
  "0 00:09:25"*) echo; echo "Pronto! Vídeo inteiro ($DUR): $FINAL"; open -R "$FINAL" 2>/dev/null; exit 0;;
  *) echo "Algo deu errado (duração: ${DUR:-nenhuma}). Baixe as duas partes de novo ou mande para o Claude uma foto desta tela."; exit 1;;
esac
