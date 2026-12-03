"""Download the free photos (Wikimedia Commons) on a home connection (Commons rate-limits the cloud).
    python3 scripts/baixar_fotos.py
Writes images/<prefix>_NN.jpg and appends author/licence to images/credits.jsonl (for the video description).
Garnacho video: photos are predominantly of Garnacho (United, Argentina, Chelsea, Villa); other people only where named."""
import os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
os.makedirs("images", exist_ok=True)
Q = [  # Garnacho first, several searches so each phase of his career has photos
     ("Alejandro Garnacho Manchester United", 12, "garnacho_utd"), ("Alejandro Garnacho Argentina", 5, "garnacho_arg"),
     ("Alejandro Garnacho Chelsea", 5, "garnacho_che"), ("Alejandro Garnacho Aston Villa", 4, "garnacho_avl"),
     ("Alejandro Garnacho", 8, "garnacho"), ("Garnacho Manchester United 2023", 4, "garnacho_2023"), ("Garnacho Manchester United 2024", 4, "garnacho_2024"),
     # named in the narration (short support shots only)
     ("Cristiano Ronaldo Manchester United 2022", 2, "ronaldo"), ("Bruno Fernandes Manchester United", 1, "bruno"),
     ("Casemiro Manchester United", 1, "casemiro"), ("Harry Maguire Manchester United", 1, "maguire"),
     ("Diogo Dalot", 1, "dalot"), ("Lisandro Martínez Manchester United", 1, "lisandro"), ("Paul Scholes", 1, "scholes"),
     ("Ángel Di María Argentina", 1, "dimaria"), ("Rúben Amorim", 1, "amorim"), ("Enzo Maresca Chelsea", 1, "maresca"),
     ("Cole Palmer Chelsea", 1, "palmer"), ("Unai Emery Aston Villa", 1, "emery"), ("Piers Morgan", 1, "piers")]
for q, n, p in Q:
    if any(f.startswith(p + "_") for f in os.listdir("images")): print("já tem", p); continue
    subprocess.run([sys.executable, "scripts/commons.py", "images", q, str(n), p]); time.sleep(3)
print("pronto: confira se cada foto mostra a pessoa certa antes do commit")
