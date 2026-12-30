#!/bin/bash
# Sobe os cortes do vídeo "Quem foi Diógenes, o goleiro do Santos" para o GitHub (https://github.com/rafaelfachini/PlayFootballRF.git, branch claude/charming-cray-bpnwvz,
# pasta videos/diogenes_santos/cortes), em lotes de ~400 MB (o GitHub recusava lotes de 1,5 GB com "HTTP 400"); retoma direito um lote que falhou.
# Gerado por videos/diogenes_santos/gerar_mac.py (não editar à mão).
# Como usar: numa aba livre do Terminal, digite "bash " (com espaço), arraste este arquivo e aperte Enter.
# Ele acha sozinho a pasta dos cortes no HD. Pode rodar de novo quantas vezes precisar: o que já subiu é pulado.

PASTA="$(cd "$(dirname "$0")" && pwd)"
if [ ! -d "$PASTA/cortes" ]; then
  B="$(find /Volumes -maxdepth 6 -name baixar_cortes_diogenes.sh 2>/dev/null | head -1)"
  [ -n "$B" ] && PASTA="$(dirname "$B")"
fi
CORTES="$PASTA/cortes"
REPO="${REPO_URL:-https://github.com/rafaelfachini/PlayFootballRF.git}"
BR="claude/charming-cray-bpnwvz"
DEST="videos/diogenes_santos/cortes"
CLONE="$PASTA/envio_github"
LOTE=$(( ${LOTE_MB:-400} * 1024 * 1024 ))
MAX=$((95 * 1024 * 1024))
ESPERA=${ESPERA:-30}

[ -d "$CORTES" ] || { echo "Não achei a pasta $CORTES (o HD está conectado?)"; exit 1; }
git --version >/dev/null 2>&1 || { echo "O git não está instalado: clique em Instalar na janela das ferramentas de linha de comando e rode de novo."; exit 1; }

if [ ! -d "$CLONE/.git" ]; then
  echo "Preparando a pasta de envio (só a pasta dos cortes, sem baixar o resto do repositório)..."
  rm -rf "$CLONE"
  git clone --depth 1 --filter=blob:none --no-checkout --branch "$BR" "$REPO" "$CLONE" || { echo "Não consegui acessar o GitHub."; exit 1; }
  git -C "$CLONE" sparse-checkout set --no-cone "/$DEST/" || exit 1
  git -C "$CLONE" checkout -q "$BR" || exit 1
fi
cd "$CLONE" || exit 1
git config user.name >/dev/null || git config user.name "Rafael Fachini"
git config user.email >/dev/null || git config user.email "rafaelfachini@users.noreply.github.com"
git config http.postBuffer 524288000
git config http.version HTTP/1.1
mkdir -p "$DEST"

echo "Conferindo o que já está no GitHub..."
git fetch -q --depth 1 origin "$BR" || { echo "Não consegui acessar o GitHub. Confira a internet e rode de novo."; exit 1; }
git reset -q --mixed FETCH_HEAD                      # descarta um lote que não chegou a subir (será refeito menor)
git reflog expire --expire=now --all 2>/dev/null; git prune --expire=now 2>/dev/null   # libera o espaço dele no HD
git ls-tree --name-only FETCH_HEAD "$DEST/" | sed 's#.*/##' > .git/no_github.txt
echo "Já no GitHub: $(grep -c . .git/no_github.txt) arquivo(s)."

LISTA=()
envia() {
  git commit -q -m "Quem foi Diógenes, o goleiro do Santos: cortes baixados no Mac (lote $1)" || return 0
  for i in 1 2 3 4; do
    if git push -q origin "HEAD:$BR"; then echo "Lote $1 enviado."; return 0; fi
    echo "O envio do lote $1 falhou, tentando de novo em $ESPERA s..."; sleep "$ESPERA"
    if git fetch -q --depth 1 origin "$BR" && [ "$(git rev-parse FETCH_HEAD)" != "$(git rev-parse HEAD~1)" ]; then
      git reset -q --mixed FETCH_HEAD && git add -- "${LISTA[@]}" && git commit -q -m "Quem foi Diógenes, o goleiro do Santos: cortes baixados no Mac (lote $1)"
    fi
  done
  echo "Não consegui enviar o lote $1. Confira a internet e rode este arquivo de novo (ele continua daqui)."; exit 1
}

n=0; tam=0; lote=1; grandes=""
for f in "$CORTES"/*.mp4 "$CORTES"/partes.txt; do
  [ -f "$f" ] || continue
  nome="$(basename "$f")"
  case "$nome" in baixando_*|inteiro_*|*.part*) continue;; esac
  s=$(wc -c < "$f" | tr -d ' ')
  if [ "$s" -gt "$MAX" ]; then grandes="$grandes $nome"; continue; fi
  [ "$nome" != partes.txt ] && grep -qxF "$nome" .git/no_github.txt && continue
  if [ $((tam + s)) -gt "$LOTE" ] && [ "$n" -gt 0 ]; then envia "$lote"; lote=$((lote + 1)); n=0; tam=0; LISTA=(); fi
  echo "Preparando $nome ($((s / 1048576)) MB)"
  if [ ! -f "$DEST/$nome" ] || [ "$(wc -c < "$DEST/$nome" | tr -d ' ')" != "$s" ] || [ "$nome" = partes.txt ]; then
    rm -f "$DEST/$nome"; ln "$f" "$DEST/$nome" 2>/dev/null || cp "$f" "$DEST/$nome" || { echo "Sem espaço no HD para preparar $nome."; exit 1; }
  fi
  git add -- "$DEST/$nome"; LISTA+=("$DEST/$nome")
  n=$((n + 1)); tam=$((tam + s))
done
[ "$n" -gt 0 ] && envia "$lote"

echo
echo "Pronto: os cortes estão no GitHub ($DEST, branch $BR)."
[ -n "$grandes" ] && echo "Ficaram de fora por passar de 95 MB:$grandes (mande os nomes para o Claude)."
echo "Pode apagar a pasta $CLONE depois, se quiser liberar espaço (os cortes continuam em $CORTES)."
