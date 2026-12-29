"""Trilha do vídeo: junta as faixas nos trechos definidos no EDL e corta seco nos trechos em preto e branco.
uso: python3 scripts/trilha_musica.py scripts/edl_<jogador>.py <saida.wav>

O EDL define MUSICA = dict(faixas={nome: (arquivo, fim_util)}, partes=[(inicio, nome), ...]) (uma faixa só = uma parte):
- cada parte toca a faixa a partir de onde ela parou da última vez (sem repetir o começo); uma parte (inicio, nome, "do_inicio")
  recomeça a faixa do começo (no vídeo 09, a Beat Your Competition volta inteira no último capítulo em vez de dar a volta 15 s depois);
  se a faixa acabar (fim_util = antes do fade/silêncio do final do arquivo), volta ao início com crossfade de 2 s;
- troca de faixa com crossfade curto (0,5 s);
- P&B (GRADE "bw" do EDL): a música some seco no início e volta seco quando a cor volta (continua correndo por baixo);
- todas as faixas no mesmo loudness (-16 LUFS); o volume baixo e o ducking sob a voz ficam no montar_video.py (--music)."""
import sys, subprocess, importlib.util, numpy as np

edl_f, out = sys.argv[1:3]
spec = importlib.util.spec_from_file_location("edl", edl_f); edl = importlib.util.module_from_spec(spec); spec.loader.exec_module(edl)
SR = 48000
M = edl.MUSICA
TOTAL = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", edl.AUDIO],
                            capture_output=True, text=True).stdout)


def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


tracks = {k: (load(f), int(end * SR)) for k, (f, end) in M["faixas"].items()}
pos = {k: 0 for k in tracks}
bed = np.zeros((int(TOTAL * SR), 2), np.float32)
XF, WRAP = int(.5 * SR), int(2 * SR)
parts = [tuple(p) + ("",) * (3 - len(p)) for p in M["partes"]] + [(TOTAL, None, "")]
for (t0, k, modo), (t1, _, _) in zip(parts, parts[1:]):
    if modo == "do_inicio": pos[k] = 0
    a, b = int(t0 * SR), min(int(t1 * SR) + XF, len(bed))   # cada parte sobra 0,5 s por baixo da seguinte (crossfade)
    x, end = tracks[k]; need = b - a; seg = np.zeros((need, 2), np.float32); p = pos[k]; i = 0
    while i < need:
        n = min(need - i, end - p); seg[i:i + n] = x[p:p + n]; i += n; p += n
        if i < need:   # a faixa acabou: volta ao começo com crossfade
            w = min(WRAP, i); r = np.linspace(1, 0, w)[:, None]
            head = x[:w] * (1 - r); seg[i - w:i] = seg[i - w:i] * r + head; p = w
    pos[k] = p - XF
    env = np.ones((need, 1), np.float32)
    if t0 > 0: env[:XF, 0] = np.linspace(0, 1, XF)
    if t1 < TOTAL: env[-XF:, 0] = np.linspace(1, 0, XF)
    bed[a:b] += seg * env
    print(f"{t0:7.2f}-{t1:7.2f}  {k}  (faixa até {p / SR:.1f}s)")
for a, b in [(a, b) for a, b, kind in getattr(edl, "GRADE", []) if kind == "bw"]:
    bed[int(a * SR):int(b * SR)] = 0
    print(f"P&B {a:.2f}-{b:.2f}: música cortada")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", out],
               input=np.clip(bed, -1, 1).astype(np.float32).tobytes(), check=True)
print(out)
