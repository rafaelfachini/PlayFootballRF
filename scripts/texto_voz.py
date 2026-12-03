"""Build the ElevenLabs text from a script, applying REGRAS_VOZ.md (Rafa's pronunciation).
usage: python3 scripts/texto_voz.py roteiros/roteiro_garnacho.md deliverables/garnacho_texto_voz.md
Word lists below are per video: check every verb ending in R by hand (nouns such as jantar/lugar keep the R)."""
import re, sys
src_path, out_path = sys.argv[1], sys.argv[2]
text = open(src_path, encoding="utf-8").read()
text = text.split("\n---\n")[1]                     # narrated part: between the first and second '---'
W = {  # 3.1 verbs ending in R (only verbs!)
 "jogar":"jogá","provar":"prová","postar":"postá","orar":"orá","mostrar":"mostrá","marcar":"marcá","imitar":"imitá",
 "ignorar":"ignorá","grudar":"grudá","escutar":"escutá","encontrar":"encontrá","durar":"durá","conversar":"conversá",
 "começar":"começá","chegar":"chegá","pagar":"pagá","ser":"sê","ter":"tê","fazer":"fazê","entender":"entendê",
 "perder":"perdê","sair":"saí","perseguir":"perseguí","fugir":"fugí","decidir":"decidí","quer":"qué",
 # 3.3 estar
 "está":"tá","estão":"tão","estou":"tô","estava":"tava","estavam":"tavam","estive":"tive","esteve":"teve",
 "estiveram":"tiveram","estivesse":"tivesse","estando":"tando","estar":"tá",
 # 3.2 Z final (stressed last syllable)
 "fez":"feis","faz":"fais","vez":"veis","dez":"deis","talvez":"talveis","diz":"dis","paz":"pais","voz":"vois",
 # 3.4
 "vamos":"vamo","nós":"nóis",
 # 3.5 names of this video (table in the script) and acronyms
 "Garnacho":"Garnátcho","Getafe":"Rretáfe","Dalot":"Dalô","Ipswich":"Ípsuitch","Maguire":"Maguáier",
 "Tottenham":"Tóterram","Leicester":"Leicistêr","City":"Síri","Puskás":"Púscas","CR7":"cê érre sete",
}
P = {"Unai Emery":"Unái Êmeri","Piers Morgan":"Píers Mórgan","Paul Scholes":"Pól Scôuls","Vini Jr":"Vini Júnior",
     "VIRA ou JÁ ERA":"vira ou já era"}
WR = re.compile(r"(?<![\wÀ-ÿ])(" + "|".join(sorted(map(re.escape, W), key=len, reverse=True)) + r")(?![\wÀ-ÿ])", re.I)
def rep(m):
    w = m.group(0); r = W[next(k for k in W if k.lower() == w.lower())]
    start = m.start() == 0 or re.search(r"[.!?]\s*$", m.string[:m.start()])
    return r[0].upper() + r[1:] if start or (w[0].isupper() and w.lower() != w and not w.isupper()) else r
blocks, cur = [], None
for line in text.split("\n"):
    m = re.match(r"\*\*BLOCO (\d+) — (.+)\*\*", line)
    if m: cur = [int(m.group(1)), m.group(2), []]; blocks.append(cur); continue
    if not line.strip() or cur is None: continue
    for a, b in P.items(): line = line.replace(a, b)
    cur[2].append(WR.sub(rep, line))
name = re.sub(r"^roteiro_|\.md$", "", src_path.split("/")[-1]).title()
out = [f"# {name} — texto para o ElevenLabs", "",
       f"Gerado de `{src_path}` com as regras de `REGRAS_VOZ.md` (`scripts/texto_voz.py`). **Este texto não é o roteiro:** a grafia foi mudada de propósito para a voz falar do jeito do Rafa.",
       "Gere cada trecho separado (uma única geração por trecho, que já traz 2 versões para escolher; Eleven v4, estabilidade 50%, similaridade 100%, intensidade da clonagem 100%). Os títulos `## Trecho` não são lidos.", ""]
tot = 0
for n, title, lines in blocks:
    body = "\n\n".join(lines); tot += len(body)
    out += [f"## Trecho {n:02d} — {title} ({len(body)} caracteres)", "", "```text", body, "```", ""]
out.append(f"**Total:** {tot} caracteres em {len(blocks)} trechos.")
open(out_path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(out_path, tot, "caracteres,", len(blocks), "trechos")
