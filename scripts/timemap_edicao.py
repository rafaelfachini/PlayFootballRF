"""Tabela de conversão de tempos: áudio original -> narração montada por scripts/montar_edicao.py.

uso: python3 scripts/timemap_edicao.py <config.json> <saida.mp3> <timemap.json>

Refaz os mesmos cortes do montar_edicao.py (lê <saida.mp3>.json com os cortes reais de cada segmento e repete o
encurtamento das pausas internas) e grava os trechos mantidos: {"orig": [a, b], "edit": [c, d]}.
Serve para levar para a narração nova tempos que já foram conferidos no áudio original (ex.: momentos em P&B).
Use to_edit(x) de scripts/timemap.py, que lê transcripts/timemap.json, ou a função abaixo.
"""
import sys, json, os
sys.argv, _args = sys.argv[:1], sys.argv[1:]
cfg_p, out_p, map_p = _args
import numpy as np
import importlib.util

spec = importlib.util.spec_from_file_location("me", os.path.join(os.path.dirname(os.path.abspath(__file__)), "montar_edicao.py"))
src = open(spec.origin).read()
# só as funções de leitura e de detecção de silêncio (sem executar a montagem)
ns = {}
exec(src[src.index("import sys"):src.index("cache = {}")].replace("cfg = json.load(open(sys.argv[1])); out = sys.argv[2]", ""), ns)
load, silences, SR = ns["load"], ns["silences"], ns["SR"]

cfg = json.load(open(cfg_p)); real = json.load(open(out_p + ".json"))
segs, t, cache = [], 0.0, {}
for k, (s, r) in enumerate(zip(cfg["segmentos"], real["segmentos"])):
    f = s["arquivo"]
    if f not in cache: cache[f] = load(f)
    a = cache[f]; st, en = r["de"], r["ate"]
    seg = a[int(st * SR): int(en * SR)]
    half = cfg["pausa"] / 2; pos = 0.0
    for x0, x1 in silences(seg, min_len=0.2):
        if x0 < 0.05 or x1 > len(seg) / SR - 0.05 or x1 - x0 <= cfg["pausa"] + 0.05: continue
        a_end, b_start = x0 + half, x1 - half
        d = a_end - pos
        segs.append({"orig": [round(st + pos, 3), round(st + a_end, 3)], "edit": [round(t, 3), round(t + d, 3)]})
        # crossfade de 20 ms: o fim do trecho (a_end..a_end+xf) se mistura com b_start..b_start+xf, então b_start cai em t
        t += d; pos = b_start
    d = en - st - pos
    segs.append({"orig": [round(st + pos, 3), round(en, 3)], "edit": [round(t, 3), round(t + d, 3)]})
    t += d + r["pausa_depois"]
json.dump({"source": cfg["segmentos"][0]["arquivo"], "narracao": out_p, "segments": segs, "edit_dur": round(t, 3)},
          open(map_p, "w"), indent=1)
print(f"{len(segs)} trechos, duração {t:.2f} s (montagem: {real['duracao']} s)")
