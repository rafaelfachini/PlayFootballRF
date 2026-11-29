"""Assemble the full video from audio parts + EDL + cards + photos + clips.
usage: python3 scripts/assemble.py [--preview]   (preview = 960x540 fast encode)
Missing YouTube clips become labelled placeholders so the timing can be reviewed."""
import json, os, subprocess, sys, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
spec = importlib.util.spec_from_file_location("edl", "scripts/edl.py"); edl = importlib.util.module_from_spec(spec); spec.loader.exec_module(edl)
PREVIEW = "--preview" in sys.argv
Wd, Hd = (960, 540) if PREVIEW else (1920, 1080)
FPS = 30
FONT = "mg/fonts/BebasNeue-Regular.ttf"
PARTS = "ABCDEFG"
B = "build/asm"; os.makedirs(f"{B}/shots", exist_ok=True)
def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: raise SystemExit(" ".join(a)[:300] + "\n" + r.stderr[-1500:])
    return r.stdout
def dur_of(f): return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f))

# ---------- 1. narration: trim part edges and shrink every internal pause ----------
KEEP_PAUSE = 0.28      # seconds of silence kept where a longer pause was
keep, off, acc = {}, {}, 0.0
for p in PARTS:
    segs = json.load(open(f"transcripts/parte_{p}.json"))
    words = [w for s in segs for w in s["words"]]
    a = max(0.0, words[0]["s"] - 0.20); e = min(dur_of(f"audio/parte_{p}.wav"), words[-1]["e"] + 0.40)
    r = subprocess.run(["ffmpeg", "-i", f"audio/parte_{p}.wav", "-af", "silencedetect=noise=-38dB:d=0.40", "-f", "null", "-"], capture_output=True, text=True)
    st = [float(l.split("silence_start:")[1]) for l in r.stderr.splitlines() if "silence_start:" in l]
    en = [float(l.split("silence_end:")[1].split("|")[0]) for l in r.stderr.splitlines() if "silence_end:" in l]
    cuts = []
    for s0, s1 in zip(st, en):
        s0, s1 = max(s0, a), min(s1, e)
        if s1 - s0 > KEEP_PAUSE + 0.05: cuts.append((s0 + KEEP_PAUSE / 2, s1 - KEEP_PAUSE / 2))
    ks, cur = [], a
    for c0, c1 in cuts:
        if c0 > cur: ks.append((cur, c0))
        cur = max(cur, c1)
    if e > cur: ks.append((cur, e))
    keep[p] = ks; off[p] = acc; acc += sum(k1 - k0 for k0, k1 in ks)
TOTAL = acc
def G(p, t):
    g = off[p]
    for k0, k1 in keep[p]:
        if t <= k0: break
        g += min(t, k1) - k0
    return g
nar = f"{B}/narration.wav"
ins, fl = [], []
for i, p in enumerate(PARTS):
    sel = "+".join(f"between(t,{k0:.3f},{k1:.3f})" for k0, k1 in keep[p])
    ins += ["-i", f"audio/parte_{p}.wav"]
    fl.append(f"[{i}:a]aselect='{sel}',asetpts=N/SR/TB,aresample=48000,aformat=channel_layouts=stereo[a{i}]")
fl.append("".join(f"[a{i}]" for i in range(len(PARTS))) + f"concat=n={len(PARTS)}:v=0:a=1[out]")
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[out]", nar)
print(f"narration {TOTAL:.2f}s (real {dur_of(nar):.2f}s)", {p: round(off[p], 2) for p in PARTS})

# ---------- 2. shot list in global time ----------
cards = {c["id"]: c for c in json.load(open("mg/cards_list.json"))}
shots = []
for p in PARTS:
    for (t, kind, ref, src, desc, opt) in edl.S[p]:
        if kind == "mg": t = cards[ref]["start"]
        shots.append(dict(part=p, t=G(p, t), kind=kind, ref=ref, src=src, desc=desc, opt=dict(opt)))
shots.sort(key=lambda s: s["t"]); shots[0]["t"] = 0.0
for i, s in enumerate(shots):
    s["end"] = shots[i + 1]["t"] if i + 1 < len(shots) else TOTAL
shots = [s for s in shots if s["end"] - s["t"] > 0.05]
# dynamic pacing: split long clip shots into two cuts from different moments of the same clip
MAXCLIP = 5.5
out_shots = []
for s in shots:
    d = s["end"] - s["t"]
    if s["kind"] == "yt" and d > MAXCLIP and not s["opt"].get("fifa"):
        cut, _, ss = s["ref"].partition("@"); ss = float(ss or 0)
        cd = dur_of(f"footage/cuts/{cut}.mp4") if os.path.exists(f"footage/cuts/{cut}.mp4") else 0
        sp = 1.0 / s["opt"].get("slow", 1.0)
        h = d / 2; ss2 = ss + h * sp + 3
        if ss2 + h * sp > cd - 0.5: ss2 = max(0.0, ss - h * sp - 2)
        out_shots.append(dict(s, end=s["t"] + h))
        out_shots.append(dict(s, t=s["t"] + h, ref=f"{cut}@{ss2:.1f}"))
    else:
        out_shots.append(s)
shots = out_shots
for s in shots: s["dur"] = round(s["end"] - s["t"], 3)

# ---------- 3. render shots ----------
scale = f"scale={Wd}:{Hd}:force_original_aspect_ratio=increase,crop={Wd}:{Hd},setsar=1,fps={FPS}"
enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "medium", "-crf", "28" if PREVIEW else "18", "-pix_fmt", "yuv420p", "-an"]
def esc(s): return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")
fs = Hd / 1080

_cd = {}
def cropdet(clip, ss):
    if clip in _cd: return _cd[clip]
    r = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{ss:.2f}", "-i", clip, "-t", "4", "-vf", "cropdetect=24:2:0", "-f", "null", "-"], capture_output=True, text=True)
    c = [l.split("crop=")[-1].strip() for l in r.stderr.splitlines() if "crop=" in l]
    res = None
    if c:
        w, h, x, y = map(int, c[-1].split(":"))
        W0, H0 = probe_wh(clip, None)
        if w > 0 and h > 0 and (w < W0 - 16 or h < H0 - 16): res = f"crop={w}:{h}:{x}:{y}"
    _cd[clip] = res; return res
def probe_wh(clip, crop):
    if crop:
        w, h = crop[5:].split(":")[:2]; return int(w), int(h)
    w, h = sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", clip).strip().split(",")[:2]
    return int(w), int(h)
def add_label(path, text):
    tmp = path.replace(".mp4", "_l.mp4")
    sh("ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
       f"drawbox=x=iw*0.62:y=ih*0.08:w=iw*0.32:h=ih*0.13:color=0xf6f2ea@0.95:t=fill,"
       f"drawtext=fontfile={FONT}:text='{esc(text)}':x=w*0.78-tw/2:y=h*0.145-th/2:fontsize={int(90*fs)}:fontcolor=0x0a0908", *enc, tmp)
    os.replace(tmp, path)
stats = {"yt": 0.0, "yt_missing": 0.0, "img": 0.0, "mg": 0.0}
for i, s in enumerate(shots):
    out = f"{B}/shots/{i:03d}.mp4"; d = s["dur"]
    if s["kind"] == "mg":
        stats["mg"] += d
        sh("ffmpeg", "-y", "-v", "error", "-i", f"build/cards/{s['ref']}.mp4", "-vf", f"{scale},tpad=stop_mode=clone:stop_duration=5", "-t", f"{d:.3f}", *enc, out)
    elif s["kind"] == "img":
        stats["img"] += d
        n = int(round(d * FPS)) + 1; zin = i % 2 == 0
        z = f"'1+0.10*on/{n}'" if zin else f"'1.10-0.10*on/{n}'"
        sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", f"images/{s['ref']}",
           "-vf", f"scale={Wd*2}:{Hd*2}:force_original_aspect_ratio=increase,crop={Wd*2}:{Hd*2},zoompan=z={z}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={Wd}x{Hd}:fps={FPS},setsar=1",
           *(["-vf"] if False else []), "-frames:v", str(int(round(d * FPS))), *enc, out)
        if s["opt"].get("label"): add_label(out, s["opt"]["label"])
    else:
        cut, _, ss = s["ref"].partition("@"); ss = float(ss or 0)
        clip = f"footage/cuts/{cut}.mp4"
        o = s["opt"]
        if os.path.exists(clip):
            stats["yt"] += d
            vf = []
            if o.get("slow"): vf.append(f"setpts=PTS/{o['slow']}")
            crop = cropdet(clip, ss)
            if crop: vf.append(crop)
            if o.get("zoom"): z = o["zoom"]; vf.append(f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:0")
            w, h = probe_wh(clip, crop)
            if w / h < 1.6:   # vertical / square source: blurred fill behind the fitted picture
                vf.append(f"split[a][b];[a]scale={Wd}:{Hd}:force_original_aspect_ratio=increase,crop={Wd}:{Hd},boxblur=30:3,eq=brightness=-0.12[bg];"
                          f"[b]scale=-2:{Hd}[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1,fps={FPS}")
            else:
                vf.append(scale)
            if o.get("fifa"):
                vf.append(f"drawbox=x=0:y=ih-{int(70*fs)}:w=iw:h={int(70*fs)}:color=0x0a0908@0.75:t=fill,"
                          f"drawtext=fontfile={FONT}:text='IMAGENS\\: FIFA':x={int(40*fs)}:y=h-{int(54*fs)}:fontsize={int(40*fs)}:fontcolor=0xf6f2ea")
            sh("ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", f"{ss:.2f}", "-i", clip, "-filter_complex", ",".join(vf), "-t", f"{d:.3f}", *enc, out)
        else:
            stats["yt_missing"] += d
            t1 = esc(f"CLIPE {s['ref']}"); t2 = esc(s["desc"].upper()); t3 = esc("fonte: " + (s["src"] or "busca nova"))
            vf = (f"scale={Wd}:{Hd},drawtext=fontfile={FONT}:text='{t1}':x=(w-tw)/2:y=h*0.36:fontsize={int(46*fs)}:fontcolor=0xd9cfc2,"
                  f"drawtext=fontfile={FONT}:text='{t2}':x=(w-tw)/2:y=h*0.45:fontsize={int(64*fs)}:fontcolor=0xf6f2ea,"
                  f"drawtext=fontfile={FONT}:text='{t3}':x=(w-tw)/2:y=h*0.56:fontsize={int(36*fs)}:fontcolor=0x8a5a3a")
            sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-i", "build/placeholder_bg_0.00.png", "-vf", vf, "-t", f"{d:.3f}", *enc, out)
    print(f"{i:03d} {s['part']} {s['t']:7.2f} {d:5.2f} {s['kind']:3s} {s['ref']}", flush=True)

# ---------- 4. concat + overlays + audio ----------
with open(f"{B}/list.txt", "w") as f:
    for i in range(len(shots)): f.write(f"file 'shots/{i:03d}.mp4'\n")
sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{B}/list.txt", "-c", "copy", f"{B}/video_base.mp4")
ov = [c for c in cards.values() if c.get("alpha")]
ins, fl, last = ["-i", f"{B}/video_base.mp4"], [], "0:v"
for k, c in enumerate(ov):
    t0 = G(c["part"], c["start"]); t1 = min(t0 + c["dur"], G(c["part"], c["start"] + c["dur"]) + 0.6)
    ins += ["-itsoffset", f"{t0:.3f}", "-i", f"build/cards/{c['id']}.mov"]
    fl.append(f"[{k+1}:v]scale={Wd}:{Hd}[o{k}];[{last}][o{k}]overlay=eof_action=pass:enable='between(t,{t0:.3f},{t1:.3f})'[v{k}]"); last = f"v{k}"
ins += ["-i", nar]
import glob
music = sorted(glob.glob("audio/musica/*.mp3") + glob.glob("audio/musica/*.wav") + glob.glob("audio/musica/*.m4a"))
na = len(ov) + 1
if music:
    order = ["audio/musica/beat_your_competition.mp3", "audio/musica/great_pig_in_the_sty.mp3", "audio/musica/duty_calls.mp3"]
    order = [m for m in order if os.path.exists(m)] or music
    seq, tot = [], 0.0
    while tot < TOTAL + 5:
        for m in order:
            seq.append(m); tot += dur_of(m) - 3
            if tot >= TOTAL + 5: break
    bed = f"{B}/music_bed.wav"
    mi = sum([["-i", m] for m in seq], [])
    chain, prev = [], "0:a"
    for j in range(1, len(seq)):
        chain.append(f"[{prev}][{j}:a]acrossfade=d=3:c1=tri:c2=tri[x{j}]"); prev = f"x{j}"
    chain.append(f"[{prev}]atrim=0:{TOTAL:.3f},afade=t=in:d=0.5,afade=t=out:st={TOTAL-3:.2f}:d=3,aresample=48000[bed]")
    sh("ffmpeg", "-y", "-v", "error", *mi, "-filter_complex", ";".join(chain), "-map", "[bed]", bed)
    ins += ["-i", bed]
    fl.append(f"[{na+1}:a]volume=0.30[mus];[{na}:a]asplit[n1][n2];"
              f"[mus][n1]sidechaincompress=threshold=0.025:ratio=6:attack=15:release=350[duck];"
              f"[n2][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11[aout]")
else:
    fl.append(f"[{na}:a]loudnorm=I=-14:TP=-1.0:LRA=11[aout]")
out = "deliverables/estadios_copa2022_preview.mp4" if PREVIEW else "deliverables/estadios_copa2022.mp4"
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", f"[{last}]", "-map", "[aout]",
   "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "medium", "-crf", "26" if PREVIEW else "18", "-pix_fmt", "yuv420p",
   "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out)
tot = sum(stats.values())
print("OUT", out, f"{TOTAL:.1f}s")
print({k: f"{v:.1f}s ({100*v/tot:.0f}%)" for k, v in stats.items()})
json.dump(shots, open(f"{B}/shots.json", "w"), ensure_ascii=False, indent=1)
