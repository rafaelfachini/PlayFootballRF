"""Monta a narração a partir de trechos de vários áudios (partes e correções), com as pausas do padrão do canal.

uso: python3 scripts/montar_edicao.py <config.json> <saida.mp3>

config.json:
{
  "pausa": 0.3,                      # silêncios internos maiores que isso viram 0,3 s
  "final": 1.0,                      # silêncio depois da última fala
  "velocidade": 1.025,               # opcional, NÃO USAR na voz: o time-stretch deixou a voz robótica (ver CLAUDE.md); para acelerar, encurte as pausas
  "metodo_velocidade": "atempo",     # só com "velocidade" pedida pelo Rafa: "atempo" (WSOLA do ffmpeg) ou "rubberband" (padrão antigo)
  "segmentos": [
    {"arquivo": "audio/rafa_v2/parte_01.mp3", "de": 0, "ate": 34.04, "pausa_depois": 0.3},
    {"arquivo": "audio/correcao.mp3", "de": 0, "ate": 5.9, "ganho_db": 2.0},   # ganho_db opcional: iguala o volume de um
    ...                                                                          # áudio de correção gerado mais baixo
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
    seg = a[int(st * SR): int(en * SR)].copy()
    # encurta silêncios internos para a pausa padrão: mantém o começo e o fim do próprio silêncio (respiro e ambiente
    # originais) e junta os dois com crossfade, sem inserir silêncio digital (evita estalos)
    inner = silences(seg, min_len=0.2)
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
    if s.get("ganho_db"): seg *= 10 ** (s["ganho_db"] / 20)
    pieces.append(seg)
    vel = cfg.get("velocidade", 1.0)
    gap = s.get("pausa_depois", cfg["pausa"]) if k < len(cfg["segmentos"]) - 1 else cfg["final"] * vel  # o silêncio final fica com 1 s depois de acelerar
    pieces.append(np.zeros(int(gap * SR), np.float32))
    log.append(dict(arquivo=f, de=round(st, 2), ate=round(en, 2), pausa_depois=gap))
    print(f"{k+1:02d} {f.split('/')[-1]:24s} {st:6.2f}–{en:6.2f}  pausa {gap}", flush=True)

y = np.concatenate(pieces)
pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()
vel = cfg.get("velocidade", 1.0)
tempo = ""
if vel != 1.0:
    tempo = (f"atempo={vel}," if cfg.get("metodo_velocidade") == "atempo"
             else f"rubberband=tempo={vel}:pitchq=quality:window=short:formant=preserved,")
# volume em duas passadas, com ganho fixo: o loudnorm dinâmico (uma passada) aumentava o volume em até +3 dB logo depois de
# pausas longas e ia baixando em 1–2 s (o Rafa ouviu o som "diferente, voltando aos poucos ao normal" no vídeo do Raphinha).
# 1) mede o loudness; 2) aplica um ganho único até -16 LUFS e um limitador rápido só nos picos (-1,5 dB), sem bombear nas pausas.
inp = ["ffmpeg", "-hide_banner", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-"]
r = subprocess.run(inp + ["-af", tempo + "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   input=pcm, capture_output=True, check=True)
txt = r.stderr.decode(); m = json.loads(txt[txt.rindex("{"): txt.rindex("}") + 1])
ganho = -16 - float(m["input_i"])
subprocess.run(inp + ["-af", tempo + f"volume={ganho:.2f}dB,alimiter=limit=0.84:attack=1:release=40:level=false",
                      "-ar", str(SR), "-b:a", "192k", out], input=pcm, capture_output=True, check=True)
print(f"volume: entrada {m['input_i']} LUFS (pico {m['input_tp']} dBTP), ganho fixo {ganho:+.2f} dB e limitador a -1,5 dB")
json.dump(dict(duracao=round(len(y) / SR / cfg.get("velocidade", 1.0), 2), velocidade=cfg.get("velocidade", 1.0), segmentos=log), open(out + ".json", "w"), ensure_ascii=False, indent=1)
print("duração", round(len(y) / SR / cfg.get("velocidade", 1.0), 1), "s")
