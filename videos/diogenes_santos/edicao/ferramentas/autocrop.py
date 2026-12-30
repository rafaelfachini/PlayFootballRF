"""Recorte por cena: tira o logo do canto com o menor zoom possível, mantendo a cabeça inteira no quadro.
Rostos: an/<corte>.json (YuNet a 4 fps). Saída: crops.json {"corte@ss": [x0,y0,x1,y1]}. Uso: python3 autocrop.py"""
import importlib.util, json, os
import numpy as np
A = (.03, 0, .19, .12); B7 = (.02, 0, .21, .165); C = (.03, 0, .14, .215); D = (.03, 0, .14, .205); N = (.02, 0, .21, .125)
LOGO = {"01": C, "12": D, "11": D, "13": D, "16": D, "17": D, "18": D, "43": D, "19": A, "22": A, "23": A, "24": A, "31": A, "34": A, "36": A, "37": A, "42": A, "44": A, "53": D, "54": A, "57": A, "59": A, "61": A, "64": A, "65": A, "39": B7, "55": B7, "51": D, "52": D,
        "04": B7, "20": B7, "38": B7, "21": N, "35": N}
FIXO = {"08_1": (.30, 0, .70, 1), "10_1": (0, .2, 1, .76), "05_1": None}
if __name__ == "__main__":
    if os.path.exists("crops.json"): os.remove("crops.json")
    sp = importlib.util.spec_from_file_location("edl", "edl_diogenes.py"); e = importlib.util.module_from_spec(sp); sp.loader.exec_module(e)
    S = sorted(e.S, key=lambda x: x[0]); out = {}
    for i, (t, x) in enumerate(S):
        if x["k"] != "clip" or "crop" in x: continue
        cut, ss = x["cut"], x["ss"]; d = ((S[i + 1][0] if i + 1 < len(S) else 569.18) - t) * x["slow"]
        if cut in FIXO:
            if FIXO[cut]: out[f"{cut}@{ss}"] = FIXO[cut]
            continue
        if not cut[2:3] == "_" or cut[:2] not in LOGO: continue
        lx0, ly0, lx1, ly1 = LOGO[cut[:2]]
        a = json.load(open(f"an/{cut}.json")) if os.path.exists(f"an/{cut}.json") else []
        F = [f for tt, fs in a if ss - .15 <= tt <= ss + d + .15 for f in fs if f[4] > .7]
        big = max([f[3] for f in F], default=0); F = [f for f in F if f[3] > .55 * big and f[3] > .05]
        # caixa da cabeça: 35% da altura do rosto acima (cabelo), 12% dos lados e embaixo
        H = [(f[0] - .12 * f[2], f[1] - .38 * f[3], f[0] + 1.12 * f[2], f[1] + 1.1 * f[3]) for f in F]
        best = None
        for z in np.arange(1.0, .74, -.01):
            for x0 in np.linspace(0, 1 - z, 9):
                for y0 in np.linspace(0, 1 - z, 9):
                    x1, y1 = x0 + z, y0 + z
                    fora = x0 >= lx1 or y0 >= ly1 or x1 <= lx0
                    if not fora: continue
                    corta = sum(max(0, x0 + .01 - h[0]) + max(0, y0 + .015 - h[1]) + max(0, h[2] - x1 + .01) + max(0, h[3] - y1) for h in H) / max(1, len(H))
                    cx = np.mean([(h[0] + h[2]) / 2 for h in H]) if H else .5
                    c = (1 - z) * 4 + corta * 60 + abs((cx - x0) / z - .5) * .15 + (0 if H else abs(y0 - (1 - z)) * .3)
                    if best is None or c < best[0]: best = (c, corta, z, x0, y0)
        c, corta, z, x0, y0 = best; out[f"{cut}@{ss}"] = [round(v, 3) for v in (x0, y0, x0 + z, y0 + z)]
        print(f"{t:6.1f} {cut}@{ss} zoom {1 / z:.2f} x {x0:.2f} y {y0:.2f} rostos {len(H)} cabeça {'CORTA %.3f' % corta if corta > .002 else 'ok'}")
    json.dump(out, open("crops.json", "w"), indent=0)
