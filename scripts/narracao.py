"""Musiala narration: shrink pauses to ~0.3 s (dynamic video), keep a few short dramatic beats,
and write the original->edited time map used by the edit plan.
usage: python3 scripts/narracao.py      -> audio/narracao_editada.wav + transcripts/timemap.json"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SRC, OUT = "audio/musiala.mp3", "audio/narracao_editada.wav"
GAP = 0.30          # target pause (dynamic video)
LEAD, TAIL = 0.30, 1.0
# longer pauses (original start of the silence -> pause length). Tension/doubt beats double as mid-roll ad breaks
# (the video must run >= 8:00); if the recorded silence is shorter, digital silence is added.
KEEP = {30.8: 1.5,    # "...o que vai acontecer com ele."            (dúvida)
        90.74: 1.5,   # "...voltar um ano e meio no tempo."         (tensão)
        157.1: 1.8,   # "...Seis meses fora."                       (tensão)  [anúncio]
        168.6: 1.8,   # "O lado dele nunca confirmou."              (dúvida)
        196.09: 2.0,  # "...Duas quedas em quatro dias na frente de todo mundo." (tensão) [anúncio]
        239.8: 1.5,   # "Veio mais uma crise."                      (tensão)
        264.68: 2.0,  # "...só se controla com remédio."            (tensão)  [anúncio]
        305.54: 1.5,  # "...fora até 2027."                         (tensão)
        310.53: 2.5,  # "É aqui que o caso deixa de ser médico e fica sombrio." (virada) [anúncio]
        377.13: 2.0,  # "Saiu de lá com outra lesão."               (tensão)  [anúncio]
        427.29: 1.5,  # "...tinha que ser tratado a portas fechadas." (tensão)
        469.2: 1.2,   # "...com um menino doente no meio."
        473.24: 2.0,  # "O talento continua ali, mas o corpo deixa?" (dúvida)  [anúncio]
        478.27: 1.2,  # "...ainda pode voltar a jogar futebol como antes?" (pergunta do CTA)
        495.0: 0.5}   # "Então é isso." -> "Fui."
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC],
                           capture_output=True, text=True).stdout)
r = subprocess.run(["ffmpeg", "-i", SRC, "-af", "silencedetect=noise=-38dB:d=0.32", "-f", "null", "-"], capture_output=True, text=True)
st = [float(l.split("silence_start:")[1]) for l in r.stderr.splitlines() if "silence_start:" in l]
en = [float(l.split("silence_end:")[1].split("|")[0]) for l in r.stderr.splitlines() if "silence_end:" in l]
sil = list(zip(st, en + [dur] * (len(st) - len(en))))
head = [b for a, b in sil if a < 4 and b - a > 1.0]   # skip clicks/breaths before the first long silence
speech_start, speech_end = (head[-1] if head else sil[0][1] if sil[0][0] < 0.05 else 0.0), sil[-1][0] if sil[-1][1] >= dur - 0.05 else dur
# keep segments (original a..b), with chosen gap after each
keep, cur = [], max(0, speech_start - LEAD)   # items: (a, b) audio from the source, or (None, d) silence of d s
for a, b in sil:
    if b <= speech_start + 0.01 or b >= speech_end - 0.01 and a >= speech_end - 0.01:
        continue
    want = next((v for k, v in KEEP.items() if abs(k - a) < 0.6), GAP)
    if b - a <= want and want == GAP: continue
    if b - a >= want:
        keep.append((cur, a + want / 2)); cur = b - want / 2
    else:                                    # recorded pause too short: keep it whole and add silence in the middle
        mid = (a + b) / 2
        keep.append((cur, mid)); keep.append((None, want - (b - a))); cur = mid
keep.append((cur, min(dur, speech_end + TAIL)))
segs, t = [], 0.0
for a, b in keep:
    d = b if a is None else b - a
    if a is not None: segs.append({"orig": [round(a, 3), round(b, 3)], "edit": [round(t, 3), round(t + d, 3)]})
    t += d
json.dump({"source": SRC, "segments": segs, "orig_dur": round(dur, 3), "edit_dur": round(t, 3)},
          open("transcripts/timemap.json", "w"), indent=1)
parts = []
for i, (a, b) in enumerate(keep):
    if a is None: parts.append(f"aevalsrc=0:d={b:.3f}:s=48000[s{i}];")
    else: parts.append(f"[0:a]aresample=48000,atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012:.3f}:d=0.012[s{i}];")
filt = "".join(parts) + "".join(f"[s{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", filt, "-map", "[out]", "-ar", "48000", "-ac", "1", OUT], check=True)
print(f"original {dur:.1f}s -> editado {t:.1f}s = {int(t//60)}:{t%60:04.1f} ({len(keep)} trechos)")

def to_edit(x, segs=segs):
    """Map an original time to the edited timeline (times inside a removed pause snap to the cut)."""
    for s in segs:
        if x < s["orig"][0]: return s["edit"][0]
        if x <= s["orig"][1]: return s["edit"][0] + x - s["orig"][0]
    return segs[-1]["edit"][1]
