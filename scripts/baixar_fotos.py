"""Download the remaining free photos (Wikimedia Commons) on a home connection (Commons rate-limits the cloud).
    python3 scripts/baixar_fotos.py
Writes images/<prefix>_NN.jpg and appends author/licence to images/credits.jsonl (for the video description)."""
import os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
os.makedirs("images", exist_ok=True)
Q = [("Jude Bellingham Real Madrid", 1, "bellingham"), ("Florian Wirtz", 1, "wirtz"), ("Bukayo Saka Arsenal", 1, "saka"),
     ("Uli Hoeneß FC Bayern", 2, "hoeness"), ("Karl-Heinz Rummenigge", 2, "rummenigge"), ("Vincent Kompany Bayern", 1, "kompany"),
     ("Joshua Kimmich Bayern", 1, "kimmich"), ("Michael Olise Bayern", 1, "olise"), ("Rudi Völler", 1, "voeller"),
     ("Harry Kane Bayern", 1, "kane"), ("Gianluigi Donnarumma", 1, "donnarumma"), ("Jan-Christian Dreesen", 1, "dreesen"),
     ("Mercedes-Benz Stadium Atlanta", 1, "mbstadium"), ("Justizpalast München", 1, "justiz_muenchen")]
for q, n, p in Q:
    if any(f.startswith(p + "_") for f in os.listdir("images")): print("já tem", p); continue
    subprocess.run([sys.executable, "scripts/commons.py", "images", q, str(n), p]); time.sleep(3)
print("pronto: confira se cada foto mostra a pessoa certa antes do commit")
