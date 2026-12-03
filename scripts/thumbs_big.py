"""Larger contact sheet (480x270 per frame) to check corners for watermarks/logos.
usage: python3 scripts/thumbs_big.py <out.jpg> <id:duration> [...]"""
import sys, io, urllib.request
from PIL import Image, ImageDraw
out, items = sys.argv[1], sys.argv[2:]
W, H = 480, 270
sheet = Image.new("RGB", (3 * W, len(items) * (H + 22)), "black"); d = ImageDraw.Draw(sheet)
for r, it in enumerate(items):
    vid, dur = it.split(":"); dur = float(dur); y = r * (H + 22)
    d.text((4, y + 4), f"{vid}  {int(dur//60)}:{int(dur%60):02d}", fill="yellow")
    for k in range(3):
        try:
            im = Image.open(io.BytesIO(urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/hq{k+1}.jpg", timeout=30).read())).convert("RGB")
            iw, ih = im.size; ch = iw * 9 // 16; im = im.crop((0, (ih - ch) // 2, iw, (ih + ch) // 2)).resize((W, H))
            sheet.paste(im, (k * W, y + 22))
        except Exception as e:
            d.text((k * W + 10, y + 120), str(e)[:40], fill="red")
        t = dur * (k + 1) / 4; d.text((k * W + 200, y + 4), f"~{int(t//60)}:{int(t%60):02d}", fill="white")
sheet.save(out, quality=85); print(out)
