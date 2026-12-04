"""Semelhança de cada versão da narração com a voz real do Rafa (complementa comparar_takes.py).

uso: python3 scripts/sim_voz_real.py <pasta_takes> <audio_voz_real> <resultado_comparar.json>

A voz real (de preferência só a voz, sem música: separar antes com demucs) é cortada em janelas de 6 s com fala.
Calcula a semelhança de locutor (ECAPA) de cada versão com a média da voz real e o F0 da voz real,
e grava sim_real e f0_real no JSON do comparar_takes.py.
"""
import sys, os, glob, json, subprocess
import numpy as np, torch, librosa
from speechbrain.inference.speaker import EncoderClassifier

takes_dir, real_path, res_json = sys.argv[1:4]


def load(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


enc = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb",
                                     savedir=os.path.expanduser("~/.cache/ecapa"), run_opts={"device": "cpu"})


def windows(a, w=16000 * 6, min_rms=0.02):
    out = []
    for i in range(0, len(a) - w, w):
        s = a[i:i + w]
        if np.sqrt(np.mean(s ** 2)) >= min_rms:  # só janelas com fala
            out.append(s)
    return out or [a]


def embed(a):
    with torch.no_grad():
        e = torch.stack([enc.encode_batch(torch.from_numpy(s).unsqueeze(0)).squeeze() for s in windows(a)]).mean(0)
    return (e / e.norm()).numpy()


real = load(real_path)
ref = embed(real)
f, _, _ = librosa.pyin(real[16000 * 20:16000 * 140], fmin=60, fmax=300, sr=16000, frame_length=1024)
f = f[~np.isnan(f)]
f0_real = (round(float(np.median(f)), 1), round(float(np.percentile(f, 90) - np.percentile(f, 10)), 1))
print("voz real: F0 mediana", f0_real[0], "faixa", f0_real[1])

res = json.load(open(res_json)) if os.path.exists(res_json) else {}
for p in sorted(glob.glob(os.path.join(takes_dir, "t*_v*.mp3"))):
    k = os.path.basename(p)[:-4]
    s = round(float(embed(load(p)) @ ref), 4)
    res.setdefault(k, {})["sim_real"] = s
    print(k, s, flush=True)
res["_voz_real"] = dict(arquivo=os.path.basename(real_path), f0_mediana=f0_real[0], f0_faixa=f0_real[1])
json.dump(res, open(res_json, "w"), ensure_ascii=False, indent=1)
