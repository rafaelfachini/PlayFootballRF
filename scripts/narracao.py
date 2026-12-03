"""Musiala narration: shrink pauses to ~0.3 s (dynamic video), keep a few short dramatic beats,
and write the original->edited time map used by the edit plan.
usage: python3 scripts/narracao.py      -> audio/narracao_editada.wav + transcripts/timemap.json"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SRC, OUT = "audio/musiala.mp3", "audio/narracao_editada.wav"
GAP = 0.30          # target pause
LEAD, TAIL = 0.30, 1.0
# pauses kept a little longer (original start of the silence -> pause length)
KEEP = {310.5: 0.70,   # "...e fica sombrio."  (virada do vídeo)
        469.2: 0.50,   # "...com um menino doente no meio." -> "O talento continua ali"
        473.2: 0.60,   # "...mas o corpo deixa?"
        478.1: 0.45,   # pergunta do CTA -> "Responde sim ou não"
        495.0: 0.50}   # "Então é isso." -> "Fui."
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC],
                           capture_output=True, text=True).stdout)
r = subprocess.run(["ffmpeg", "-i", SRC, "-af", "silencedetect=noise=-38dB:d=0.32", "-f", "null", "-"], capture_output=True, text=True)
st = [float(l.split("silence_start:")[1]) for l in r.stderr.splitlines() if "silence_start:" in l]
en = [float(l.split("silence_end:")[1].split("|")[0]) for l in r.stderr.splitlines() if "silence_end:" in l]
sil = list(zip(st, en + [dur] * (len(st) - len(en))))
head = [b for a, b in sil if a < 4 and b - a > 1.0]   # skip clicks/breaths before the first long silence
speech_start, speech_end = (head[-1] if head else sil[0][1] if sil[0][0] < 0.05 else 0.0), sil[-1][0] if sil[-1][1] >= dur - 0.05 else dur
# keep segments (original a..b), with chosen gap after each
keep, cur = [], max(0, speech_start - LEAD)
for a, b in sil:
    if b <= speech_start + 0.01 or b >= speech_end - 0.01 and a >= speech_end - 0.01:
        continue
    want = next((v for k, v in KEEP.items() if abs(k - a) < 0.6), GAP)
    if b - a <= want: continue
    half = want / 2
    keep.append((cur, a + half)); cur = b - half
keep.append((cur, min(dur, speech_end + TAIL)))
segs, t = [], 0.0
for a, b in keep:
    segs.append({"orig": [round(a, 3), round(b, 3)], "edit": [round(t, 3), round(t + b - a, 3)]}); t += b - a
json.dump({"source": SRC, "segments": segs, "orig_dur": round(dur, 3), "edit_dur": round(t, 3)},
          open("transcripts/timemap.json", "w"), indent=1)
filt = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012:.3f}:d=0.012[s{i}];" for i, (a, b) in enumerate(keep))
filt += "".join(f"[s{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", filt, "-map", "[out]", "-ar", "48000", "-ac", "1", OUT], check=True)
print(f"original {dur:.1f}s -> editado {t:.1f}s ({len(keep)} trechos)")

def to_edit(x, segs=segs):
    """Map an original time to the edited timeline (times inside a removed pause snap to the cut)."""
    for s in segs:
        if x < s["orig"][0]: return s["edit"][0]
        if x <= s["orig"][1]: return s["edit"][0] + x - s["orig"][0]
    return segs[-1]["edit"][1]
