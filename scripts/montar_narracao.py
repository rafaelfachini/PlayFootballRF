"""Monta a narração a partir das versões escolhidas, com as pausas do padrão do canal (CLAUDE.md, seção Áudio).

uso: python3 scripts/montar_narracao.py <config.json> <saida.mp3>

config.json:
{
  "takes": ["audio/takes/t01_v2.mp3", ...],          # na ordem do roteiro
  "pausa": 0.3,                                       # pausa normal entre frases (s)
  "entre_trechos": 0.6,                               # entre blocos
  "final": 1.0,                                       # silêncio depois da última fala
  "ancoras": [{"take": 3, "depois_de": "ele nao copiou", "pausa": 1.8}, ...]   # pausas longas (take começa em 1)
}

Silêncios (RMS abaixo de -42 dBFS por 0,25 s ou mais) viram a pausa padrão; o silêncio logo depois de uma âncora
(localizada pelo Whisper com tempo por palavra) vira a pausa pedida. Grava também <saida>.json com as âncoras
encontradas e a duração final.
"""
import sys, json, re, subprocess, unicodedata
import numpy as np
from faster_whisper import WhisperModel

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
SR = 44100


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def silences(a, thr_db=-42, min_len=0.25, hop=0.01):
    h = int(SR * hop); n = len(a) // h
    rms = np.sqrt(np.mean(a[: n * h].reshape(n, h) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < thr_db
    out, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) * hop >= min_len: out.append([i * hop, j * hop])
            i = j
        else: i += 1
    return out


wm = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
pieces, report = [], []
for ti, path in enumerate(cfg["takes"], 1):
    a = load(path)
    sil = silences(a)
    # corta silêncio do começo e do fim do take
    start = sil[0][1] - 0.05 if sil and sil[0][0] <= 0.01 else 0.0
    end = sil[-1][0] + 0.05 if sil and sil[-1][1] >= len(a) / SR - 0.02 else len(a) / SR
    inner = [s for s in sil if s[0] > start + 0.05 and s[1] < end - 0.05]
    target = {id(s): cfg["pausa"] for s in inner}
    anchors = [x for x in cfg.get("ancoras", []) if x["take"] == ti]
    gap_after = cfg["entre_trechos"]
    if anchors:
        words = []
        a16 = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                             capture_output=True).stdout
        segs, _ = wm.transcribe(np.frombuffer(a16, np.int16).astype(np.float32) / 32768, language="pt", word_timestamps=True)
        for s in segs:
            for w in s.words:
                for tok in norm(w.word): words.append((tok, w.end))
        toks = [w for w, _ in words]
        for x in anchors:
            key = norm(x["depois_de"]); found = None
            for i in range(len(toks) - len(key) + 1):
                if toks[i:i + len(key)] == key: found = words[i + len(key) - 1][1]
            sel = None
            if found is not None:
                cands = [s for s in inner if s[1] >= found - 0.1 and s[0] <= found + 0.8]
                sel = cands[0] if cands else None
            if sel: target[id(sel)] = x["pausa"]
            elif found is not None and found >= end - 0.8:  # âncora no fim do take: a pausa vai entre os trechos
                gap_after = max(gap_after, x["pausa"]); sel = [round(end, 2), "entre trechos"]
            report.append(dict(take=ti, ancora=x["depois_de"], fim_palavra=found,
                               silencio=None if not sel else [sel[0] if isinstance(sel[0], str) else round(sel[0], 2), sel[1] if isinstance(sel[1], str) else round(sel[1], 2)], pausa=x["pausa"] if sel else None))
            print("âncora", ti, x["depois_de"], found, sel, flush=True)
    # remonta o take com as pausas novas (mantém 0,1 s de respiro em cada ponta do silêncio original)
    pos = start; seg = []
    for s in inner:
        seg.append(a[int(pos * SR): int((s[0] + 0.1) * SR)])
        want = target[id(s)] - 0.2
        if want > 0 and (s[1] - s[0] - 0.2 > want or target[id(s)] > cfg["pausa"]):
            seg.append(np.zeros(int(want * SR), np.float32))  # encurta (ou alonga, nas âncoras)
        else:
            seg.append(a[int((s[0] + 0.1) * SR): int((s[1] - 0.1) * SR)])
        pos = s[1] - 0.1
    seg.append(a[int(pos * SR): int(end * SR)])
    pieces.append(np.concatenate(seg))
    if ti < len(cfg["takes"]):
        pieces.append(np.zeros(int(gap_after * SR), np.float32))
pieces.append(np.zeros(int(cfg["final"] * SR), np.float32))
y = np.concatenate(pieces)
pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-b:a", "192k", out], input=pcm, check=True)
json.dump(dict(duracao=round(len(y) / SR, 2), ancoras=report), open(out + ".json", "w"), ensure_ascii=False, indent=1)
print("duração", round(len(y) / SR, 1), "s")
