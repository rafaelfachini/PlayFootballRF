"""Transcrição por palavra da narração montada (Whisper). uso: python3 scripts/transcribe_final.py <modelo> <audio> <saida.json> ["prompt com nomes"]"""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
model, wav, out_path = sys.argv[1:4]
prompt = sys.argv[4] if len(sys.argv) > 4 else None
m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=4)
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                                 capture_output=True).stdout, np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(a, language="pt", word_timestamps=True, vad_filter=False,
                          condition_on_previous_text=False, initial_prompt=prompt)
out = []
for s in segs:
    out.append({"start": s.start, "end": s.end, "text": s.text,
                "words": [{"w": w.word, "s": w.start, "e": w.end, "p": round(w.probability, 3)} for w in s.words]})
    print(f"{s.start:7.2f}-{s.end:7.2f}", s.text, flush=True)
json.dump(out, open(out_path, "w"), ensure_ascii=False, indent=1)
