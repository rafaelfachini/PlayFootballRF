"""Igualar e masterizar a narração gravada pelo Rafa (vídeo 09 em diante).

Dois passos, antes e depois da montagem (scripts/montar_edicao.py):

1) igualar: cada arquivo gravado vai para a curva de timbre mediana dos arquivos (EQ de casamento em 1/3 de oitava,
   suavizado, no máximo ±4 dB e só onde passa de 0,4 dB) e para o mesmo volume (-25,5 LUFS, com folga para a montagem).
       python3 scripts/masterizar_narracao.py igualar <pasta_saida> Speed_1.wav Speed_2.wav ...
   Grava <pasta_saida>/igualado_<nome>.wav; esses arquivos entram no config do montar_edicao (com volume_fixo_db 0).

2) master: tratamento da voz e volume final, depois da montagem e da aceleração (montar_edicao com "acelerar_com": "psola").
       python3 scripts/masterizar_narracao.py master <narracao_montada.wav> <saida.wav> [presenca_db=1.0]
   passa-alta 80 Hz -> rotação de fase (picos de vogal mais baixos) -> compressão RMS 2:1 a partir de -20 dB ->
   compressão de picos 4:1 a partir de -18 dB -> EQ de casamento que devolve o timbre da gravação original (+1 dB de
   presença em 2,5–4 kHz) -> de-esser leve -> ganho até -14 LUFS -> limitador em -1,6 dBTP (amostragem 4x).
   Sem redução de ruído (regra do canal). A compressão foi calibrada para não espremer a voz: a faixa dinâmica da
   fala passa de ~5,5 LU para ~2,7 LU.

O vídeo montado com essa narração usa VOZ_TRATADA = True na EDL, para o montar_video.py não tratar a voz de novo.
"""
import json, re, subprocess, sys, tempfile, os
import numpy as np

SR = 44100
CEN = [63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000,
       6300, 8000, 10000, 12500, 16000]


def load(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)


def bands(a, mask=None, n=4096, gate=-40):
    win = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / SR); P = np.zeros(n // 2 + 1); c = 0
    for j, i in enumerate(range(0, len(a) - n, n // 2)):
        x = a[i:i + n]
        if mask is not None and j >= len(mask): break   # o EQ deixa o arquivo alguns ms mais longo
        ok = mask[j] if mask is not None else 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9) > gate
        if ok: P += np.abs(np.fft.rfft(x * win)) ** 2; c += 1
    P /= max(c, 1)
    B = np.array([10 * np.log10(P[(fr >= x / 2 ** (1 / 6)) & (fr < x * 2 ** (1 / 6))].mean() + 1e-20) for x in CEN])
    return B - B[8:16].mean()                     # referência: faixa de 400 Hz a 2,5 kHz


def speech_mask(a, n=4096):
    return [20 * np.log10(np.sqrt(np.mean(a[i:i + n] ** 2)) + 1e-9) > -45 for i in range(0, len(a) - n, n // 2)]


def measure(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return (float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"LRA:\s+([\d.]+) LU", o)[-1]),
            float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1]))


def firequalizer(gains, delay):
    ent = ";".join(f"entry({c},{x:.2f})" for c, x in zip([20] + CEN + [22000], [gains[0]] + list(gains) + [gains[-1]]))
    return f"firequalizer=gain_entry='{ent}':gain='cubic_interpolate(f)':delay={delay}:accuracy=1"


def ff(inp, af, out, codec="pcm_f32le"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-af", af, "-c:a", codec, out], check=True)


def igualar(outdir, files, alvo_lufs=-25.5):
    os.makedirs(outdir, exist_ok=True)
    B = {f: bands(load(f)) for f in files}
    M = np.median(list(B.values()), axis=0)
    rel = {}
    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            d = np.convolve(np.pad(B[f] - M, 1, mode="edge"), [.25, .5, .25], "valid")
            g = np.clip(-d, -4, 4); g[np.abs(g) < 0.4] = 0
            eq = os.path.join(tmp, "eq.wav"); ff(f, firequalizer(g, 0.1), eq)
            gain = alvo_lufs - measure(eq)[0]
            out = os.path.join(outdir, "igualado_" + os.path.splitext(os.path.basename(f))[0] + ".wav")
            ff(eq, f"volume={gain:.2f}dB", out, "pcm_s16le")
            rel[os.path.basename(f)] = dict(ganho_db=round(gain, 2), eq={c: round(float(x), 1) for c, x in zip(CEN, g) if x})
            print(f"{os.path.basename(f):28s} ganho {gain:+.2f} dB | EQ " + " ".join(f"{c}:{x:+.1f}" for c, x in zip(CEN, g) if x))
    json.dump(rel, open(os.path.join(outdir, "igualar.json"), "w"), ensure_ascii=False, indent=1)


DYN = ("highpass=f=80:poles=2,"
       "allpass=f=150:t=q:w=0.7,allpass=f=300:t=q:w=0.7,allpass=f=600:t=q:w=0.7,"
       "acompressor=threshold=-20dB:ratio=2:attack=10:release=150:knee=6:detection=rms,"
       "acompressor=threshold=-18dB:ratio=4:attack=0.5:release=40:knee=3:detection=peak")


def master(inp, out, presenca=1.0, alvo=-14.0):
    raw = load(inp); M = speech_mask(raw); T = bands(raw, M)
    tgt = T.copy()
    for c, k in ((2000, .5), (2500, 1), (3150, 1), (4000, 1), (5000, .5)): tgt[CEN.index(c)] += presenca * k
    with tempfile.TemporaryDirectory() as tmp:
        d = os.path.join(tmp, "d.wav"); e = os.path.join(tmp, "e.wav"); c = os.path.join(tmp, "c.wav")
        ff(inp, DYN, d); src = d; eq = np.zeros(len(CEN))
        for it in range(3):                       # casa o timbre com a gravação original em até 3 rodadas
            diff = bands(load(src), M) - tgt
            print(f"rodada {it + 1}: desvio máx do timbre-alvo (100 Hz–12,5 kHz) {np.abs(diff[2:24]).max():.2f} dB")
            if np.abs(diff[2:24]).max() < 0.6: break
            eq = np.clip(eq - np.convolve(np.pad(diff, 1, mode="edge"), [.25, .5, .25], "valid"), -6, 6)
            ff(d, firequalizer(eq, 0.05), e); src = e
        ff(src, "deesser=i=0.25:m=0.5:f=0.6:s=o", c)
        I, LRA, TP = measure(c); print(f"depois do tratamento: {I} LUFS, LRA {LRA}, pico {TP}")
        g = alvo - I
        for it in range(5):
            ff(c, f"volume={g:.2f}dB,aresample=176400,alimiter=limit=0.83:attack=2:release=50:level=disabled:asc=1,aresample=44100", out, "pcm_s16le")
            I2, LRA2, TP2 = measure(out); print(f"passada {it + 1}: ganho {g:+.2f} dB -> {I2} LUFS, LRA {LRA2}, pico real {TP2}")
            if abs(I2 - alvo) <= 0.1: break
            g += alvo - I2
    json.dump(dict(eq={c: round(float(x), 2) for c, x in zip(CEN, eq)}, presenca_db=presenca, ganho_db=round(g, 2)),
              open(os.path.splitext(out)[0] + "_master.json", "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "igualar": igualar(sys.argv[2], sys.argv[3:])
    elif len(sys.argv) >= 4 and sys.argv[1] == "master": master(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
    else: print(__doc__)
