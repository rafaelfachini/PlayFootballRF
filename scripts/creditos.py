"""Build deliverables/creditos_descricao.md from the EDL, images/credits.jsonl and footage/cuts metadata."""
import json, importlib.util, re, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s = importlib.util.spec_from_file_location('e', 'scripts/edl.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
imgs, cuts = [], []
for p in m.S.values():
    for x in p:
        if x[1] == 'img' and x[2] not in imgs: imgs.append(x[2])
        if x[1] == 'yt' and x[2].split('@')[0] not in cuts: cuts.append(x[2].split('@')[0])
cred = {}
for l in open('images/credits.jsonl'):
    d = json.loads(l); cred.setdefault(d['file'], d)
L = ["# Créditos (para a descrição do vídeo)", "", "## Fotos — Wikimedia Commons"]
for f in imgs:
    d = cred.get(f)
    if d: L.append(f"- {d['title'].replace('File:', '')} — {d['artist'] or 'autor desconhecido'} — {d['license']} — {d['source']}")
ids = {f"{it['n']:02d}_{it['k']}": it['id'] for it in json.load(open('footage/cuts/manifest.json'))}
for l in open('footage/cuts/extras.txt'):
    mm = re.match(r'(extra_\w+?)\.mp4 — https://youtu\.be/([\w-]+)', l)
    if mm: ids[mm.group(1)] = mm.group(2)
L += ["", "## Vídeos — YouTube (trechos de torcedores e vlogs)"]
seen = []
for c in cuts:
    v = ids.get(c)
    if v and v not in seen: seen.append(v); L.append(f"- https://youtu.be/{v}")
L += ["", "Imagens da FIFA em trechos curtos (até 5 s), em câmera lenta e com gráfico, para fins de comentário.", "Música: Biblioteca de Áudio do YouTube."]
open('deliverables/creditos_descricao.md', 'w').write("\n".join(L) + "\n")
print(len(imgs), 'fotos', len(seen), 'vídeos; sem crédito:', [f for f in imgs if f not in cred])
