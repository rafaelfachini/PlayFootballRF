"""Mix básico da narração. Caminho aprovado no vídeo 09 (29/12/2026): cada arquivo no volume original ("deixe todos arquivos no
volume que estava no original e só mexa no ganho geral se necessário"), `suave` e `final`. O `ganhos` e o `nivelar` foram
reprovados (o nivelamento frase por frase criou variações de volume que o Rafa não ouvia no original) e ficam só como registro.

suave: python3 scripts/masterizar_narracao.py suave <narracao_montada.wav> <saida.wav>
   Ajuste lento, como quem mexe devagar no fader: só onde o volume de 3 s fica mais de 1,5 dB acima ou abaixo da mediana
   (no vídeo 09, o trecho do KSI ficava +3 dB). No máximo ±4 dB, mudando no máximo ~1 dB/s e sem degrau entre frases, para
   não mudar a intenção da fala. No vídeo 09: ganho de -3,1 a +2,4 dB; tempo fora de ±3 dB da mediana: 12% -> 1%.
 (pedido do Rafa no vídeo 09: "faça só o básico, a qualidade do ElevenLabs já é boa").

1) ganhos: volume de cada arquivo para o mesmo nível (só ganho, sem EQ). Os valores vão como "ganho_db" no config do
   scripts/montar_edicao.py (com "acelerar_com": "psola" e "volume_fixo_db": 0).
       python3 scripts/masterizar_narracao.py ganhos Speed_1.wav Speed_2.wav ...
2) nivelar: depois da montagem e da aceleração, com as palavras do Whisper (tempo de início e fim de cada palavra):
       python3 scripts/masterizar_narracao.py nivelar <narracao_montada.wav> <palavras.json> <saida.wav>
   Ganho por frase, como o clip gain de um editor, trocado no silêncio entre as frases (rampa de 40 ms); não muda o timbre.
   Etapa 1: frase mais de 1 dB abaixo da mediana sobe até ela (frase curta junta com a vizinha de volume mais parecido).
   Etapa 2: o volume de 3 s (o que o ouvido percebe como "subiu/desceu") fica a ±1 dB da mediana.
   No vídeo 09 o ElevenLabs deixou frases até 6 dB mais baixas ("o nervoso me pegou", "o Speed pede desculpa"); o tempo com o
   volume a mais de 2 dB da mediana caiu de 26% para 7%. Gera <saida>.txt com cada correção.
3) final: depois do `suave` e da aceleração ("acelerar_com": "rubberband3").
       python3 scripts/masterizar_narracao.py final <narracao_montada.wav> <saida.wav> [alvo_lufs=-20]
   Só volume até o alvo, com limitador nos picos (-1,2 dBTP). Nada de EQ, compressor, de-esser ou passa-alta: o R3 não muda
   o timbre (±0,6 dB). (O PSOLA pedia passa-alta em 70 Hz e +1,2 dB acima de 7 kHz para desfazer o que ele mudava.)

Por que a narração fica em -20 LUFS: é o arquivo da voz, mono. No vídeo (estéreo) a voz toca nos dois canais e conta 3 dB a
mais: -20 mono vira -17 no vídeo, e a música soma um pouco. No vídeo 09, com as frases niveladas e a música, -14 LUFS no
vídeo pediu só +3 dB, e o limitador reduziu mais de 1 dB em 1,5% do tempo (no máximo 2,7 dB). Sem nivelar e medindo o arquivo
mono sozinho a -14, o limitador cortava até 12 dB em 27% da fala e mudava o timbre em até 4 dB. A versão anterior deste
script (EQ de casamento, compressão, presença, de-esser, -14 LUFS no arquivo mono) mudou o timbre e foi reprovada pelo Rafa.
4) música e volume do vídeo: scripts/trilha_musica.py e scripts/mixar_musica.py, com o volume da música proporcional ao da voz
   (0,30 com a voz em -16 LUFS; 0,19 com a voz em -20).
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
    ph, cur = [], []        # frases: pontuação ou pausa de verdade entre as palavras
    for i, (w, a, b) in enumerate(W):
        cur.append((w, a, b))
        nxt = W[i + 1][1] if i + 1 < len(W) else 1e9
        if w.endswith((".", "?", "!", ",", ":", ";")) or nxt - b > 0.25 or i == len(W) - 1: ph.append(cur); cur = []
    def lv(p):                                                      # energia da frase, só a parte com voz
        i0 = int(p[0][1] / .05); i1 = max(i0 + 1, int(p[-1][2] / .05)); e = eb[i0:i1]; d = 10 * np.log10(e + 1e-14)
        act = e[(d > d.max() - 20) & (d > -55)]
        return -0.691 + 10 * np.log10(np.mean(act)) if len(act) else -99.0
    k = 0                   # frase curta ("o KSI,") não tem nível confiável: junta com a vizinha de volume mais parecido
    while k < len(ph):
        if ph[k][-1][2] - ph[k][0][1] < 1.0 and len(ph) > 1:
            l = lv(ph[k]); dp = abs(lv(ph[k - 1]) - l) if k > 0 else 1e9; dn = abs(lv(ph[k + 1]) - l) if k + 1 < len(ph) else 1e9
            if dn <= dp: ph[k + 1] = ph[k] + ph[k + 1]
            else: ph[k - 1] = ph[k - 1] + ph[k]
            del ph[k]
        else: k += 1
    # 1) frase por frase (energia da frase, só a parte com voz): frase mais de 1 dB abaixo da mediana sobe até ela ("o nervoso
    #    me pegou" e "o Speed pede desculpa", no vídeo 09, estavam 5-6 dB abaixo). Frase alta só desce se passar de +4 dB.
    # 2) curto prazo (janela de 3 s, como o ouvido percebe "subiu/desceu"): os trechos que ficam mais de 1 dB acima ou
    #    abaixo da mediana (1 dB) são corrigidos nas frases que os formam. Medir só a frase isolada errava: no vídeo 09 "O KSI
    #    manda..." tem uma palavra forte, foi abaixada à toa e o Rafa ouviu um pico seguido de queda (2:15).
    P = [dict(a=p[0][1], b=p[-1][2], t=" ".join(w for w, _, _ in p)) for p in ph]
    E = eb; dB = 10 * np.log10(E + 1e-14) - 0.691; vz = dB > -50
    blk = [(int(p["a"] / .05), max(int(p["a"] / .05) + 1, int(p["b"] / .05))) for p in P]
    for p, (i0, i1) in zip(P, blk):
        d = dB[i0:i1]; act = E[i0:i1][(d > d.max() - 20) & (d > -55)]
        p["l"] = -0.691 + 10 * np.log10(np.mean(act)) if len(act) else np.nan
    dur = np.array([p["b"] - p["a"] for p in P]); L = np.array([p["l"] for p in P]); ok = ~np.isnan(L)
    o = np.argsort(L[ok]); alvo_f = L[ok][o][np.searchsorted(np.cumsum(dur[ok][o]), dur[ok].sum() / 2)]
    G = np.clip([0.0 if np.isnan(l) else -(l - alvo_f + 0.25) if l - alvo_f < -1.0 else -(l - alvo_f - 3.0) if l - alvo_f > 4.0 else 0.0
                  for l in L], -6, 6)
    def curto(gb):                                                  # loudness de 3 s (só os blocos com voz)
        en = E * 10 ** (gb / 10) * vz; c = np.convolve(en, np.ones(60), "same"); nv = np.convolve(vz * 1.0, np.ones(60), "same")
        return np.where(nv > 15, 10 * np.log10(c / np.maximum(nv, 1) + 1e-14) - 0.691, np.nan)
    gb = np.zeros(len(E))
    for k, (i0, i1) in enumerate(blk): gb[i0:i1] = G[k]
    c0 = curto(np.zeros(len(E))); alvo = np.nanmedian(c0[vz])
    for _ in range(12):
        c = curto(gb)
        for k, (i0, i1) in enumerate(blk):
            m = vz[i0:i1] & ~np.isnan(c[i0:i1])
            if not m.any(): continue
            d = np.mean(c[i0:i1][m]) - alvo
            if abs(d) > 1.0: G[k] = float(np.clip(G[k] - 0.6 * (d - np.sign(d) * 1.0), -6, 6)); gb[i0:i1] = G[k]
    c1 = curto(gb)
    for k, p in enumerate(P): p["g"] = round(float(G[k]), 1)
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
    fora = lambda c: np.mean(np.abs(c[vz & ~np.isnan(c)] - alvo) > 2) * 100
    rel = [f"mediana {alvo:.1f} LUFS (3 s, só fala) | {len(P)} frases, {int((G != 0).sum())} corrigidas | "
           f"tempo com o volume a mais de 2 dB da mediana: {fora(c0):.1f}% -> {fora(c1):.1f}%"]
    rel += [f"{mm(p['a']):>7s}  frase {p['l'] - alvo_f:+5.1f} dB  ganho {p['g']:+4.1f} dB  {p['t'][:90]}" for p in P if p["g"]]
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



def suave(fi, fo, T=1.5, MX=4.0, SU=3.0):
    import numpy as np, pyloudnorm as pyln
    from scipy.signal import lfilter
    from scipy.ndimage import gaussian_filter1d
    SR = 44100; B = int(.1 * SR)
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", fi, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    z = x.copy()
    for fl in pyln.Meter(SR)._filters.values(): z = lfilter(fl.b, fl.a, z)       # ponderação K (BS.1770)
    n = len(z) // B; e0 = np.mean(z[:n * B].reshape(n, B) ** 2, 1); act = 10 * np.log10(e0 + 1e-14) > -50

    def curva(g):                                                               # volume de 3 s, só fala, relativo à mediana
        e = e0 * 10 ** (g / 10); out = np.full(n, np.nan)
        for i in range(n):
            lo, hi = max(0, i - 15), min(n, i + 15); m = act[lo:hi]
            if m.sum() > 8: out[i] = 10 * np.log10(np.mean(e[lo:hi][m]))
        return out - np.nanmedian(out)

    g = np.zeros(n)
    for _ in range(6):
        c = curva(g)
        dev = np.where(np.isnan(c), 0, np.sign(c) * np.maximum(0, np.abs(c) - T))
        g = gaussian_filter1d(np.clip(g - 0.7 * dev, -MX, MX), SU * 10 / 2.355)  # SU s de suavização: sem degrau
    c0, c = curva(np.zeros(n)), curva(g)
    fora = lambda c, t: np.mean(np.abs(c[~np.isnan(c)]) > t) * 100
    print(f"fora de ±3 dB da mediana: {fora(c0, 3):.0f}% -> {fora(c, 3):.0f}% | ganho {g.min():+.1f} a {g.max():+.1f} dB | "
          f"mudança máx {np.max(np.abs(np.diff(g))) * 10:.1f} dB/s")
    y = x * 10 ** (np.interp(np.arange(len(x)), np.arange(n) * B + B / 2, g) / 20)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_f32le", fo],
                   input=y.tobytes(), check=True)

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "ganhos": ganhos(sys.argv[2:])
    elif len(sys.argv) >= 5 and sys.argv[1] == "nivelar": nivelar(*sys.argv[2:5])
    elif len(sys.argv) >= 4 and sys.argv[1] == "suave": suave(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 4 and sys.argv[1] == "final": final(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else -20.0)
    else: print(__doc__)
