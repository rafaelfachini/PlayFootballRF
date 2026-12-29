"""Mistura da narração com a trilha (scripts/trilha_musica.py), com a música abaixando sob a voz como num editor (keyframes).

uso: python3 scripts/mixar_musica.py <voz.wav> <trilha.wav> <saida.wav> [volume=0.19] [abaixa_db=14]

- A música desce `abaixa_db` antes de a voz entrar (0,15 s) e fica baixa nas pausas curtas entre as frases (até 0,8 s); só volta
  nas pausas de verdade, subindo em 0,5 s. O ducking do MODELO_EDICAO (sidechaincompress, release de 400 ms) abaixava ~20 dB e
  subia 16 dB em 0,2 s a cada pausa de 0,3 s: no vídeo 09 a música "comia" o fim das palavras fracas (o "a" de "trinta").
- `volume`: 0,19 com a voz em -20 LUFS (masterizar_narracao.py final), a mesma proporção do 0,30 do vídeo 02 (voz em -16).
- Fade-in de 1 s e fade-out de 4 s na música. Saída estéreo 48 kHz em float; o volume final do vídeo sai de
  `masterizar_narracao.py final <saida> <video.wav> -14`.
"""
import subprocess, sys
import numpy as np

voz, trilha, out = sys.argv[1:4]
VOL = float(sys.argv[4]) if len(sys.argv) > 4 else 0.19
DUCK = float(sys.argv[5]) if len(sys.argv) > 5 else 14.0
SR = 48000


def rd(f, ch):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)


v = rd(voz, 1)[:, 0]
m = rd(trilha, 2)
n = len(v)
m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]

B = int(.02 * SR); nb = n // B + 1
vb = np.pad(v, (0, nb * B - n))
d = 10 * np.log10(np.mean(vb.reshape(nb, B) ** 2, 1) + 1e-14)
ativo = d > np.percentile(d, 95) - 35                                   # blocos de 20 ms com voz
hold, pre = int(.8 / .02), int(.15 / .02)
idx = np.flatnonzero(ativo)
baixo = np.zeros(nb, bool)
for i in idx: baixo[max(0, i - pre):i + hold] = True                    # desce antes da voz e segura nas pausas curtas
alvo = np.where(baixo, -DUCK, 0.0)
g = np.zeros(nb); a_dn, a_up = np.exp(-.02 / .15), np.exp(-.02 / .5)    # desce em ~0,15 s, sobe em ~0,5 s
for i in range(nb):
    prev = g[i - 1] if i else alvo[0]
    k = a_dn if alvo[i] < prev else a_up
    g[i] = k * prev + (1 - k) * alvo[i]
gs = np.interp(np.arange(n), np.arange(nb) * B + B / 2, g)
env = 10 ** (gs / 20) * VOL
fi, fo = int(1 * SR), int(4 * SR)
env[:fi] *= np.linspace(0, 1, fi); env[-fo:] *= np.linspace(1, 0, fo)
mus = m * env[:, None]
mix = mus + v[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", out],
               input=mix.tobytes(), check=True)

# relatório: música sob a voz, nas pausas curtas e nas pausas longas (RMS em blocos de 20 ms)
mb = np.pad(mus[:, 0], (0, nb * B - n)); dm = 10 * np.log10(np.mean(mb.reshape(nb, B) ** 2, 1) + 1e-14)
dv = d
fala = ativo
print(f"voz na fala: {np.median(dv[fala]):.1f} dB | música sob a voz: {np.median(dm[fala]):.1f} dB "
      f"({np.median(dv[fala]) - np.median(dm[fala]):.1f} dB abaixo) | música nas pausas longas: "
      f"{np.median(dm[~baixo][fi // B:-fo // B]) if (~baixo).sum() > 25 else float('nan'):.1f} dB")
print(out)
