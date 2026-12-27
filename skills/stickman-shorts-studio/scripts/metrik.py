"""Ukur seberapa kaya gambar sebuah video/gambar, supaya "kurang detail" jadi angka.

    python metrik.py video.mp4 [gambar.jpg ...]          (butuh ffmpeg + Pillow)

detail  rata-rata perubahan halus antar piksel (Laplacian, 135x240). Makin tinggi makin banyak detail kecil.
polos   persen piksel yang nyaris tanpa perubahan (bidang datar kosong).
gerak   beda antar frame tiap 0,2 dtk (median). Rendah = kamera/objek terlalu diam.
kontras simpangan terang-gelap.   jenuh = kekuatan warna 0..1.
"""
import os
import statistics as st
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageFilter, ImageStat

W, H = 135, 240
LAP = ImageFilter.Kernel((3, 3), (0, -1, 0, -1, 4, -1, 0, -1, 0), scale=1, offset=128)
TARGET = {'detail': ('>=', 20), 'polos': ('<=', 35), 'gerak': ('>=', 12), 'kontras': ('>=', 40)}


def frames(path):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps=5,scale={W}:{H}:flags=area', os.path.join(d, 'f%05d.png')], check=True)
        for f in sorted(os.listdir(d)):
            yield Image.open(os.path.join(d, f)).convert('RGB').copy()


def still(im):
    g = im.convert('L')
    lap = ImageChops.difference(g.filter(LAP), Image.new('L', g.size, 128)).crop((1, 1, W - 1, H - 1))
    h = lap.histogram(); n = sum(h)
    return dict(detail=ImageStat.Stat(lap).mean[0], polos=100 * sum(h[:2]) / n, kontras=ImageStat.Stat(g).stddev[0],
                jenuh=ImageStat.Stat(im.convert('HSV')).mean[1] / 255, g=g)


for p in sys.argv[1:] or sys.exit(__doc__):
    if p.lower().endswith(('.jpg', '.png', '.jpeg', '.webp')):
        fs = [Image.open(p).convert('RGB').resize((W, H), Image.BOX)]
    else:
        fs = list(frames(p))
    R = [still(f) for f in fs]
    out = {k: st.mean(r[k] for r in R) for k in ('detail', 'polos', 'kontras', 'jenuh')}
    if len(R) > 1:
        out['gerak'] = st.median(ImageStat.Stat(ImageChops.difference(a['g'], b['g'])).mean[0] for a, b in zip(R, R[1:]))
    print(f'\n{os.path.basename(p)}  ({len(R)} frame)')
    for k, v in out.items():
        op, t = TARGET.get(k, (None, None))
        note = '' if op is None else f"   target {op} {t}   {'OK' if (v >= t if op == '>=' else v <= t) else 'KURANG'}"
        print(f'  {k:8}{v:8.2f}{note}')
