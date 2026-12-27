"""Scaffold a new stickman short from this skill's templates.

    python new_project.py <slug> --root "<video project folder>" [--vo "<VO.mp3>"] [--frames 1440] [--look rich|toon]

Creates
    <root>/produksi/<slug>/{blender,audio,render/frames,render/preview,render/qa,output}
        blender/lib.py, rich.py, preview.py, sheet.py, build.py (from build_template.py or build_template_toon.py)
        shotlist.md (template)
    <root>/video-<slug>/        Remotion project (templates/remotion), naskah.txt, public/audio/vo.mp3
Nothing is downloaded or installed; the next commands are printed at the end.
"""
import argparse
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
TPL_REMOTION = os.path.join(SKILL, 'templates', 'remotion')

SHOTLIST = """# Shot list — "{title}" (VO {secs} dtk · 30 fps · 1080×1920 · total {frames} frame)

Set A = … · Set B = … · Set C = …   (tiap set = lokasi terpisah, digeser jauh di sumbu X)
Frame = detik × 30. Utamakan take panjang dengan beberapa stasiun kamera (rich.take); ganti sudut di jeda frasa VO.
Pindah tempat/waktu = transisi mist (data.ts CUTS).

| # | Frame | Narasi | Visual | Detail latar (≥ 5 lapis) | Kamera / stasiun | Sambungan |
|---|---|---|---|---|---|---|
| 01 | 0–… | … | … | … | … | … |
"""


def vo_seconds(path):
    try:
        out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                             capture_output=True, text=True, check=True).stdout.strip()
        return float(out)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('slug', help='short name, lowercase, e.g. sumur')
    ap.add_argument('--root', default=os.getcwd(), help='video project folder (default: current dir)')
    ap.add_argument('--vo', help='voice-over mp3')
    ap.add_argument('--frames', type=int, help='total frames (default: from VO length + ~0.6 s tail)')
    ap.add_argument('--title', default=None)
    ap.add_argument('--look', choices=('rich', 'toon'), default='rich',
                    help='rich: dense textured world (~4-7 s/frame); toon: flat look (~1-2 s/frame)')
    a = ap.parse_args()

    slug = a.slug.strip().lower().replace(' ', '-')
    root = os.path.abspath(a.root)
    prod = os.path.join(root, 'produksi', slug)
    rem = os.path.join(root, f'video-{slug}')
    if os.path.exists(prod) or os.path.exists(rem):
        sys.exit(f'already exists: {prod if os.path.exists(prod) else rem}')

    for d in ('blender', 'audio', 'render/frames', 'render/preview', 'render/qa', 'output'):
        os.makedirs(os.path.join(prod, d), exist_ok=True)
    bl = os.path.join(HERE, 'blender')
    for f in ('lib.py', 'rich.py', 'preview.py', 'sheet.py', 'probe_api.py'):
        shutil.copy2(os.path.join(bl, f), os.path.join(prod, 'blender', f))
    shutil.copy2(os.path.join(bl, 'build_template.py' if a.look == 'rich' else 'build_template_toon.py'), os.path.join(prod, 'blender', 'build.py'))
    shutil.copy2(os.path.join(HERE, 'finalize.sh'), os.path.join(prod, 'finalize.sh'))
    shutil.copy2(os.path.join(HERE, 'metrik.py'), os.path.join(prod, 'metrik.py'))

    shutil.copytree(TPL_REMOTION, rem, ignore=shutil.ignore_patterns('node_modules', 'out', 'whisper.cpp'))

    secs = None
    if a.vo:
        if not os.path.isfile(a.vo):
            sys.exit(f'VO not found: {a.vo}')
        shutil.copy2(a.vo, os.path.join(prod, 'audio', 'vo.mp3'))
        shutil.copy2(a.vo, os.path.join(rem, 'public', 'audio', 'vo.mp3'))
        secs = vo_seconds(a.vo)
    frames = a.frames or (int(math.ceil((secs + 0.6) * 30 / 10.0)) * 10 if secs else 1440)

    with open(os.path.join(prod, 'shotlist.md'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(SHOTLIST.format(title=a.title or slug, secs=f'{secs:.2f}' if secs else '?', frames=frames))
    data = os.path.join(rem, 'src', 'data.ts')
    txt = open(data, encoding='utf-8').read()
    txt = txt.replace('export const DURATION = 240;', f'export const DURATION = {frames};')
    if secs:
        txt = txt.replace('export const VO_END = 210;', f'export const VO_END = {int(secs * 30)};')
    open(data, 'w', encoding='utf-8', newline='\n').write(txt)

    print(f'created {prod}')
    print(f'created {rem}')
    print(f'VO: {secs:.2f} s -> DURATION {frames} frames' if secs else f'DURATION {frames} frames (no VO measured)')
    print('\nnext:')
    print(f'  1. write the exact script to {os.path.join(rem, "naskah.txt")}')
    print(f'  2. cd "{rem}" && npm i && node scripts/transcribe.mjs && node scripts/words.mjs')
    print(f'  3. fill {os.path.join(prod, "shotlist.md")}, then edit blender/build.py (SH + sets + shots) and src/data.ts')
    print(f'  4. cd "{os.path.join(prod, "blender")}" && blender -b -P build.py')
    print(f'  5. previews -> contact sheet -> full render -> ROOT="{root}" SLUG={slug} FRAMES={frames} bash finalize.sh')


if __name__ == '__main__':
    main()
