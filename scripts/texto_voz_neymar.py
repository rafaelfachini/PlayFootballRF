"""Build the ElevenLabs text from a script, applying REGRAS_VOZ.md (Rafa's pronunciation).
usage: python3 scripts/texto_voz.py roteiros/roteiro_garnacho.md deliverables/garnacho_texto_voz.md
Word lists below are per video: check every verb ending in R by hand (nouns such as jantar/lugar keep the R)."""
import re, sys
src_path, out_path = sys.argv[1], sys.argv[2]
text = open(src_path, encoding="utf-8").read()
text = text.split("\n---\n")[1]                     # narrated part: between the first and second '---'
W = {
 "bancar":"bancá","cair":"caí","chegar":"chegá","comprar":"comprá","conquistar":"conquistá","continuar":"continuá",
 "contratar":"contratá","deixar":"deixá","dever":"devê","ficar":"ficá","jogar":"jogá","lembrar":"lembrá","manter":"mantê",
 "montar":"montá","passar":"passá","pedir":"pedí","perder":"perdê","poder":"podê","receber":"recebê","recuperar":"recuperá",
 "registrar":"registrá","renovar":"renová","rolar":"rolá","sair":"saí","salvar":"salvá","seguir":"seguí","ser":"sê",
 "subir":"subí","ter":"tê","trazer":"trazê","ver":"vê","quer":"qué","for":"fô",
 "está":"tá","estão":"tão","estou":"tô","estava":"tava","estavam":"tavam","estar":"tá",
 "fez":"feis","faz":"fais","vez":"veis","talvez":"talveis","diz":"dis",
 "vamos":"vamo","nós":"nóis",
 "neste":"nesse","nesta":"nessa","nestes":"nesses","nestas":"nessas","este":"esse","esta":"essa","estes":"esses","estas":"essas",
 "deste":"desse","desta":"dessa","destes":"desses","destas":"dessas",
 "Tite":"Tchítchi","CEO":"Ci-i-ôu","SAF":"Sáfi","Monaco":"Mônaco","Rodrygo":"Rodrigo","CT":"cê tê","ESPN":"ê ésse pê éne",
}
P = {"Abu Dhabi":"Abu Dábi","NR Sports":"Éne Érre Spórts","Philippe Coutinho":"Filípi Coutinho","SALVA ou REFÉM":"salva ou refém","80%":"oitenta por cento"}
WR = re.compile(r"(?<![\wÀ-ÿ])(" + "|".join(sorted(map(re.escape, W), key=len, reverse=True)) + r")(?![\wÀ-ÿ])", re.I)
def rep(m):
    w = m.group(0); r = W[next(k for k in W if k.lower() == w.lower())]
    start = m.start() == 0 or re.search(r"[.!?]\s*$", m.string[:m.start()])
    return r[0].upper() + r[1:] if start or (w[0].isupper() and w.lower() != w and not w.isupper()) else r
blocks, cur, NOTES = [], None, {}
for line in text.split("\n"):
    m = re.match(r"\*\*BLOCO (\d+) — (.+)\*\*", line)
    if m: cur = [int(m.group(1)), m.group(2), []]; blocks.append(cur); continue
    if not line.strip() or cur is None: continue
    if line.startswith(">"): cur.append(line) if False else NOTES.setdefault(cur[0], []).append(line); continue
    for a, b in P.items(): line = line.replace(a, b)
    cur[2].append(WR.sub(rep, line))
name = re.sub(r"^roteiro_|\.md$", "", src_path.split("/")[-1]).title()
out = [f"# {name} — texto para o ElevenLabs", "",
       f"Gerado de `{src_path}` com as regras de `REGRAS_VOZ.md` (`scripts/texto_voz.py`). **Este texto não é o roteiro:** a grafia foi mudada de propósito para a voz falar do jeito do Rafa.",
       "Gere cada trecho separado (uma única geração por trecho, que já traz 2 versões para escolher; Eleven v4, estabilidade 50%, similaridade 100%, intensidade da clonagem 100%). Os títulos `## Trecho` não são lidos.", ""]
tot = 0
for n, title, lines in blocks:
    body = "\n\n".join(lines); tot += len(body)
    out += [f"## Trecho {n:02d} — {title} ({len(body)} caracteres)", "", "```text", body, "```", ""] + [x for l in NOTES.get(n, []) for x in (l, "")]
out.append(f"**Total:** {tot} caracteres em {len(blocks)} trechos.")
open(out_path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(out_path, tot, "caracteres,", len(blocks), "trechos")
