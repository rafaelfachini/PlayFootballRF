"""Download only the listed YouTube cuts (with padding) on a home connection, WITHOUT re-encoding.
    python3 -m pip install -U yt-dlp      (ffmpeg must be on PATH)
    python3 scripts/baixar_cortes.py
Reads deliverables/lista_cortes_youtube.md, writes footage/cuts/NN_k.mp4 (<=1080p) and footage/cuts/manifest.json.

Lessons from the Mundial video (Dec 2026), run on a 1.8 GHz dual-core Mac:
- --force-keyframes-at-cuts and the old CRF recompress loop re-encode every cut: 1.5-3 days on a slow Mac.
  Now the cut is a stream copy (minutes). The copy starts on the keyframe before the asked time, so a cut can
  begin a few seconds early: always read the in/out times from the downloaded file itself (PAD covers it).
- GitHub refuses files over 100 MB: a cut over 95 MB is split, still without re-encoding, into
  NN_k.mp4, NN_k_2.mp4, ... ; manifest.json lists each part with its start offset inside the cut.
- The static ffmpeg used on macOS does not see the system certificates ("certificate verify failed",
  ffmpeg exit 251): the script exports them from the keychain and passes -ca_file. If ffmpeg still cannot
  open YouTube, plan B downloads the whole video with yt-dlp's own downloader and cuts it locally.
- "No supported JavaScript runtime" from yt-dlp is only a warning; deno is optional.
- To stop: Ctrl+C (or close Terminal with Terminate). Run again later: finished cuts are skipped and
  the unfinished baixando_* file is started over."""
import os, re, json, math, glob, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PAD = 4
MAX_MB, ALVO_MB = 95, 90
DIR = "footage/cuts"
FORMATO = "bv*[height<=1080][vcodec^=avc1]+ba[ext=m4a]/bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]"
os.makedirs(DIR, exist_ok=True)

def sec(s):
    p = [int(x) for x in s.split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]

def duracao(f):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", f], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0

def mb(f):
    return os.path.getsize(f) / 2**20

def ffmpeg_abre_youtube(extra):
    try:
        return subprocess.run(["ffmpeg", "-v", "error", *extra, "-i", "https://www.youtube.com/favicon.ico", "-f", "null", "-"],
                              capture_output=True, timeout=60).returncode == 0
    except subprocess.TimeoutExpired:
        return False

def certificados():
    """Extra ffmpeg input args so it can verify TLS, or None if ffmpeg cannot open YouTube at all."""
    if ffmpeg_abre_youtube([]):
        return []
    ca = os.path.join(DIR, ".certificados.pem")
    if sys.platform == "darwin":
        pem = subprocess.run(["security", "find-certificate", "-a", "-p",
                              "/System/Library/Keychains/SystemRootCertificates.keychain"], capture_output=True, text=True).stdout
        if "BEGIN CERTIFICATE" in pem:
            open(ca, "w").write(pem)
    if not os.path.exists(ca) and os.path.exists("/etc/ssl/cert.pem"):
        shutil.copy("/etc/ssl/cert.pem", ca)
    if os.path.exists(ca) and ffmpeg_abre_youtube(["-ca_file", ca]):
        return ["-ca_file", ca]
    return None

def baixa_trecho(it, tmp, ca):
    cmd = ["yt-dlp", "-f", FORMATO, "--merge-output-format", "mp4",
           "--download-sections", f"*{it['start']}-{it['end']}", "-o", tmp]       # no --force-keyframes-at-cuts: copy only
    if ca:
        cmd += ["--downloader-args", f"ffmpeg_i:-ca_file '{ca[1]}'"]
    return subprocess.run(cmd + [f"https://www.youtube.com/watch?v={it['id']}"]).returncode == 0 and os.path.exists(tmp)

def baixa_inteiro_e_corta(it, tmp):
    inteiro = os.path.join(DIR, f"baixando_inteiro_{it['id']}.mp4")
    if not os.path.exists(inteiro):
        parcial = os.path.join(DIR, f"baixando_parcial_{it['id']}.mp4")
        r = subprocess.run(["yt-dlp", "--downloader", "native", "-f", FORMATO, "--merge-output-format", "mp4", "-o", parcial,
                            f"https://www.youtube.com/watch?v={it['id']}"])
        if r.returncode or not os.path.exists(parcial):
            return False
        os.replace(parcial, inteiro)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(it["start"]), "-to", str(it["end"]), "-i", inteiro,
                        "-c", "copy", "-avoid_negative_ts", "make_zero", "-movflags", "+faststart", tmp])
    return r.returncode == 0 and os.path.exists(tmp)

def partes_de(out):
    base = out[:-4]
    extra = sorted(glob.glob(base + "_[0-9]*.mp4"), key=lambda f: int(f[len(base) + 1:-4]))
    return [out] + extra

def divide(out):
    """Split a cut over MAX_MB into parts by stream copy (the splits land on keyframes). Returns the part files."""
    if mb(out) <= MAX_MB:
        return [out]
    dur, base = duracao(out), out[:-4]
    for fator in (1.0, 0.85, 0.7, 0.55):
        n = math.ceil(mb(out) / (ALVO_MB * fator))
        for f in glob.glob(base + "_seg*.mp4"):
            os.remove(f)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-map", "0", "-c", "copy", "-f", "segment",
                        "-segment_time", f"{dur / n:.3f}", "-segment_start_number", "1", "-reset_timestamps", "1",
                        base + "_seg%d.mp4"], check=True)
        segs = sorted(glob.glob(base + "_seg*.mp4"), key=lambda f: int(f[len(base) + 4:-4]))
        if len(segs) > 1 and all(mb(f) <= MAX_MB for f in segs):
            for i, f in enumerate(segs[1:], 2):        # parts 2..n first, part 1 last (it replaces the whole cut)
                os.replace(f, f"{base}_{i}.mp4")
            os.replace(segs[0], out)
            print("dividido", out, "em", len(segs), "partes", flush=True)
            return partes_de(out)
    for f in glob.glob(base + "_seg*.mp4"):
        os.remove(f)
    raise SystemExit(f"não consegui dividir {out} em partes de até {MAX_MB} MB")

items = []
for line in open("deliverables/lista_cortes_youtube.md", encoding="utf-8"):
    m = re.match(r"(\d+)\. https://youtu\.be/([\w-]+)\S* — (.+?) — (.+)$", line.strip())
    if not m: continue
    n, vid, cuts, desc = m.groups()
    for k, (a, b) in enumerate(re.findall(r"(\d+:\d+)–(\d+:\d+)", cuts), 1):
        items.append(dict(n=int(n), k=k, id=vid, start=max(0, sec(a) - PAD), end=sec(b) + PAD, desc=desc))

ca = certificados()
if ca is None:
    print("ffmpeg não abre o YouTube (certificados): plano B, vídeo inteiro e corte local", flush=True)
manifest, fails = [], []
for it in items:
    out = f"{DIR}/{it['n']:02d}_{it['k']}.mp4"
    if not os.path.exists(out):
        tmp = f"{DIR}/baixando_{it['n']:02d}_{it['k']}.mp4"
        if os.path.exists(tmp):
            os.remove(tmp)
        ok = (ca is not None and baixa_trecho(it, tmp, ca)) or baixa_inteiro_e_corta(it, tmp)
        if not ok:
            fails.append(out); print("FALHOU", out, file=sys.stderr); continue
        os.replace(tmp, out)
    partes = partes_de(out)
    if len(partes) == 1:
        partes = divide(out)
    off, it["parts"] = 0.0, []
    for f in partes:
        d = duracao(f)
        it["parts"].append(dict(file=f, offset=round(off, 3), dur=round(d, 3)))
        off += d
    it["file"] = out; manifest.append(it); print("ok", out, f"{len(partes)} parte(s)", flush=True)
for f in glob.glob(f"{DIR}/baixando_inteiro_*.mp4"):
    os.remove(f)
json.dump(manifest, open(f"{DIR}/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(manifest)} cortes baixados, {len(fails)} falhas", fails)
