"""Gera os dois scripts do Mac deste vídeo (download e envio dos cortes) a partir de lista_cortes.md, nesta mesma pasta.

    python3 videos/diogenes_santos/gerar_mac.py

Usa os modelos do canal (scripts/mac/) com dois ajustes só para este vídeo: lê a lista desta pasta e pede os vídeos pela
menor dimensão (res:1080), porque muitos cortes são shorts verticais e o filtro de altura do modelo baixaria eles em 480p.
"""
import os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(AQUI))
SLUG, TITULO = "diogenes", "Quem foi Diógenes, o goleiro do Santos"
REPO = "https://github.com/rafaelfachini/PlayFootballRF.git"
BRANCH = "claude/charming-cray-bpnwvz"
DEST = "videos/diogenes_santos/cortes"
PAD = 4
FORMATO_ANTIGO = 'FORMATO="bv*[height<=1080][vcodec^=avc1]+ba[ext=m4a]/bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]"'
FORMATO_NOVO = 'FORMATO="bv*[vcodec^=avc1]+ba[ext=m4a]/bv*[ext=mp4]+ba[ext=m4a]/b"'


def sec(s):
    m, s = s.split(":")
    return int(m) * 60 + int(s)


linhas = []
for line in open(f"{AQUI}/lista_cortes.md", encoding="utf-8"):
    m = re.match(r"(\d+)\. https://youtu\.be/([\w-]+)\S* — (.+?) — (.+)$", line.strip())
    if not m:
        continue
    for k, (a, b) in enumerate(re.findall(r"(\d+:\d+)–(\d+:\d+)", m[3]), 1):
        linhas.append(f"{int(m[1]):02d}_{k} {m[2]} {max(0, sec(a) - PAD)} {sec(b) + PAD}")
assert linhas, "nenhum corte na lista"

baixar = f"baixar_cortes_{SLUG}.sh"
trocas = {"@@TITULO@@": TITULO, "@@LISTA@@": "\n".join(linhas), "@@TOTAL@@": str(len(linhas)), "@@REPO@@": REPO,
          "@@BRANCH@@": BRANCH, "@@DEST@@": DEST, "@@BAIXAR@@": baixar, "@@COMMIT@@": TITULO,
          "scripts/preparar_mac.py a partir de deliverables/lista_cortes_youtube.md": "videos/diogenes_santos/gerar_mac.py a partir de lista_cortes.md",
          "Gerado por scripts/preparar_mac.py": "Gerado por videos/diogenes_santos/gerar_mac.py"}
os.makedirs(f"{AQUI}/mac", exist_ok=True)
for modelo, saida in (("baixar_cortes.sh", baixar), ("enviar_cortes.sh", f"enviar_cortes_{SLUG}.sh")):
    txt = open(f"{ROOT}/scripts/mac/{modelo}", encoding="utf-8").read()
    for a, b in trocas.items():
        txt = txt.replace(a, b)
    if modelo == "baixar_cortes.sh":
        assert txt.count(FORMATO_ANTIGO) == 1 and txt.count('-f "$FORMATO"') == 2, "o modelo mudou: rever o formato"
        txt = txt.replace(FORMATO_ANTIGO, FORMATO_NOVO).replace('-f "$FORMATO"', '-f "$FORMATO" -S "res:1080"')
    assert "@@" not in txt, f"marcador sem valor em {modelo}"
    out = f"{AQUI}/mac/{saida}"
    open(out, "w", encoding="utf-8", newline="\n").write(txt)
    os.chmod(out, 0o755)
    print(os.path.relpath(out, ROOT))
print(len(linhas), "cortes")
