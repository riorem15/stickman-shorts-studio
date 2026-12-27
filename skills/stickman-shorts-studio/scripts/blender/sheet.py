# Contact sheet from p_XXXX.jpg files:  python sheet.py <dir> <out.jpg> [cols] [frames,csv]
import sys, os, glob
from PIL import Image, ImageDraw

d = sys.argv[1]
out = sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
files = sorted(glob.glob(os.path.join(d, 'p_*.jpg')))
if len(sys.argv) > 4:
    keep = set(sys.argv[4].split(','))
    files = [f for f in files if (os.path.basename(f)[2:6].lstrip('0') or '0') in keep]
w, h = 300, 533
rows = (len(files) + cols - 1) // cols
S = Image.new('RGB', (cols * w, max(1, rows) * h), 'black')
dr = ImageDraw.Draw(S)
for i, f in enumerate(files):
    im = Image.open(f).resize((w, h))
    x, y = (i % cols) * w, (i // cols) * h
    S.paste(im, (x, y))
    dr.rectangle([x, y, x + 60, y + 18], fill='black')
    dr.text((x + 4, y + 3), os.path.basename(f)[2:6], fill='white')
S.save(out, quality=88)
print(out, len(files))
