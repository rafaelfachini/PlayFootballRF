"""Contact sheet from YouTube's public automatic thumbnails (hq1/hq2/hq3 = ~25%/50%/75% of the video).
usage: python3 scripts/thumbs.py <out.jpg> <id:duration> [...]"""
import sys, io, urllib.request
from PIL import Image, ImageDraw
out, items = sys.argv[1], sys.argv[2:]
W, H = 320, 180
sheet = Image.new("RGB", (110 + 3 * W, len(items) * (H + 4)), "black"); d = ImageDraw.Draw(sheet)
for r, it in enumerate(items):
    vid, dur = it.split(":"); dur = float(dur); y = r * (H + 4)
    d.text((4, y + 4), vid, fill="yellow"); d.text((4, y + 20), f"{int(dur//60)}:{int(dur%60):02d}", fill="white")
    for k in range(3):
        try:
            im = Image.open(io.BytesIO(urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/hq{k+1}.jpg", timeout=30).read())).convert("RGB")
            iw, ih = im.size; ch = iw * 9 // 16; im = im.crop((0, (ih - ch) // 2, iw, (ih + ch) // 2)).resize((W, H))  # drop letterbox
            sheet.paste(im, (110 + k * W, y))
        except Exception as e:
            d.text((110 + k * W + 10, y + 80), str(e)[:40], fill="red")
        t = dur * (k + 1) / 4; d.text((114 + k * W, y + 2), f"~{int(t//60)}:{int(t%60):02d}", fill="yellow", stroke_width=2, stroke_fill="black")
sheet.save(out, quality=82); print(out)
