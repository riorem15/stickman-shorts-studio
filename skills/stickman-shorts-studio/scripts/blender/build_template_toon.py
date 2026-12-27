# build_template_toon.py - the simple flat toon look (fast render). The default look is build_template.py (rich world).
# Copy to produksi/<slug>/blender/build.py, then replace SH, the sets and the shots with your shot list.
#   blender -b -P build.py                  -> saves produksi/<slug>/blender/<slug>.blend
#   blender -b <slug>.blend -P preview.py -- 30 90 150   (half-size stills for a contact sheet)
# env: SAMPLES (EEVEE samples, default 12), SLUG (blend name, default = folder name)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importlib, lib
importlib.reload(lib)
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                                   # produksi/<slug>
SLUG = os.environ.get('SLUG', os.path.basename(ROOT) or 'short')
random.seed(7)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# ------------------------------------------------------------------ timeline (must match src/data.ts SHOTS)
SH = {'S01': (0, 60), 'S02': (60, 120), 'S03': (120, 180)}
END = max(v[1] for v in SH.values())
BOUNDS = sorted(v[0] for v in SH.values() if v[0] > 0)

sc = setup_scene(0, END - 1, samples=int(os.environ.get('SAMPLES', '12')))
world()
SUN = sun(energy=3.2)
compositor_bloom(threshold=1.0, size=6, strength=0.4)

# ------------------------------------------------------------------ materials
M = {}
def mt(key, *a, **k):
    M[key] = toon(key, *a, **k)
    return M[key]

mt('grass', '#79C143', tex='noise', tex_scale=0.5, tex_amt=0.2)
mt('path', '#E5C384', tex='noise', tex_scale=1.5, tex_amt=0.22)
mt('wall', '#F5D58A', tex='noise', tex_scale=3, tex_amt=0.08)
mt('roof', '#E0352B', tex='bricks', tex_scale=3.5, tex_amt=0.28, tex_rot=(math.radians(90), 0, 0))
mt('door', '#9A5B2C', tex='wood', tex_scale=2.5, tex_amt=0.3)
mt('glass', '#A8DDF5', emit=1.05)
mt('white', '#F4F4F2')
mt('trunk', '#8A5A2B', tex='wood', tex_scale=4, tex_amt=0.25, tex_rot=(0, math.radians(90), 0))
mt('leaf', '#4FA83D', tex='dots', tex_scale=5, tex_amt=0.15)
mt('leaf2', '#3E9435', tex='dots', tex_scale=5, tex_amt=0.15)
mt('cloud', '#FFFFFF', emit=1.1)
mt('metal', '#9FB3C8')
mt('metal_dark', '#5E6F82')
mt('water', '#4FB6F0', tex='stripes', tex_scale=3, tex_amt=0.2, emit=1.05)

# ------------------------------------------------------------------ collections
CA = coll('SetA')        # one location per set; put further sets far away on X (400, 700 ...)
CH = coll('Hero')        # freeze_boundaries only touches this collection
CK = coll('Cameras')

# ------------------------------------------------------------------ props
def house(name, c, loc, rz=0.0):
    root = empty(name, c, loc)
    root.rotation_euler.z = rz
    W, D, H = 4.2, 3.4, 2.5
    block(name + '_walls', c, (W, D, H), (0, 0, 0), M['wall'], root, bevel=0.04, ol=0.03)
    block(name + '_roof', c, (W + 0.6, D + 0.7, 0.35), (0, 0, H), M['roof'], root, bevel=0.05, ol=0.035)
    block(name + '_door', c, (0.9, 0.1, 1.75), (-0.9, -D / 2 - 0.03, 0.05), M['door'], root, bevel=0.02, ol=0.02)
    block(name + '_win', c, (1.1, 0.08, 0.95), (1.05, -D / 2 - 0.03, 1.0), M['white'], root, bevel=0.01, ol=0.02)
    block(name + '_glass', c, (0.9, 0.06, 0.75), (1.05, -D / 2 - 0.06, 1.1), M['glass'], root, bevel=0, ol=0)
    return root

def tree(name, c, loc, s=1.0):
    root = empty(name, c, loc)
    root.scale = (s, s, s)
    tube(name + '_t', c, 0.16, 1.4, (0, 0, 0), M['trunk'], root, r2=0.11, seg=10, ol=0.03)
    for i, (dx, dy, dz, r) in enumerate(((0, 0, 2.0, 0.95), (0.55, 0.1, 1.6, 0.62), (-0.5, -0.1, 1.65, 0.6))):
        ball(f'{name}_c{i}', c, r, (dx, dy, dz), M['leaf' if i % 2 == 0 else 'leaf2'], root, ol=0.035, seg=16, ring=10)
    return root

def cloud(name, c, loc, s=1.0):
    root = empty(name, c, loc)
    root.scale = (s, s, s)
    for i, (dx, dz, r) in enumerate(((0, 0, 1.6), (1.6, -0.3, 1.2), (-1.7, -0.35, 1.15))):
        ball(f'{name}_{i}', c, r, (dx, 0, dz), M['cloud'], root, ol=0.0, seg=16, ring=8, scale=(1, 0.6, 1))
    return root

def bucket(name, c, s=1.0, water=True):
    """bucket in meters, origin at the handle top (attach it to a hand)"""
    root = empty(name, c)
    h, rb, rt, top = 0.3 * s, 0.13 * s, 0.17 * s, -0.22 * s
    prof = [(0.0, top - h), (rb, top - h), (rt, top), (rt * 0.94, top), (rb * 0.94, top - h + 0.02), (0.0, top - h + 0.02)]
    lathe(name + '_b', c, prof, (0, 0, 0), M['metal'], root, seg=24, ol=0.012)
    pts = [(-rt * math.cos(t) * 0.98, 0, top + rt * 1.25 * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
    curve_obj(name + '_h', pts, c, bevel=0.008 * s, mat=M['metal_dark'], parent=root)
    if water:
        lathe(name + '_w', c, [(0.0, top - 0.05 * s), (rt * 0.92, top - 0.05 * s)], (0, 0, 0), M['water'], root, seg=24, ol=0)
    return root

# ------------------------------------------------------------------ set A
block('ground', CA, (120, 120, 0.4), (0, 20, 0), M['grass'], anchor=(0, 0, 1), bevel=0, ol=0)
block('path', CA, (1.6, 40, 0.02), (0, 18, 0), M['path'], bevel=0, ol=0)
house('house', CA, (-4.0, 2.0, 0), 0.0)
for i, (x, y, s) in enumerate(((6.5, -1, 1.1), (-7.5, 7, 1.3), (5.5, 12, 1.2), (-3, 16, 1.0), (4, 22, 1.4))):
    tree(f'tree{i}', CA, (x, y, 0), s)
for i, (x, z) in enumerate(((-6, 11), (7, 13), (0, 15))):
    cloud(f'cloud{i}', CA, (x, 45, z), 1.4)

# ------------------------------------------------------------------ hero + prop
H = Char('hero', CH, (0.0, 0.0, 0), 0.0, shirt='#2E9E9A')
BK = bucket('P_bucket', CH)
attach(BK, H.hands['R'], (0, 0, 0.02))

# ------------------------------------------------------------------ shots
def SHOT(name, keys, lens=35, dof=None, interp='BEZIER', sun_side=1, elev=48, energy=3.2, scol='#FFF4E0',
         sky=('#4DB3F2', '#D2F1FF', '#BFD8EE'), amb=0.30):
    f0, f1 = SH[name]
    cam, tgt = shot(name, CK, f0, f1 - 1, keys, lens, dof, interp)
    sun_key(SUN, f0, keys[0][1], keys[0][2], sun_side, elev, energy, scol)
    world_key(f0, *sky, strength=amb)
    return cam, tgt

# S01 establishing: hero by the house with a bucket, crane up and back
f0, f1 = SH['S01']
H.move(f0, (-1.6, 0.2, 0), 0.0, 'CONSTANT')
H.stand(f0, ra=((0.62, -0.05, 0.72), (0.55, -0.1, 0.42)))
H.expr(f0, 'normal', 'neutral', 'smile')
H.blink(f0 + 25)
SHOT('S01', [(0.0, (1.8, -5.2, 1.6), (-1.6, 0.4, 1.1), 32), (1.0, (3.5, -10.5, 6.0), (-0.5, 6.0, 0.5), 24)])

# S02 walk up the path, side tracking
f0, f1 = SH['S02']
H.walk(f0, f1 - 1, (0.0, 2.0, 0), (0.0, 7.0, 0), cadence=1.8, step=0.3,
       ra=((0.62, -0.05, 0.72), (0.55, -0.1, 0.42)))
H.move(f0, None, math.pi, 'CONSTANT')           # face +Y (walking away from the camera side)
H.expr(f0, 'normal', 'up', 'grin')
SHOT('S02', [(0.0, (5.5, 1.5, 1.6), (0.0, 2.6, 1.0), 35), (1.0, (5.5, 6.5, 1.8), (0.0, 7.6, 1.0), 35)],
     sun_side=-1)

# S03 close-up: happy, arms up, push-in with DOF
f0, f1 = SH['S03']
H.move(f0, (0.0, 7.0, 0), face_dir(0, -1), 'CONSTANT')   # face the camera (-Y)
H.stand(f0, ra=((0.62, -0.05, 0.72), (0.55, -0.1, 0.42)))
H.stand(f0 + 10, la=Char.arm_up(-1), ra=((0.62, -0.05, 0.72), (0.55, -0.1, 0.42)), bob=0.04)
H.expr(f0 + 10, 'happy', 'up', 'grin')
SHOT('S03', [(0.0, (0.6, 3.6, 1.7), (0.0, 7.0, 1.45), 45), (1.0, (0.4, 4.6, 1.65), (0.0, 7.0, 1.5), 55)],
     dof=2.8, sun_side=1)

# ------------------------------------------------------------------ finish
n = freeze_boundaries(BOUNDS, [o for o in bpy.data.objects if o.users_collection and o.users_collection[0].name == 'Hero'])
print('FROZEN', n)
sc.camera = bpy.data.objects['S01']
os.makedirs(os.path.join(ROOT, 'render', 'frames'), exist_ok=True)
sc.render.filepath = os.path.join(ROOT, 'render', 'frames', 'f_')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, SLUG + '.blend'))
print('SAVED OK', SLUG, 'objects', len(bpy.data.objects), 'frames', END)
