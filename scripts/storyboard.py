"""Contact sheet of a YouTube storyboard. Run on a home connection (YouTube blocks this from the cloud).
usage: python3 scripts/storyboard.py <video_id> <outdir> [max_tiles]   -> <outdir>/<id>.jpg
Only fetches the storyboard thumbnails, never the video."""
import json, os, subprocess, sys, urllib.request, io, time
from PIL import Image, ImageDraw, ImageFont
vid, out = sys.argv[1], sys.argv[2]; maxt = int(sys.argv[3]) if len(sys.argv) > 3 else 120
os.makedirs(out, exist_ok=True)
for i in range(4):
    r = subprocess.run(["yt-dlp", "-j", "--skip-download", "--no-warnings", f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True)
    if r.returncode == 0: break
    time.sleep(8 * (i + 1))
else: sys.exit(f"falhou {vid}: {r.stderr[-200:]}")
info = json.loads(r.stdout)
sbs = [f for f in info["formats"] if f.get("format_note") == "storyboard"]
sb = max(sbs, key=lambda f: (f.get("width") or 0))
tiles = []
t0 = 0.0
for frag in sb["fragments"]:
    img = Image.open(io.BytesIO(urllib.request.urlopen(frag["url"], timeout=60).read()))
    n = sb["rows"] * sb["columns"]; w, h = sb["width"], sb["height"]
    per = frag["duration"] / n
    for k in range(n):
        t = t0 + k * per
        if t >= info["duration"]: break
        x, y = (k % sb["columns"]) * w, (k // sb["columns"]) * h
        tiles.append((t, img.crop((x, y, x + w, y + h))))
    t0 += frag["duration"]
if len(tiles) > maxt:  # subsample evenly
    step = len(tiles) / maxt; tiles = [tiles[int(i * step)] for i in range(maxt)]
w, h = tiles[0][1].size; cols = 10 if w <= 160 else 8
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 14) + 20), "black"); d = ImageDraw.Draw(sheet)
d.text((4, 4), f"{vid} | {info.get('channel')} | {info.get('title')[:90]} | {info['duration']}s", fill="yellow")
for i, (t, im) in enumerate(tiles):
    x, y = (i % cols) * w, 20 + (i // cols) * (h + 14)
    sheet.paste(im, (x, y + 14)); d.text((x + 2, y + 1), f"{int(t//60)}:{int(t%60):02d}", fill="white")
sheet.save(f"{out}/{vid}.jpg", quality=80)
print(vid, info["duration"], len(tiles), "tiles", sb["format_id"], f"{w}x{h}", info.get("channel"), "|", info.get("title"))
