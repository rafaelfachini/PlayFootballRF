"""Download the remaining free photos (Wikimedia Commons) on a home connection (Commons rate-limits the cloud).
    python3 scripts/baixar_fotos.py [lista.json] [pasta]
lista.json (opcional, uma lista por vídeo): [["busca no Commons", quantidade, "prefixo"(, largura_minima, retrato)], ...]
  a busca pode ser um arquivo exato ("File:Nome.jpg"); largura_minima/retrato afrouxam o filtro (fotos antigas, pequenas e em pé)
Writes <pasta>/<prefix>_NN.jpg (default images/) and appends author/licence to images/credits.jsonl (for the video description)."""
import os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
DIR = sys.argv[2] if len(sys.argv) > 2 else "images"
os.makedirs(DIR, exist_ok=True)
Q = [("Jude Bellingham Real Madrid", 1, "bellingham"), ("Florian Wirtz", 1, "wirtz"), ("Bukayo Saka Arsenal", 1, "saka"),
     ("Uli Hoeneß FC Bayern", 2, "hoeness"), ("Karl-Heinz Rummenigge", 2, "rummenigge"), ("Vincent Kompany Bayern", 1, "kompany"),
     ("Joshua Kimmich Bayern", 1, "kimmich"), ("Michael Olise Bayern", 1, "olise"), ("Rudi Völler", 1, "voeller"),
     ("Harry Kane Bayern", 1, "kane"), ("Gianluigi Donnarumma", 1, "donnarumma"), ("Jan-Christian Dreesen", 1, "dreesen"),
     ("Mercedes-Benz Stadium Atlanta", 1, "mbstadium"), ("Justizpalast München", 1, "justiz_muenchen")]
if len(sys.argv) > 1:
    import json; Q = [tuple(x) for x in json.load(open(sys.argv[1], encoding="utf-8"))]
for q, n, p, *extra in Q:
    if any(f.startswith(p + "_") for f in os.listdir(DIR)): print("já tem", p); continue
    r = subprocess.run([sys.executable, "scripts/commons.py", DIR, q, str(n), p] + [str(int(e)) for e in extra])
    if not any(f.startswith(p + "_") for f in os.listdir(DIR)): print("NÃO ACHOU:", q)
    time.sleep(3)
print("pronto: confira se cada foto mostra a pessoa certa antes do commit")
