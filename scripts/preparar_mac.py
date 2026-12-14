"""Gera os dois scripts do Mac (download e envio dos cortes pelo Terminal) a partir da lista de cortes do vídeo.

    python3 scripts/preparar_mac.py <slug> "<título do vídeo>" <repositório> <branch> <pasta dos cortes no repositório>
    ex.: python3 scripts/preparar_mac.py mundial "Por que o Mundial é tão injusto?" \\
             https://github.com/rafaelfachini/Claude_Duet.git claude/project-thread-b7dtzf videos/03_mundial_injusto/cortes

Lê deliverables/lista_cortes_youtube.md (o mesmo formato do baixar_cortes.py) e grava em deliverables/mac/:
  baixar_cortes_<slug>.sh   baixa só os trechos (4 s de folga), sem recomprimir, instalando sozinho yt-dlp, ffmpeg e deno
  enviar_cortes_<slug>.sh   sobe os cortes para o GitHub em lotes de ~400 MB, pulando o que já subiu
Os modelos ficam em scripts/mac/. Como usar no Mac: ver MODELO_EDICAO.md, "Download dos cortes no Mac".
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PAD = 4  # mesma folga do baixar_cortes.py


def sec(s):
    p = [int(x) for x in s.split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]


def main():
    if len(sys.argv) != 6:
        raise SystemExit(__doc__)
    slug, titulo, repo, branch, dest = sys.argv[1:]
    linhas = []
    for line in open("deliverables/lista_cortes_youtube.md", encoding="utf-8"):
        m = re.match(r"(\d+)\. https://youtu\.be/([\w-]+)\S* — (.+?) — (.+)$", line.strip())
        if not m: continue
        n, vid, cuts, _ = m.groups()
        for k, (a, b) in enumerate(re.findall(r"(\d+:\d+)–(\d+:\d+)", cuts), 1):
            linhas.append(f"{int(n):02d}_{k} {vid} {max(0, sec(a) - PAD)} {sec(b) + PAD}")
    if not linhas:
        raise SystemExit("nenhum corte encontrado em deliverables/lista_cortes_youtube.md")
    os.makedirs("deliverables/mac", exist_ok=True)
    baixar = f"baixar_cortes_{slug}.sh"
    trocas = {"@@TITULO@@": titulo, "@@LISTA@@": "\n".join(linhas), "@@TOTAL@@": str(len(linhas)), "@@REPO@@": repo,
              "@@BRANCH@@": branch, "@@DEST@@": dest.rstrip("/"), "@@BAIXAR@@": baixar, "@@COMMIT@@": titulo.rstrip("?!. ")}
    for modelo, saida in (("baixar_cortes.sh", baixar), ("enviar_cortes.sh", f"enviar_cortes_{slug}.sh")):
        txt = open(f"scripts/mac/{modelo}", encoding="utf-8").read()
        for a, b in trocas.items():
            txt = txt.replace(a, b)
        assert "@@" not in txt, f"marcador sem valor em {modelo}"
        out = f"deliverables/mac/{saida}"
        open(out, "w", encoding="utf-8", newline="\n").write(txt)
        os.chmod(out, 0o755)
        print(out)
    print(f"{len(linhas)} cortes")


if __name__ == "__main__":
    main()
