#!/bin/bash
# Baixa os cortes do vídeo "Quem foi Diógenes, o goleiro do Santos" para a pasta onde este arquivo está.
# Gerado por videos/diogenes_santos/gerar_mac.py a partir de lista_cortes.md (não editar à mão).
# Como usar: abra o Terminal, digite "bash " (com espaço), arraste este arquivo para a janela e aperte Enter.
# Pode rodar de novo quantas vezes precisar: o que já baixou é pulado.

PASTA="$(cd "$(dirname "$0")" && pwd)"
FERR="$PASTA/ferramentas"
CORTES="$PASTA/cortes"
mkdir -p "$FERR" "$CORTES" || { echo "Não consegui criar pastas em $PASTA (o HD está conectado e permite gravar?)"; exit 1; }
export PATH="$FERR:$PATH"
echo "Pasta: $PASTA"
echo "macOS $(sw_vers -productVersion), processador $(uname -m)"

baixa() { # baixa um arquivo da internet: baixa <endereço> <destino>
  curl -fL --retry 3 --progress-bar "$1" -o "$2" || { echo "Falhou ao baixar $1 (internet ok?)"; exit 1; }
}

# 1) Ferramentas (só na primeira vez)
if [ ! -x "$FERR/yt-dlp" ]; then
  echo "Baixando o yt-dlp..."
  baixa https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_macos "$FERR/yt-dlp"
  chmod +x "$FERR/yt-dlp"
fi
if [ "$(uname -m)" = "arm64" ]; then ARQ=arm64; DENO=aarch64; else ARQ=amd64; DENO=x86_64; fi
if [ ! -x "$FERR/ffmpeg" ]; then
  echo "Baixando o ffmpeg..."
  baixa "https://ffmpeg.martin-riedl.de/redirect/latest/macos/$ARQ/release/ffmpeg.zip" "$FERR/ffmpeg.zip"
  unzip -oq "$FERR/ffmpeg.zip" -d "$FERR" && rm -f "$FERR/ffmpeg.zip"
  chmod +x "$FERR/ffmpeg"
fi
if [ ! -x "$FERR/deno" ]; then
  echo "Baixando o deno (o yt-dlp usa para o YouTube)..."
  baixa "https://github.com/denoland/deno/releases/latest/download/deno-$DENO-apple-darwin.zip" "$FERR/deno.zip"
  unzip -oq "$FERR/deno.zip" -d "$FERR" && rm -f "$FERR/deno.zip"
  chmod +x "$FERR/deno"
fi
xattr -dr com.apple.quarantine "$FERR" 2>/dev/null

yt-dlp --version >/dev/null 2>&1 || { echo "O yt-dlp não abriu neste Mac. Mande para o Claude uma foto desta tela."; exit 1; }
ffmpeg -version >/dev/null 2>&1 || { echo "O ffmpeg não abriu neste Mac. Mande para o Claude uma foto desta tela."; exit 1; }
JS=()
if DENO_ERRO="$(deno --version 2>&1)"; then
  JS=(--js-runtimes "deno:$FERR/deno")
else
  echo "Aviso: o deno não abriu neste Mac (o download funciona sem ele). Motivo: $(echo "$DENO_ERRO" | head -2)"
fi

# Certificados de segurança do macOS: o ffmpeg baixado não acha os do sistema sozinho
# (era o erro "certificate verify failed" / "ffmpeg exited with code 251")
CA="$FERR/certificados.pem"
if [ ! -s "$CA" ]; then
  security find-certificate -a -p /System/Library/Keychains/SystemRootCertificates.keychain > "$CA" 2>/dev/null
  grep -q "BEGIN CERTIFICATE" "$CA" 2>/dev/null || cp /etc/ssl/cert.pem "$CA" 2>/dev/null
fi
TRECHO=1
if ffmpeg -v error -ca_file "$CA" -i "https://www.youtube.com/favicon.ico" -f null - </dev/null >/dev/null 2>&1; then
  echo "Conexão segura do ffmpeg: ok."
else
  echo "Aviso: o ffmpeg não consegue abrir endereços seguros neste Mac."
  echo "Vou baixar cada vídeo inteiro pelo yt-dlp e cortar o trecho aqui (mais lento, mas funciona)."
  TRECHO=0
fi
echo "Ferramentas ok. Começando os cortes..."

# 2) Cortes: nome, vídeo, início e fim em segundos (já com 4 s de folga)
# Nada é recomprimido: o vídeo é copiado como veio do YouTube (rápido e sem perder qualidade). O corte começa no
# quadro-chave anterior ao início (1 ou 2 s antes), o que a folha de 4 s já cobre.
# Corte acima de 95 MB (limite do GitHub) vira partes: NOME.mp4, NOME_2.mp4, NOME_3.mp4... (também sem recomprimir)
LIMITE=94371840   # 90 MB: alvo de cada parte, com folga para os 95 MB
MAXIMO=99614720   # 95 MB
FORMATO="bv*[vcodec^=avc1]+ba[ext=m4a]/bv*[ext=mp4]+ba[ext=m4a]/b"

duracao() { ffmpeg -i "$1" 2>&1 | awk '/Duration/{split($2,a,":"); gsub(",","",a[3]); print a[1]*3600+a[2]*60+a[3]; exit}'; }

divide() { # divide <arquivo> <nome>: corta em partes de até ~90 MB sem recomprimir
  local F="$1" N="$2" TAM DUR SEG TMPD i
  TAM=$(stat -f%z "$F")
  [ "$TAM" -le "$MAXIMO" ] && return 0
  DUR=$(duracao "$F")
  TMPD="$CORTES/partes_$N"; grande=1
  for FATOR in 100 85 70 55; do
    SEG=$(awk -v d="$DUR" -v t="$TAM" -v l="$LIMITE" -v f="$FATOR" 'BEGIN{s=int(d*l/t*f/100); if(s<10)s=10; print s}')
    rm -rf "$TMPD"; mkdir -p "$TMPD"
    echo "Dividindo $N em partes de ~${SEG}s (tem $((TAM/1048576)) MB)..."
    ffmpeg -v error -y -i "$F" -map 0 -c copy -f segment -segment_time "$SEG" -segment_start_number 1 -reset_timestamps 1 \
      -segment_format mp4 -segment_format_options movflags=+faststart "$TMPD/p%02d.mp4" </dev/null || continue
    grande=0; for q in "$TMPD"/p*.mp4; do [ "$(stat -f%z "$q")" -gt "$MAXIMO" ] && grande=1; done
    [ "$grande" = 0 ] && break
  done
  if [ "$grande" = 1 ]; then echo "Não consegui dividir $N em partes menores que 95 MB."; rm -rf "$TMPD"; return 1; fi
  # partes 2, 3... primeiro; a parte 1 (com o nome do corte) por último, para uma interrupção não deixar o corte pela metade
  i=0; INI_P=0; : > "$TMPD/lista.txt"
  for q in "$TMPD"/p*.mp4; do
    i=$((i+1)); [ $i = 1 ] && NP="$N" || NP="${N}_$i"
    echo "$NP $INI_P" >> "$TMPD/lista.txt"
    D=$(duracao "$q")
    INI_P=$(awk -v a="$INI_P" -v b="$D" 'BEGIN{printf "%.2f", a+b}')
    [ $i -gt 1 ] && mv -f "$q" "$CORTES/$NP.mp4"
  done
  grep -v "^$N " "$CORTES/partes.txt" 2>/dev/null | grep -v "^${N}_" > "$CORTES/partes.tmp"
  cat "$TMPD/lista.txt" >> "$CORTES/partes.tmp"; mv -f "$CORTES/partes.tmp" "$CORTES/partes.txt"
  mv -f "$TMPD/p01.mp4" "$F"; rm -rf "$TMPD"
  echo "$N virou $i partes (os inícios de cada parte estão em cortes/partes.txt)."
}

ok=0; falhas=""
while read -r NOME ID INI FIM; do
  [ -z "$NOME" ] && continue
  SAIDA="$CORTES/$NOME.mp4"
  if [ -s "$SAIDA" ]; then ok=$((ok+1)); continue; fi
  echo; echo "=== $NOME ($ID, ${INI}s a ${FIM}s) ==="
  rm -f "$SAIDA".part* "$CORTES/$NOME".*.part* "$CORTES/baixando_$NOME".* "$CORTES/inteiro_$NOME".*
  BAIXA="$CORTES/baixando_$NOME.mp4"
  if [ "$TRECHO" = 1 ]; then
    yt-dlp --no-playlist "${JS[@]}" -f "$FORMATO" -S "res:1080" --merge-output-format mp4 \
      --downloader-args "ffmpeg_i:-ca_file '$CA'" \
      --retries 5 --download-sections "*$INI-$FIM" -o "$BAIXA" "https://www.youtube.com/watch?v=$ID" </dev/null
  fi
  if [ ! -s "$BAIXA" ]; then
    # Plano B: baixa o vídeo inteiro pelo yt-dlp e copia o trecho aqui no Mac (sem recomprimir)
    echo "Baixando o vídeo inteiro de $NOME e cortando aqui..."
    rm -f "$BAIXA" "$BAIXA".part*
    yt-dlp --no-playlist "${JS[@]}" --downloader native --retries 10 -f "$FORMATO" -S "res:1080" --merge-output-format mp4 \
      -o "$CORTES/inteiro_$NOME.%(ext)s" "https://www.youtube.com/watch?v=$ID" </dev/null
    INTEIRO="$(ls "$CORTES/inteiro_$NOME".mp4 2>/dev/null | head -1)"
    if [ -n "$INTEIRO" ]; then
      ffmpeg -v error -y -ss "$INI" -to "$FIM" -i "$INTEIRO" -map 0:v:0 -map 0:a:0? -c copy -avoid_negative_ts make_zero \
        -movflags +faststart "$BAIXA" </dev/null
    fi
    rm -f "$CORTES/inteiro_$NOME".*
  fi
  if [ ! -s "$BAIXA" ]; then rm -f "$BAIXA"; falhas="$falhas $NOME"; continue; fi
  if ! divide "$BAIXA" "$NOME"; then rm -f "$BAIXA"; falhas="$falhas $NOME"; continue; fi
  mv -f "$BAIXA" "$SAIDA"
  ok=$((ok+1))
done <<'LISTA'
01_1 M708zPlvAak 2 582
02_1 o8vcUVghch4 296 574
02_2 o8vcUVghch4 716 844
03_1 sR2vs_jgVis 216 514
04_1 _jj-rrp6ziM 0 144
05_1 9dxp-_Ntx-I 0 142
06_1 DuEqGeK78vs 0 44
07_1 5XTYsloS_bg 0 64
08_1 C2dX-aHs6a0 0 73
09_1 j2x--c0KGnY 0 64
10_1 Y2wVjYARfeo 0 64
11_1 DRg1BRBWCtQ 56 155
12_1 VFQTpiekX8A 121 189
13_1 KcDxTSLh5xE 27 64
14_1 ABsdjO4w4b0 256 384
15_1 nhd5V_WB9As 121 199
16_1 Bgk3ye6pyqo 221 904
17_1 Qw6bus3hKbc 596 934
18_1 BmFjojQYnSo 536 694
18_2 BmFjojQYnSo 866 994
19_1 8tVLqkPBqBA 116 634
20_1 GEgc0iPCDWs 1 289
21_1 KarVVPSVTyA 266 514
22_1 qtfjph2nt0g 176 1024
23_1 zFvEHTQDjKg 296 424
23_2 zFvEHTQDjKg 836 1114
24_1 UitvD3xoPTI 296 484
24_2 UitvD3xoPTI 806 1204
25_1 4XGDQipU3gg 536 724
26_1 UooshKJvSS8 536 644
27_1 aGM-xFSsRmU 0 44
28_1 E-C60-Cpc1k 0 64
29_1 f_RHHm1icHk 0 64
30_1 KcgBBkc8w-Y 0 64
31_1 1P-Jf3byhuY 0 138
32_1 J8R4fgFiP08 0 64
33_1 b8OVzvDRM2I 0 64
34_1 XH2KXyuJOPY 16 74
35_1 lUGLdVQpT3k 16 84
36_1 cIvS27kaR3g 1 94
37_1 cTxT3vIjrtU 26 109
38_1 hj1-ZBAI9OY 6 104
39_1 WX3d0_ems0I 46 129
40_1 0n-FfKPSwaQ 0 64
41_1 CiO_FsZdSTg 11 49
42_1 TKAgp08aqLg 26 92
43_1 GhWi16S-3Os 11 84
44_1 T5sSJVoSR9g 56 100
45_1 e93V9EpyMk8 0 64
46_1 MeiFfdX7IoI 0 64
47_1 HDuiOAkr6_Q 0 64
48_1 RZUP4T551KM 0 64
49_1 ahtHhdCrWgw 0 64
50_1 v6_GX8ODEO8 316 424
51_1 hvgghe4q8qk 11 86
52_1 tCxVCbT1d2Y 0 62
53_1 a4vTneFrDC8 0 56
54_1 dWAL6jWgM9A 0 50
55_1 AeejYIJo9VM 0 34
56_1 pbSP_knGIRQ 1 84
57_1 L9S1ALStuRc 0 60
58_1 0Jc5G3-_k-M 56 299
59_1 3HpCxKkvjrA 0 131
60_1 ey5sNnwNdJw 16 174
61_1 w1PBqGt4kOk 0 96
62_1 U6SPMt1c4U8 16 189
63_1 MYAzHexR-BU 16 214
64_1 pMEceEmdomc 6 114
65_1 opORJqZ8rME 106 234
66_1 cnqi4CZRmWc 296 344
66_2 cnqi4CZRmWc 601 644
67_1 M1T-WGVP-mw 1 49
LISTA

echo
echo "Pronto: $ok de 72 cortes na pasta $CORTES"
if [ -n "$falhas" ]; then
  echo "Falharam:$falhas"
  echo "Rode este arquivo de novo para tentar só os que faltam. Se continuarem falhando, mande esta lista para o Claude."
fi
