"""Compara as versões da narração geradas no ElevenLabs (REGRAS_VOZ.md, seção 2).

uso: python3 scripts/comparar_takes.py <pasta_takes> <texto_voz.md> <saida.json> [pasta_voz_real]

Para cada arquivo tNN_vK.mp3 calcula:
- semelhança de locutor (ECAPA do speechbrain): com a média dos áudios da voz real, se houver; senão, com a média
  de todas as outras versões (a voz "diferente" aparece como a mais distante);
- tom médio (F0, mediana e faixa) com librosa.pyin;
- transcrição com Whisper e taxa de acerto em relação ao texto enviado ao ElevenLabs.
"""
import sys, os, re, json, glob, subprocess, difflib, unicodedata
import numpy as np

takes_dir, text_md, out_json = sys.argv[1:4]
real_dir = sys.argv[4] if len(sys.argv) > 4 else None


def load(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", t)


# texto esperado por trecho
expected, cur = {}, None
for line in open(text_md, encoding="utf-8"):
    m = re.match(r"## Trecho (\d+)", line)
    if m:
        cur = int(m.group(1)); expected[cur] = ""; continue
    if cur and not line.startswith("#"):
        expected[cur] += line

files = sorted(glob.glob(os.path.join(takes_dir, "t*_v*.mp3")))
audio = {os.path.basename(f)[:-4]: load(f) for f in files}

# --- semelhança de locutor
import torch
from speechbrain.inference.speaker import EncoderClassifier
enc = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb",
                                     savedir=os.path.expanduser("~/.cache/ecapa"), run_opts={"device": "cpu"})


def embed(a):
    # média de janelas de 6 s para estabilizar
    w = 16000 * 6; segs = [a[i:i + w] for i in range(0, max(len(a) - w, 1), w)] or [a]
    with torch.no_grad():
        e = torch.stack([enc.encode_batch(torch.from_numpy(s).unsqueeze(0)).squeeze() for s in segs]).mean(0)
    return (e / e.norm()).numpy()


emb = {k: embed(a) for k, a in audio.items()}
ref = None
if real_dir:
    reals = [load(f) for f in sorted(glob.glob(os.path.join(real_dir, "*"))) if f.lower().endswith((".mp3", ".wav", ".m4a", ".mp4"))]
    if reals:
        r = np.mean([embed(a) for a in reals], 0); ref = r / np.linalg.norm(r)

# --- F0
import librosa


def f0(a):
    y = a[: 16000 * 40]
    f, v, _ = librosa.pyin(y, fmin=60, fmax=300, sr=16000, frame_length=1024)
    f = f[~np.isnan(f)]
    return float(np.median(f)), float(np.percentile(f, 90) - np.percentile(f, 10))


# --- Whisper
from faster_whisper import WhisperModel
wm = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8", cpu_threads=4)

res = {}
for k, a in audio.items():
    n = int(k[1:3])
    others = [emb[j] for j in emb if j != k]
    c = np.mean(others, 0); c /= np.linalg.norm(c)
    segs, _ = wm.transcribe(a, language="pt", vad_filter=False)
    txt = " ".join(s.text.strip() for s in segs)
    sm = difflib.SequenceMatcher(None, norm(expected.get(n, "")), norm(txt))
    missing = [" ".join(norm(expected[n])[i1:i2]) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag in ("delete", "replace")]
    med, rng = f0(a)
    res[k] = dict(trecho=n, dur=round(len(a) / 16000, 2),
                  sim_outras=round(float(emb[k] @ c), 4),
                  sim_real=None if ref is None else round(float(emb[k] @ ref), 4),
                  f0_mediana=round(med, 1), f0_faixa=round(rng, 1),
                  acerto_texto=round(sm.ratio(), 4), diferencas=missing[:15], transcricao=txt)
    print(k, res[k]["sim_outras"], res[k]["sim_real"], res[k]["f0_mediana"], res[k]["acerto_texto"], flush=True)

json.dump(res, open(out_json, "w"), ensure_ascii=False, indent=1)
