"""Mix básico da narração (pedido do Rafa no vídeo 09: "faça só o básico, a qualidade do ElevenLabs já é boa").

1) ganhos: volume de cada arquivo para o mesmo nível (só ganho, sem EQ). Os valores vão como "ganho_db" no config do
   scripts/montar_edicao.py (com "acelerar_com": "psola" e "volume_fixo_db": 0).
       python3 scripts/masterizar_narracao.py ganhos Speed_1.wav Speed_2.wav ...
2) nivelar: depois da montagem e da aceleração, com as palavras do Whisper (tempo de início e fim de cada palavra):
       python3 scripts/masterizar_narracao.py nivelar <narracao_montada.wav> <palavras.json> <saida.wav>
   Ganho por frase, como o clip gain de um editor: mede o nível da fala de cada frase (K-weighted, só os trechos com voz) e
   compara com a mediana da narração. Frase mais de 0,75 dB abaixo sobe até a mediana; frase mais de 2 dB acima desce até
   1,5 dB acima (a ênfase continua). A troca de ganho fica no silêncio entre as frases (rampa de 40 ms). Não muda o timbre.
   No vídeo 09 o ElevenLabs deixou frases até 6 dB mais baixas ("o nervoso me pegou", "o Speed pede desculpa"), que o
   Rafa ouviu como queda de volume; o desvio entre as frases caiu de 2,9 para 0,95 dB. Gera <saida>.txt com cada correção.
3) final: depois do nivelamento e da aceleração ("acelerar_com": "rubberband3").
       python3 scripts/masterizar_narracao.py final <narracao_montada.wav> <saida.wav> [alvo_lufs=-20]
   Só volume até o alvo, com limitador nos picos (-1,2 dBTP). Nada de EQ, compressor, de-esser ou passa-alta: o R3 não muda
   o timbre (±0,6 dB). (O PSOLA pedia passa-alta em 70 Hz e +1,2 dB acima de 7 kHz para desfazer o que ele mudava.)

Por que a narração fica em -20 LUFS: é o arquivo da voz, mono. No vídeo (estéreo) a voz toca nos dois canais e conta 3 dB a
mais: -20 mono vira -17 no vídeo, e a música soma um pouco. No vídeo 09, com as frases niveladas e a música, -14 LUFS no
vídeo pediu só +3 dB, e o limitador reduziu mais de 1 dB em 1,5% do tempo (no máximo 2,7 dB). Sem nivelar e medindo o arquivo
mono sozinho a -14, o limitador cortava até 12 dB em 27% da fala e mudava o timbre em até 4 dB. A versão anterior deste
script (EQ de casamento, compressão, presença, de-esser, -14 LUFS no arquivo mono) mudou o timbre e foi reprovada pelo Rafa.
4) música e volume do vídeo: scripts/trilha_musica.py e a mistura do MODELO_EDICAO.md (seção 6). Com a voz em -20 (e não -16,
   como no vídeo 02), a música vai a 0,19 em vez de 0,30 e o limiar do ducking a 0.0126 em vez de 0.02: a mesma proporção.
   Depois, `final <mistura> <saída> -14` leva o vídeo a -14 LUFS.
"""
import re, subprocess, sys   # nivelar usa numpy, scipy e pyloudnorm (pip install scipy pyloudnorm)


def measure(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])


def ganhos(files, alvo=-23.0):
    for f in files: print(f"{f}: ganho_db {alvo - measure(f)[0]:+.2f}")




def nivelar(inp, wj, out):
    import json
    import numpy as np, pyloudnorm as pyln
    from scipy.signal import lfilter
    SR = 44100
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", inp, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    z = x.copy()
    for f in pyln.Meter(SR)._filters.values(): z = lfilter(f.b, f.a, z)          # K-weighting do BS.1770
    B = int(.05 * SR); nb = len(z) // B; eb = np.mean(z[:nb * B].reshape(nb, B) ** 2, 1)
    J = json.load(open(wj))
    if J and isinstance(J[0], dict) and "words" in J[0]: J = [w for s_ in J for w in s_["words"]]   # scripts/transcribe.py
    W = [(w["w"].strip(), w["s"], w["e"]) if isinstance(w, dict) else (str(w[0]).strip(), w[-2], w[-1]) for w in J]
    ph, cur = [], []
    for i, (w, a, b) in enumerate(W):
        cur.append((w, a, b))
        nxt = W[i + 1][1] if i + 1 < len(W) else 1e9
        if w.endswith((".", "?", "!", ",", ":", ";")) or nxt - b > 0.25 or i == len(W) - 1: ph.append(cur); cur = []
    P = []
    for p in ph:
        a, b = p[0][1], p[-1][2]
        e = eb[int(a / .05):max(int(a / .05) + 1, int(b / .05))]; d = 10 * np.log10(e + 1e-14)
        act = e[(d > d.max() - 20) & (d > -55)]
        if len(act): P.append(dict(a=a, b=b, l=-0.691 + 10 * np.log10(np.mean(act)), t=" ".join(w for w, _, _ in p)))
    dur = np.array([p["b"] - p["a"] for p in P]); L = np.array([p["l"] for p in P])
    o = np.argsort(L); alvo = L[o][np.searchsorted(np.cumsum(dur[o]), dur.sum() / 2)]      # mediana ponderada pela duração
    for p in P:
        d = p["l"] - alvo
        p["g"] = float(np.clip(-d if d < -0.75 else -(d - 1.5) if d > 2.0 else 0.0, -6, 6))
    bounds = []                                    # troca de ganho no ponto mais silencioso entre uma frase e a seguinte
    for k in range(1, len(P)):
        a0, a1 = P[k - 1]["b"] - 0.06, P[k]["a"] + 0.06
        if a1 <= a0: a1 = a0 + 0.12
        i0 = int(a0 / .05); i1 = max(i0 + 1, int(a1 / .05))
        bounds.append(int((i0 + int(np.argmin(eb[i0:i1])) + .5) * B))
    g = np.zeros(len(x)); edges = [0] + bounds + [len(x)]; R = int(.04 * SR)
    for k, p in enumerate(P): g[edges[k]:edges[k + 1]] = p["g"]
    for k, c in enumerate(bounds):
        lo, hi = max(0, c - R // 2), min(len(x), c + R // 2); g[lo:hi] = np.linspace(P[k]["g"], P[k + 1]["g"], hi - lo)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_f32le", out],
                   input=(x * 10 ** (g / 20)).tobytes(), check=True)
    G = np.array([p["g"] for p in P]); mm = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
    rel = [f"mediana da fala {alvo:.1f} LUFS | {len(P)} frases, {int((G != 0).sum())} corrigidas | "
           f"desvio entre as frases {np.std(L - alvo):.2f} -> {np.std(L + G - alvo):.2f} dB"]
    rel += [f"{mm(p['a']):>7s}  {p['l'] - alvo:+5.1f} dB  ganho {p['g']:+4.1f} dB  {p['t'][:90]}" for p in P if p["g"]]
    open(out + ".txt", "w").write("\n".join(rel) + "\n"); print(rel[0])


def final(inp, out, alvo=-20.0):
    tmp = inp
    g = alvo - measure(tmp)[0]
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                        f"volume={g:.2f}dB,aresample=176400,alimiter=limit=0.87:attack=5:release=80:level=disabled:asc=1,aresample=44100",
                        "-c:a", "pcm_s16le", out], check=True)
        I, P = measure(out); print(f"ganho {g:+.2f} dB -> {I} LUFS, pico {P} dBTP")
        if abs(I - alvo) <= 0.1: break
        g += alvo - I


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "ganhos": ganhos(sys.argv[2:])
    elif len(sys.argv) >= 5 and sys.argv[1] == "nivelar": nivelar(*sys.argv[2:5])
    elif len(sys.argv) >= 4 and sys.argv[1] == "final": final(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else -20.0)
    else: print(__doc__)
