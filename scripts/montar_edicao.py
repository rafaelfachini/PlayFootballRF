"""Monta a narração a partir de trechos de vários áudios (partes e correções), com as pausas do padrão do canal.

uso: python3 scripts/montar_edicao.py <config.json> <saida.mp3>

config.json:
{
  "pausa": 0.3,                      # silêncios internos maiores que isso viram 0,3 s
  "final": 1.0,                      # silêncio depois da última fala
  "velocidade": 1.12,                # opcional: acelera mantendo o tom (padrão do fluxo, MODELO_EDICAO.md seção 0)
  "acelerar_com": "rubberband3",    # opcional: "rubberband3" (R3, recomendado: uniforme e sem mudar o timbre), "psola" (ronco em 63 Hz e
                                     # buracos no começo de palavras), "atempo" (cortava sílabas) ou o rubberband R2 do ffmpeg (robótico)
  "volume_fixo_db": 0,               # opcional: ganho fixo no fim, no lugar do loudnorm (quando o Rafa pede só ajuste de volume)
  "segmentos": [
    {"arquivo": "audio/rafa_v2/parte_01.mp3", "de": 0, "ate": 34.04, "pausa_depois": 0.3},
    {"arquivo": "audio/trechos_6_e_8.mp3", "de": 0, "ate": null, "ganho_db": 1.4, "manter_pausas": true},
                                     # ganho_db: volume fixo do segmento; manter_pausas: arquivo já editado à mão pelo Rafa
    ...
  ],
  "correcoes": [                     # opcional: baixa uma faixa de frequência num trecho curto do arquivo de origem
    {"arquivo": "audio/x.mp3", "de": 87.22, "ate": 87.56, "banda": [3500, 10000], "ganho_db": -10}
  ]                                  # (ex.: chiado agudo numa sílaba); tempos do arquivo de origem, rampa de 20 ms nas pontas
}
"de"/"ate" são aproximados (início da primeira palavra / início da palavra seguinte, pelo Whisper; "ate": null = até o fim).
Cada corte é ajustado para o silêncio mais próximo, para não cortar sílaba. Grava <saida>.json com os cortes reais.
"""
import sys, json, subprocess
import numpy as np

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
SR = 44100; HOP = 0.01


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def silences(a, thr_db=-62, min_len=0.08):
    # -62 dB: o silêncio real do ElevenLabs fica perto de -75 dB; o "s" final das palavras decai até ~-55 dB e não pode ser cortado
    h = int(SR * HOP); n = len(a) // h
    db = 20 * np.log10(np.sqrt(np.mean(a[: n * h].reshape(n, h) ** 2, axis=1)) + 1e-9)
    q = db < thr_db; res, i = [], 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]: j += 1
            if (j - i) * HOP >= min_len: res.append((i * HOP, j * HOP))
            i = j
        else: i += 1
    return res


def corrige(a, f, correcoes):
    """Atenua a banda pedida dentro de [de, ate] (filtro por FFT no trecho, com rampas de 20 ms), sem mexer no tempo."""
    a = a.copy()
    for c in correcoes:
        if c["arquivo"] != f: continue
        pad = 0.05; i0 = max(0, int((c["de"] - pad) * SR)); i1 = min(len(a), int((c["ate"] + pad) * SR))
        x = a[i0:i1]; X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
        lo, hi = c["banda"]; m = np.clip(np.minimum((fr - lo * 0.85) / (lo * 0.15), (hi * 1.15 - fr) / (hi * 0.15)), 0, 1)
        band = np.fft.irfft(X * m, len(x))
        env = np.zeros(len(x)); r = int(0.02 * SR); j0 = int(pad * SR); j1 = len(x) - int(pad * SR)
        env[j0:j1] = 1; env[j0 - r:j0] = np.linspace(0, 1, r); env[j1:j1 + r] = np.linspace(1, 0, r)
        a[i0:i1] = x - band * env * (1 - 10 ** (c["ganho_db"] / 20))
    return a


cache = {}
pieces, log = [], []
for k, s in enumerate(cfg["segmentos"]):
    f = s["arquivo"]
    if f not in cache:
        a = corrige(load(f), f, cfg.get("correcoes", [])); cache[f] = (a, silences(a))
    a, sil = cache[f]; dur = len(a) / SR
    # início: fim do silêncio que termina perto de "de" (ou começo do arquivo)
    de = s.get("de") or 0.0
    if de <= 0.05:
        st = sil[0][1] - 0.04 if sil and sil[0][0] <= 0.02 else 0.0
    else:
        c = [x for x in sil if de - 0.9 <= x[1] <= de + 0.15]
        st = (max(c, key=lambda x: x[1])[1] - 0.06) if c else de - 0.03
    # fim: começo do silêncio perto de "ate" (ou fim do arquivo)
    ate = s.get("ate")
    if ate is None:
        en = min(sil[-1][0] + 0.12, dur) if sil and sil[-1][1] >= dur - 0.03 else dur
    else:
        c = [x for x in sil if ate - 1.2 <= x[0] <= ate + 0.1]
        en = (max(c, key=lambda x: x[0])[0] + 0.12) if c else ate - 0.03
    seg = a[int(st * SR): int(en * SR)].copy() * 10 ** (s.get("ganho_db", 0) / 20)
    # encurta silêncios internos para a pausa padrão: mantém o começo e o fim do próprio silêncio (respiro e ambiente
    # originais) e junta os dois com crossfade, sem inserir silêncio digital (evita estalos)
    inner = [] if s.get("manter_pausas") else silences(seg, min_len=0.2)
    xf = int(0.02 * SR); half = cfg["pausa"] / 2
    outp, pos = [], 0
    for x0, x1 in inner:
        if x0 < 0.05 or x1 > len(seg) / SR - 0.05 or x1 - x0 <= cfg["pausa"] + 0.05: continue
        a_end = int((x0 + half) * SR); b_start = int((x1 - half) * SR)
        head = seg[pos:a_end + xf].copy(); tail = seg[b_start:b_start + xf]
        head[-xf:] = head[-xf:] * np.linspace(1, 0, xf) + tail * np.linspace(0, 1, xf)
        outp.append(head); pos = b_start + xf
    outp.append(seg[pos:])
    seg = np.concatenate(outp)
    fade = int(0.015 * SR); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    pieces.append(seg)
    vel = cfg.get("velocidade", 1.0)
    gap = s.get("pausa_depois", cfg["pausa"]) if k < len(cfg["segmentos"]) - 1 else cfg["final"] * vel  # o silêncio final fica com 1 s depois de acelerar
    pieces.append(np.zeros(int(gap * SR), np.float32))
    log.append(dict(arquivo=f, de=round(st, 2), ate=round(en, 2), pausa_depois=gap))
    print(f"{k+1:02d} {f.split('/')[-1]:24s} {st:6.2f}–{en:6.2f}  pausa {gap}", flush=True)

y = np.concatenate(pieces)
dur_saida = len(y) / SR / cfg.get("velocidade", 1.0)
if cfg.get("velocidade", 1.0) != 1.0 and cfg.get("acelerar_com") == "rubberband3":
    # Rubber Band R3 ("finer", CLI rubberband 3.x: apt-get install rubberband-cli): no vídeo 09 foi o mais uniforme (40 ms entre
    # 1,0x e 1,25x), sem mudar o timbre (±0,6 dB) e sem buracos. O PSOLA criava ronco em 63 Hz (+6 dB), abafava o agudo e
    # abria buracos de 10 ms no começo de palavras ("respondeu pra ele"); o atempo cortava sílabas.
    import tempfile, wave as _wave
    with tempfile.TemporaryDirectory() as td:
        src, dst = f"{td}/in.wav", f"{td}/out.wav"
        with _wave.open(src, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["rubberband", "-3", "-q", "-T", str(cfg["velocidade"]), src, dst], check=True)
        y = load(dst)
    acelera = ""
elif cfg.get("velocidade", 1.0) != 1.0 and cfg.get("acelerar_com") == "psola":
    # PSOLA (Praat): tira ciclos inteiros da voz, de forma uniforme. O atempo acelera de forma irregular (trechos de 40 ms
    # entre 1,0x e 1,5x) e, no vídeo 09, isso soou como cortes em sílabas rápidas ("pra ele", "Roberto Carlos").
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(y.astype(np.float64), sampling_frequency=SR)
    y = call(snd, "Lengthen (overlap-add)", 75, 400, 1 / cfg["velocidade"]).values[0].astype(np.float32)
    acelera = ""
elif cfg.get("velocidade", 1.0) != 1.0:
    acelera = (f"atempo={cfg['velocidade']}," if cfg.get("acelerar_com") == "atempo" else
               f"rubberband=tempo={cfg['velocidade']}:pitchq=quality:window=short:formant=preserved,")
else:
    acelera = ""
pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-af", acelera + (f"volume={cfg['volume_fixo_db']}dB" if "volume_fixo_db" in cfg else "loudnorm=I=-16:TP=-1.5:LRA=11"), "-ar", str(SR), "-b:a", "192k", out], input=pcm, check=True)
json.dump(dict(duracao=round(dur_saida, 2), velocidade=cfg.get("velocidade", 1.0), segmentos=log), open(out + ".json", "w"), ensure_ascii=False, indent=1)
print("duração", round(dur_saida, 1), "s")
