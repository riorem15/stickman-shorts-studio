# build.py - builds the whole "Sumur Jernih" short as one Blender timeline (frames 0..1439)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import importlib, lib
importlib.reload(lib)
from lib import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(11)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

sc = setup_scene(0, 1439, samples=int(os.environ.get('SAMPLES', '12')))
world()
SUN = sun(energy=3.2)
SUN.data.use_shadow = True
compositor_bloom(threshold=1.0, size=6, strength=0.4)

SH = {'S01': (0, 79), 'S02': (79, 138), 'S03': (138, 201), 'S04': (201, 233), 'S05': (233, 274),
      'S06': (274, 331), 'S07': (331, 403), 'S08': (403, 449), 'S09': (449, 497), 'S10': (497, 554),
      'S11': (554, 612), 'S12': (612, 672), 'S13': (672, 746), 'S14': (746, 809), 'S15': (809, 867),
      'S16': (867, 912), 'S17': (912, 973), 'S18': (973, 1034), 'S19': (1034, 1112), 'S20': (1112, 1215),
      'S21': (1215, 1262), 'S22': (1262, 1324), 'S23': (1324, 1440)}
BOUNDS = sorted(v[0] for v in SH.values() if v[0] > 0)
END = 1440

def R(a, b):
    return SH[a][0], SH[b][1]

def rng(name):
    return SH[name]

def show(objs, f0, f1):
    vis_range(objs if isinstance(objs, (list, tuple)) else [objs], f0, f1)

def tree_objs(root):
    out = [root]
    for ch in root.children:
        out += tree_objs(ch)
    return out

# ======================================================================= materials
M = {}
def mt(key, *a, **k):
    M[key] = toon(key, *a, **k)
    return M[key]

mt('grass', '#79C143', tex='noise', tex_scale=0.5, tex_amt=0.2)
mt('grass_edge', '#5BAF3C', tex='noise', tex_scale=2, tex_amt=0.2)
mt('dry', '#CDB45A', tex='cracks', tex_scale=1.4, tex_amt=0.35)
mt('path', '#E5C384', tex='noise', tex_scale=1.5, tex_amt=0.22)
mt('sand', '#E9CF94', tex='noise', tex_scale=2, tex_amt=0.2)
mt('wall', '#F5D58A', tex='noise', tex_scale=3, tex_amt=0.08)
mt('roof', '#E0352B', tex='bricks', tex_scale=3.5, tex_amt=0.28, tex_rot=(math.radians(90), 0, 0))
mt('door', '#9A5B2C', tex='wood', tex_scale=2.5, tex_amt=0.3)
mt('glass', '#A8DDF5', emit=1.05)
mt('white', '#F4F4F2')
mt('trunk', '#8A5A2B', tex='wood', tex_scale=4, tex_amt=0.25, tex_rot=(0, math.radians(90), 0))
mt('leaf', '#3BB54A', tex='noise', tex_scale=3, tex_amt=0.15)
mt('leaf2', '#57C24A', tex='noise', tex_scale=3, tex_amt=0.15)
mt('leaf_dry', '#B79A45')
mt('hill', '#5DA83A', tex='noise', tex_scale=0.15, tex_amt=0.15)
mt('hill2', '#4C9A48', tex='noise', tex_scale=0.15, tex_amt=0.15)
mt('rock', '#9A97A0', tex='noise', tex_scale=4, tex_amt=0.2)
mt('cloud', '#FFFFFF', shadow='#DCE6F2', lo=0.2, hi=0.5)
mt('bamboo', '#D9B26A', tex='stripes', tex_scale=2.5, tex_amt=0.2, flow='X')
mt('metal', '#8FB3CF', tex='noise', tex_scale=6, tex_amt=0.1)
mt('metal_dark', '#5B6B78')
mt('rope', '#C9A66B')
mt('steel', '#A9B4BD', tex='stripes', tex_scale=10, tex_amt=0.25, flow='Z')
mt('shovel_handle', '#B07A3E', tex='wood', tex_scale=4, tex_amt=0.2)
mt('dirt', '#7A4E2A', tex='dots', tex_scale=8, tex_amt=0.3)
mt('red', '#E0352B')
mt('yellow', '#F2C21B')
mt('orange', '#E8A21C')
mt('blue', '#2648B8')
mt('bluefit', '#2E5BD8')
mt('pvc', '#EEF1F4', shadow='#B9C2D6')
mt('pump_motor', '#2648B8', tex='stripes', tex_scale=14, tex_amt=0.18, flow='X')
mt('pump_body', '#E0352B')
mt('gauge', '#FFFFFF')
mt('tile_wall', '#E3F3F8', tex='tiles', tex_scale=3.0, tex_amt=0.35, tex_rot=(math.radians(90), 0, 0))
mt('tile_wall2', '#8ED3DA', tex='tiles', tex_scale=3.0, tex_amt=0.35, tex_rot=(math.radians(90), 0, 0))
mt('tile_floor', '#C8DCE4', tex='tiles', tex_scale=1.6, tex_amt=0.35)
mt('tub', '#2E9E9A', tex='tiles', tex_scale=5.0, tex_amt=0.3, tex_rot=(math.radians(90), 0, 0))
mt('chrome', '#C9D3DC', shadow='#8796A6')
mt('pink', '#F06292')
mt('wood_frame', '#A0662F', tex='wood', tex_scale=4, tex_amt=0.25)
mt('stone', '#A3A0A8', tex='bricks', tex_scale=5, tex_amt=0.3, tex_rot=(math.radians(90), 0, 0))
mt('shaft', '#3A271B', shadow='#2A1C14', tex='noise', tex_scale=3, tex_amt=0.15)
mt('shaft_wall', '#8E8A92', tex='bricks', tex_scale=6, tex_amt=0.3, tex_rot=(math.radians(90), 0, 0))
mt('bore', '#2B1E16', shadow='#20160F')
mt('hat', '#F2C21B')
mt('gold', '#FFC24A', emit=1.2)
# layers
mt('L_top', '#6B4423', tex='dots', tex_scale=2.2, tex_amt=0.28)
mt('L_clay', '#B5713A', tex='dots', tex_scale=1.6, tex_amt=0.25)
mt('L_sand', '#D9A85B', tex='dots', tex_scale=3.0, tex_amt=0.3)
mt('L_rock', '#8C8790', tex='dots', tex_scale=0.9, tex_amt=0.35)
mt('L_aq', '#3E86D9', tex='dots', tex_scale=1.4, tex_amt=0.45)
mt('L_bed', '#5E5A6E', tex='dots', tex_scale=0.7, tex_amt=0.3)
# waters
mt('river', '#3A9BEA', tex='stripes', tex_scale=0.9, tex_amt=0.45, flow='X', tex_dist=6, emit=1.05)
mt('water', '#46B4F0', tex='stripes', tex_scale=3.0, tex_amt=0.45, flow='X', tex_dist=5, emit=1.08)
mt('murky', '#8A6A3A', tex='stripes', tex_scale=3.0, tex_amt=0.35, flow='X', tex_dist=5)
mt('flowV', '#2F8FE8', tex='stripes', tex_scale=2.4, tex_amt=0.6, flow='Z', emit=1.1)
mt('flowX', '#2F8FE8', tex='stripes', tex_scale=2.4, tex_amt=0.6, flow='X', emit=1.1)
mt('stream', '#7FD3F7', tex='stripes', tex_scale=5.0, tex_amt=0.55, flow='Z', emit=1.15)
mt('bathwater', '#6FCDF2', tex='stripes', tex_scale=2.0, tex_amt=0.45, flow='X', tex_dist=5, emit=1.1)
M['sun_disc'] = flat('sun_disc', '#FFE27A', 4.0)
M['glow_white'] = flat('glow_white', '#FFFFFF', 2.0)
M['drop'] = toon('drop', '#8FDCFF', emit=1.2)
M['xred'] = toon('xred', '#E5322B', emit=1.1)
M['txt_white'] = flat('txt_white', '#FFFFFF')
M['txt_yellow'] = flat('txt_yellow', '#FFD84A')
M['dash'] = flat('dash', '#FFFFFF')

def anim_map(key, f0, f1, delta):
    """scroll a material's texture mapping linearly between f0 and f1"""
    mp = HANDLES[key]['mapping']
    K(mp.inputs['Location'], 'default_value', f0, (0, 0, 0), 'LINEAR')
    K(mp.inputs['Location'], 'default_value', f1, tuple(delta), 'LINEAR')

anim_map('river', 0, END, (-6.0, 0, 0))
anim_map('water', 0, END, (-2.0, 0, 0))
anim_map('murky', 0, END, (-1.2, 0, 0))
anim_map('bathwater', 0, END, (-3.0, 0, 0))
anim_map('flowV', 0, END, (0, 0, -40.0))      # texture moves down -> water appears to go up
anim_map('flowX', 0, END, (-40.0, 0, 0))      # appears to move +X
anim_map('stream', 0, END, (0, 0, 60.0))      # appears to move down
anim_map('steel', 0, END, (0, 0, 0))

# ======================================================================= generic props
def roof_prism(name, c, w, d, h, loc, parent=None, mats=None):
    bm = bmesh.new()
    P = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, 0, h), (w / 2, 0, h)]
    v = [bm.verts.new(p) for p in P]
    fs = [((0, 1, 5, 4), 0), ((2, 3, 4, 5), 0), ((0, 4, 3), 1), ((1, 2, 5), 1), ((0, 3, 2, 1), 0)]
    for idx, mi in fs:
        f = bm.faces.new([v[i] for i in idx])
        f.material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = mk(name, me, c, loc, parent=parent, mat=mats, smooth=False)
    outline(o, 0.035)
    return o

def house(name, c, loc, rz=0.0):
    root = empty(name, c, loc)
    root.rotation_euler.z = rz
    W, D, H = 4.2, 3.4, 2.5
    block(name + '_walls', c, (W, D, H), (0, 0, 0), M['wall'], root, bevel=0.04, ol=0.03)
    block(name + '_base', c, (W + 0.12, D + 0.12, 0.25), (0, 0, 0), M['rock'], root, bevel=0.02, ol=0.02)
    roof_prism(name + '_roof', c, W + 0.6, D + 0.7, 1.55, (0, 0, H - 0.02), root, [M['roof'], M['wall']])
    block(name + '_door', c, (0.9, 0.1, 1.75), (-0.9, -D / 2 - 0.03, 0.05), M['door'], root, bevel=0.02, ol=0.02)
    ball(name + '_knob', c, 0.05, (-0.6, -D / 2 - 0.1, 0.95), M['yellow'], root, ol=0.01, seg=10, ring=6)
    for i, (x, side) in enumerate(((1.05, 'F'), (0.0, 'L'))):
        if side == 'F':
            fr = block(f'{name}_wf{i}', c, (1.1, 0.08, 0.95), (x, -D / 2 - 0.03, 1.0), M['white'], root, bevel=0.01, ol=0.02)
            block(f'{name}_wg{i}', c, (0.9, 0.06, 0.75), (x, -D / 2 - 0.06, 1.1), M['glass'], root, bevel=0, ol=0)
            block(f'{name}_wb{i}', c, (0.06, 0.07, 0.75), (x, -D / 2 - 0.09, 1.1), M['white'], root, bevel=0, ol=0)
        else:
            block(f'{name}_wf{i}', c, (0.08, 1.1, 0.95), (-W / 2 - 0.03, 0.2, 1.0), M['white'], root, bevel=0.01, ol=0.02)
            block(f'{name}_wg{i}', c, (0.06, 0.9, 0.75), (-W / 2 - 0.06, 0.2, 1.1), M['glass'], root, bevel=0, ol=0)
    block(name + '_chim', c, (0.45, 0.45, 1.1), (1.2, 0.5, H + 0.5), M['rock'], root, bevel=0.02, ol=0.025)
    return root

def tree(name, c, loc, s=1.0, leaf='leaf'):
    root = empty(name, c, loc)
    root.scale = (s, s, s)
    tube(name + '_t', c, 0.16, 1.4, (0, 0, 0), M['trunk'], root, r2=0.11, seg=10, ol=0.03)
    for i, (dx, dy, dz, r) in enumerate(((0, 0, 2.0, 0.95), (0.55, 0.1, 1.6, 0.62), (-0.5, -0.1, 1.65, 0.6), (0.1, -0.2, 2.6, 0.55))):
        ball(f'{name}_c{i}', c, r, (dx, dy, dz), M[leaf if i % 2 == 0 else 'leaf2'], root, ol=0.035, seg=16, ring=10)
    return root

def bush(name, c, loc, s=1.0):
    root = empty(name, c, loc)
    root.scale = (s, s, s)
    for i, (dx, dy, r) in enumerate(((0, 0, 0.45), (0.4, 0.05, 0.32), (-0.38, 0.02, 0.33))):
        ball(f'{name}_{i}', c, r, (dx, dy, r * 0.65), M['leaf2' if i else 'leaf'], root, ol=0.025, seg=14, ring=8)
    return root

def rock(name, c, loc, s=0.4):
    return ball(name, c, s, loc, M['rock'], scale=(1.3, 1.0, 0.6), ol=0.02, seg=10, ring=6)

def cloud(name, c, loc, s=1.0):
    root = empty(name, c, loc)
    root.scale = (s, s, s)
    for i, (dx, dz, r) in enumerate(((0, 0, 1.6), (1.6, -0.3, 1.2), (-1.7, -0.35, 1.15), (0.7, 0.8, 1.1))):
        ball(f'{name}_{i}', c, r, (dx, 0, dz), M['cloud'], root, ol=0.0, seg=16, ring=8, scale=(1, 0.6, 1))
    return root

def bucket(name, c, water=None, s=1.0, handle=True):
    """bucket in meters, origin at handle top. water: material key or None"""
    root = empty(name, c)
    h, rb, rt = 0.3 * s, 0.13 * s, 0.17 * s
    top = -0.22 * s
    prof = [(0.0, top - h), (rb, top - h), (rt, top), (rt * 0.94, top), (rb * 0.94, top - h + 0.02), (0.0, top - h + 0.02)]
    lathe(name + '_b', c, prof, (0, 0, 0), M['metal'], root, seg=24, ol=0.012)
    lathe(name + '_rim', c, [(rt + 0.012 * math.cos(t), top + 0.012 * math.sin(t)) for t in
                             [2 * math.pi * i / 8 for i in range(8)]], (0, 0, 0), M['metal_dark'], root, seg=24,
          closed=True, ol=0)
    if handle:
        pts = [(-rt * math.cos(t) * 0.98, 0, top + (rt * 1.25) * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
        curve_obj(name + '_h', pts, c, bevel=0.008 * s, mat=M['metal_dark'], parent=root)
    w = None
    if water:
        w = lathe(name + '_w', c, [(0.0, top - 0.05 * s), (rt * 0.92, top - 0.05 * s)], (0, 0, 0), M[water], root,
                  seg=24, ol=0)
    return root, w

# ======================================================================= collections
CA = coll('SetA_Landscape')
CB = coll('SetB_Yard')
CC = coll('SetC_Bathroom')
CH = coll('Hero')
CK = coll('Cameras')
X0, X1 = 400.0, 700.0

# ======================================================================= SET A  (landscape: house -> long path -> river)
block('A_ground', CA, (300, 300, 1.0), (0, 40, 0), M['grass'], anchor=(0, 0, 1), bevel=0, ol=0)
house('A_house', CA, (0, 2.0, 0), 0.0)
# path (catmull-rom through control points)
PCTRL = [(2.6, -1.0), (2.8, 4.0), (4.5, 9.0), (8.0, 13.0), (8.0, 22.0), (8.0, 36.0), (5.0, 44.0), (5.5, 52.0), (6.2, 58.0), (6.2, 61.0)]

def catmull(pts, n=10):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = [Vector(P[j]) for j in (i - 1, i, i + 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(Vector(pts[-1]))
    return out

def ribbon(name, c, pts, width, z, mat):
    bm = bmesh.new()
    L, Rr = [], []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        t = (b - a).normalized()
        nrm = Vector((-t.y, t.x)) * width / 2
        L.append(bm.verts.new((p.x + nrm.x, p.y + nrm.y, z)))
        Rr.append(bm.verts.new((p.x - nrm.x, p.y - nrm.y, z)))
    for i in range(len(pts) - 1):
        bm.faces.new((L[i], Rr[i], Rr[i + 1], L[i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    return mk(name, me, c, mat=mat, smooth=False)

PATH = catmull(PCTRL, 12)
ribbon('A_path', CA, PATH, 1.7, 0.012, M['path'])
# river + banks
block('A_bank1', CA, (300, 2.4, 0.06), (0, 59.6, 0), M['sand'], anchor=(0, 0, -1), bevel=0, ol=0)
block('A_bank2', CA, (300, 2.4, 0.06), (0, 67.4, 0), M['sand'], anchor=(0, 0, -1), bevel=0, ol=0)
block('A_river', CA, (300, 6.6, 0.1), (0, 63.5, -0.02), M['river'], anchor=(0, 0, -1), bevel=0, ol=0)
for i in range(14):
    rock(f'A_rock{i}', CA, (random.uniform(-25, 30), random.choice([58.6, 68.5]) + random.uniform(-0.4, 0.4), 0.05),
         random.uniform(0.2, 0.45))
# hills + clouds
for i, (x, y, sx, sz, m) in enumerate(((-40, 110, 45, 14, 'hill'), (20, 120, 55, 18, 'hill2'), (70, 105, 40, 12, 'hill'),
                                       (-90, 125, 50, 20, 'hill2'), (120, 128, 50, 16, 'hill2'))):
    ball(f'A_hill{i}', CA, 1.0, (x, y, -2), M[m], scale=(sx, sx * 0.5, sz), ol=0, seg=32, ring=16)
for i, (x, y, z, s) in enumerate(((-20, 95, 30, 3.0), (25, 110, 36, 3.6), (60, 90, 26, 2.6), (-55, 100, 22, 3.0),
                                  (5, 70, 40, 2.2), (35, 60, 33, 2.0))):
    cloud(f'A_cloud{i}', CA, (x, y, z), s)
# trees along the path and around
TREES_A = [(-3.5, 5.5, 1.1), (5.6, 1.0, 0.8), (-6, 12, 1.2), (11.5, 18, 1.0), (4.0, 20, 0.9), (12, 29, 1.2), (3.5, 31, 1.0),
           (10.8, 40, 1.1), (1.0, 46, 1.0), (9.5, 50, 0.9), (2.0, 56, 1.1), (11.5, 57, 1.0), (-8, 30, 1.3), (17, 45, 1.2),
           (-12, 50, 1.4), (20, 25, 1.3), (-15, 20, 1.2), (15, 8, 1.0), (-9, -3, 1.1), (24, 58, 1.3), (-4, 62, 1.1),
           (14, 70, 1.2), (0, 72, 1.0), (-18, 70, 1.3)]
for i, (x, y, s) in enumerate(TREES_A):
    tree(f'A_tree{i}', CA, (x, y, 0), s)
for i, (x, y, s) in enumerate(((1.0, -0.4, 0.7), (-2.2, 0.2, 0.8), (6.5, 6, 0.7), (10, 24, 0.8), (5.5, 27, 0.7),
                               (10.5, 33, 0.8), (3.5, 40, 0.7), (8.5, 47, 0.8), (4.0, 54, 0.7))):
    bush(f'A_bush{i}', CA, (x, y, 0), s)
# fence by the house
for i in range(7):
    x = -3.4 + i * 0.9
    block(f'A_fp{i}', CA, (0.1, 0.1, 0.9), (x, -1.9, 0), M['wood_frame'], bevel=0.01, ol=0.015)
for z in (0.35, 0.7):
    block(f'A_fr{z}', CA, (5.6, 0.06, 0.08), (-0.7, -1.95, z), M['wood_frame'], bevel=0.0, ol=0.012)

# ======================================================================= SET B  (yard + cutaway)
def bx(x):
    return X0 + x

LAYERS = [('L_top', 0.25, 1.6), ('L_clay', 1.6, 3.6), ('L_sand', 3.6, 6.0), ('L_rock', 6.0, 9.0), ('L_aq', 9.0, 11.5), ('L_bed', 11.5, 30.0)]
for key, z0, z1 in LAYERS:
    block('B_' + key, CB, (44, 3.0, z1 - z0), (bx(0), 1.5, -z0), M[key], anchor=(0, 0, 1), bevel=0, ol=0.03)
B_grass = block('B_grass', CB, (44, 30, 0.25), (bx(0), 15, 0), M['grass_edge'], anchor=(0, 0, 1), bevel=0, ol=0.03)
B_dry = block('B_dry', CB, (44, 30, 0.25), (bx(0), 15, 0), M['dry'], anchor=(0, 0, 1), bevel=0, ol=0.03)
B_far = block('B_far', CB, (240, 160, 0.5), (bx(0), 110, -0.02), M['grass'], anchor=(0, 0, 1), bevel=0, ol=0)
for i, (x, y, sx, sz, m) in enumerate(((-30, 80, 40, 12, 'hill'), (25, 90, 50, 16, 'hill2'), (70, 85, 40, 11, 'hill'),
                                       (-75, 95, 45, 15, 'hill2'))):
    ball(f'B_hill{i}', CB, 1.0, (bx(x), y, -2), M[m], scale=(sx, sx * 0.5, sz), ol=0, seg=32, ring=16)
for i, (x, y, z, s) in enumerate(((-18, 70, 22, 2.6), (20, 80, 28, 3.2), (48, 70, 20, 2.4), (-45, 75, 30, 3.0))):
    cloud(f'B_cloud{i}', CB, (bx(x), y, z), s)
B_house = house('B_house', CB, (bx(10.2), 3.2, 0), 0.0)
for i, (x, y, s) in enumerate(((-8.5, 4.5, 1.1), (-6.0, 7.5, 1.3), (5.5, 7.0, 1.0), (14.5, 8.0, 1.2), (-12, 9, 1.2),
                               (2.0, 11.0, 1.1), (-2.5, 13, 1.0))):
    tree(f'B_tree{i}', CB, (bx(x), y, 0), s)
for i, (x, y, s) in enumerate(((-5.6, 1.6, 0.7), (6.5, 1.8, 0.6), (-9.5, 1.5, 0.8))):
    bush(f'B_bush{i}', CB, (bx(x), y, 0), s)
for i in range(16):
    block(f'B_fp{i}', CB, (0.1, 0.1, 0.9), (bx(-11 + i * 1.3), 6.0, 0), M['wood_frame'], bevel=0.01, ol=0.015)
for z in (0.35, 0.7):
    block(f'B_fr{z}', CB, (20, 0.06, 0.08), (bx(-1.25), 5.95, z), M['wood_frame'], bevel=0.0, ol=0.012)
# dry-season extras
B_sun = ball('B_sun', CB, 4.0, (bx(-16), 58, 24), M['sun_disc'], ol=0, seg=32, ring=16)
B_wilt = empty('B_wilt', CB, (bx(-4.6), 1.0, 0))
for i, (dx, rz) in enumerate(((0, 0.3), (0.15, -0.4), (-0.12, 0.9))):
    pts = [(dx, 0, 0), (dx + 0.05, 0, 0.35), (dx + 0.25 * math.cos(rz), 0.1, 0.42), (dx + 0.32 * math.cos(rz), 0.12, 0.25)]
    curve_obj(f'B_wilt{i}', pts, CB, bevel=0.018, mat=M['leaf_dry'], parent=B_wilt, kind='NURBS', order=3)

# ---- old well at x=-3 (cut plane y=0)
WX = bx(-3.0)
shaft = block('B_shaft', CB, (1.2, 0.05, 5.0), (WX, -0.03, 0), M['shaft'], anchor=(0, 0, 1), bevel=0, ol=0.02)
for s_ in (-1, 1):
    wl = block(f'B_shaftwall{s_}', CB, (0.12, 0.06, 5.0), (WX + s_ * 0.6, -0.05, 0), M['shaft_wall'], anchor=(0, 0, 1),
               bevel=0, ol=0.015)
    wl.parent = shaft
    wl.location = (s_ * 0.6, -0.02, 0)
    wl.location = Vector((s_ * 0.6, -0.02, 0))
# water in shaft: origin at shaft bottom (z=-5)
sw_clear = block('B_swater', CB, (1.08, 0.05, 1.0), (WX, -0.07, -5.0), M['water'], anchor=(0, 0, -1), bevel=0, ol=0.012)
sw_murky = block('B_swater_m', CB, (1.08, 0.05, 1.0), (WX, -0.07, -5.0), M['murky'], anchor=(0, 0, -1), bevel=0, ol=0.012)
hole_top = lathe('B_hole', CB, [(0.0, 0.004), (0.6, 0.004)], (WX, 0, 0), M['shaft'], a0=0, a1=math.pi, seg=24, ol=0)
dirt_pile = ball('B_pile', CB, 0.6, (bx(-4.5), 1.0, 0), M['dirt'], scale=(1.2, 0.9, 0.55), ol=0.02, seg=16, ring=8)
# dimension arrow "5 m"
DIM = empty('B_dim', CB, (bx(-4.05), -0.25, 0))
dim_line = block('B_dimline', CB, (0.05, 0.04, 5.0), (0, 0, 0), M['txt_white'], DIM, anchor=(0, 0, 1), bevel=0, ol=0.02)
tip_top = tube('B_dimtop', CB, 0.14, 0.25, (0, 0, -0.25), M['txt_white'], DIM, r2=0.0, ol=0.02)
tip_bot = tube('B_dimbot', CB, 0.14, 0.25, (0, 0, -4.75), M['txt_white'], DIM, r2=0.0, rot=(math.pi, 0, 0), ol=0.02)
for zz in (0.0, -5.0):
    block(f'B_dimcap{zz}', CB, (0.5, 0.04, 0.05), (0, 0, zz), M['txt_white'], DIM, anchor=(0, 0, 0), bevel=0, ol=0.02)
dim_txt = text_obj('B_dimtxt', '5 m', CB, size=0.9, mat=M['txt_yellow'], extrude=0.04, loc=(-0.9, -0.05, -2.5),
                   parent=DIM, outline_w=0.05)
# well structure (appears after digging)
WELL = empty('B_well', CB, (WX, 0, 0))
lathe('B_ring', CB, [(0.62, 0.0), (0.78, 0.0), (0.78, 0.72), (0.62, 0.72), (0.62, 0.0)], (0, 0, 0), M['stone'], WELL,
      a0=0.0, a1=math.pi, seg=24, ol=0.025, smooth=False)
for s_ in (-1, 1):
    block(f'B_post{s_}', CB, (0.12, 0.12, 1.9), (s_ * 0.9, 0.3, 0), M['wood_frame'], WELL, bevel=0.01, ol=0.02)
block('B_beam', CB, (2.1, 0.12, 0.12), (0, 0.3, 1.9), M['wood_frame'], WELL, bevel=0.01, ol=0.02)
roof_prism('B_wroof', CB, 2.4, 1.1, 0.5, (0, 0.3, 2.0), WELL, [M['roof'], M['wood_frame']])
curve_obj('B_rope', [(0, 0.3, 1.9), (0, 0.3, 1.05)], CB, bevel=0.012, mat=M['rope'], parent=WELL)
wb, _ = bucket('B_wbucket', CB, water='water', s=1.0)
wb.parent = WELL
wb.location = (0, 0.3, 1.05)

# ---- drill rig at borehole x=+2
DX = bx(2.0)
RIG = empty('B_rig', CB, (DX, 0, 0))
for i, (lx, ly) in enumerate(((-1.1, 0.15), (1.1, 0.15), (-1.0, 1.7), (1.0, 1.7))):
    top = Vector((0, 0.35, 5.0))
    base = Vector((lx, ly, 0))
    curve_obj(f'B_rigleg{i}', [tuple(base), tuple(top)], CB, bevel=0.07, mat=M['red'], parent=RIG)
for z in (1.4, 2.8, 4.0):
    k = 1 - z / 5.0
    curve_obj(f'B_rigbr{z}', [(-1.1 * k, 0.15 + 0.2 * (1 - k), z), (1.1 * k, 0.15 + 0.2 * (1 - k), z)], CB, bevel=0.045,
              mat=M['red'], parent=RIG)
block('B_righead', CB, (0.7, 0.6, 0.5), (0, 0.15, 3.9), M['yellow'], RIG, bevel=0.04, ol=0.025)
block('B_rigmotor', CB, (1.2, 0.9, 0.8), (1.7, 1.2, 0), M['yellow'], RIG, bevel=0.05, ol=0.03)
block('B_rigmotor2', CB, (0.9, 0.7, 0.25), (1.7, 1.2, 0.8), M['metal_dark'], RIG, bevel=0.03, ol=0.02)
EXH = tube('B_exhaust', CB, 0.06, 0.5, (2.1, 1.0, 1.0), M['metal_dark'], RIG, ol=0.015)
for w_ in (-1, 1):
    tube(f'B_wheel{w_}', CB, 0.22, 0.12, (1.7 + w_ * 0.45, 0.72, 0.22), M['metal_dark'], RIG, rot=(math.pi / 2, 0, 0), ol=0.02)
# rod + bit (animated): rod origin at top (z=3.9), extends down by scale
ROD = tube('B_rod', CB, 0.06, 1.0, (DX, -0.05, 3.9), M['steel'], rot=(math.pi, 0, 0), ol=0.015)
BIT = empty('B_bit', CB, (DX, -0.05, 0))
tube('B_bitcone', CB, 0.13, 0.45, (0, 0, 0), M['metal_dark'], BIT, r2=0.0, rot=(math.pi, 0, 0), ol=0.015)
for k_ in range(3):
    curve_obj(f'B_bitsp{k_}', [(0.13 * math.cos(t + k_ * 2.1) * (1 - (t / 9)), 0.13 * math.sin(t + k_ * 2.1) * (1 - t / 9) - 0.0,
                                  -0.45 * t / 9 + 0.0) for t in [i * 0.75 for i in range(13)]], CB, bevel=0.018,
              mat=M['yellow'], parent=BIT)
BORE = block('B_bore', CB, (0.3, 0.04, 1.0), (DX, -0.035, 0), M['bore'], anchor=(0, 0, 1), bevel=0, ol=0.012)
# pipe (white PVC) in borehole: origin at top (z=+0.5)
PIPE = empty('B_pipe', CB, (DX, -0.1, 0.5))
tube('B_pipe_t', CB, 0.09, 11.4, (0, 0, -11.4), M['pvc'], PIPE, ol=0.015)
for i in range(6):
    tube(f'B_coup{i}', CB, 0.11, 0.14, (0, 0, -0.1 - i * 2.0), M['bluefit'], PIPE, ol=0.012)
for i in range(5):
    block(f'B_slot{i}', CB, (0.12, 0.03, 0.04), (0, -0.08, -10.3 - i * 0.18), M['bore'], PIPE, anchor=(0, 0, 0), bevel=0, ol=0)
PIPE_FLOW = tube('B_pipe_flow', CB, 0.095, 11.0, (DX, -0.1, -10.9), M['flowV'], ol=0.015)
# pump + connection
PUMP = empty('B_pump', CB, (bx(3.2), 0.5, 0))
block('B_pbase', CB, (0.9, 0.5, 0.07), (0, 0, 0), M['metal_dark'], PUMP, bevel=0.01, ol=0.015)
tube('B_pmotor', CB, 0.19, 0.5, (0.05, 0, 0.27), M['pump_motor'], PUMP, rot=(0, math.pi / 2, 0), ol=0.018)
tube('B_pcap', CB, 0.15, 0.06, (0.55, 0, 0.27), M['blue'], PUMP, rot=(0, math.pi / 2, 0), ol=0.012)
ball('B_pbody', CB, 0.21, (-0.12, 0, 0.27), M['pump_body'], PUMP, scale=(0.9, 1, 1), ol=0.018)
tube('B_pfoot', CB, 0.09, 0.2, (0.05, 0, 0.07), M['metal_dark'], PUMP, ol=0.012)
tube('B_pout', CB, 0.05, 0.3, (-0.12, 0, 0.45), M['pvc'], PUMP, ol=0.012)
tube('B_pgauge', CB, 0.06, 0.03, (-0.12, -0.2, 0.42), M['gauge'], PUMP, rot=(math.pi / 2, 0, 0), ol=0.012)

def pipe_curve(name, pts, mat, bevel):
    o = curve_obj(name, pts, CB, bevel=bevel, mat=mat)
    o.data.bevel_resolution = 2
    try:
        outline(o, 0.012)
    except Exception as e:
        print('curve outline fail', e)
    return o
CONN_PTS = [(DX, -0.1, 0.46), (DX, -0.1, 0.64), (DX + 0.3, 0.1, 0.64), (bx(2.72), 0.5, 0.3), (bx(2.95), 0.5, 0.27)]
OUT_PTS = [(bx(3.08), 0.5, 0.72), (bx(3.08), 0.5, 0.82), (bx(6.2), 0.5, 0.82), (bx(7.3), 2.4, 0.82), (bx(8.15), 2.4, 0.82)]
CONN_IN = pipe_curve('B_conn_in', CONN_PTS, M['pvc'], 0.055)
CONN_IN_F = pipe_curve('B_conn_in_f', CONN_PTS, M['flowX'], 0.06)
OUT_PIPE = pipe_curve('B_out', OUT_PTS, M['pvc'], 0.055)
OUT_FLOW = pipe_curve('B_out_f', OUT_PTS, M['flowX'], 0.06)
# dashed line + red X (shot 18)
DASH = []
for i in range(11):
    t = (i + 0.5) / 11
    p = Vector((DX, -0.1, 0.06)).lerp(Vector((bx(7.9), 2.2, 0.06)), t)
    d = block(f'B_dash{i}', CB, (0.32, 0.12, 0.04), tuple(p), M['dash'], bevel=0, ol=0.012)
    d.rotation_euler.z = math.atan2(2.3, 5.9)
    DASH.append(d)
XMARK = empty('B_x', CB, (bx(5.0), 1.0, 1.0))
for s_ in (-1, 1):
    b_ = block(f'B_xbar{s_}', CB, (1.1, 0.12, 0.24), (0, 0, 0), M['xred'], XMARK, anchor=(0, 0, 0), bevel=0.04, ol=0.04)
    b_.rotation_euler = (0, s_ * math.radians(45), 0)
QMARK = text_obj('B_q', '?', CH, size=0.75, mat=M['txt_yellow'], extrude=0.06, loc=(bx(2.55), 0.5, 2.35), outline_w=0.05)
DROP = ball('B_drop', CB, 0.035, (DX, -0.1, 0.45), M['drop'], scale=(1, 1, 1.3), ol=0.008, seg=12, ring=8)
BUBBLES = [ball(f'B_bub{i}', CB, 0.05 + 0.03 * (i % 3), (DX + random.uniform(-0.6, 0.6), -0.08, -11.2), M['glow_white'],
                ol=0.0, seg=10, ring=6) for i in range(10)]
ARROW_DN = empty('B_arrowdn', CB, (bx(-1.95), -0.1, -4.0))
block('B_arr_s', CB, (0.12, 0.04, 0.5), (0, 0, 0), M['xred'], ARROW_DN, anchor=(0, 0, -1), bevel=0, ol=0.02)
tube('B_arr_h', CB, 0.2, 0.3, (0, 0, 0.02), M['xred'], ARROW_DN, r2=0.0, rot=(math.pi, 0, 0), ol=0.02, seg=4)

# ======================================================================= SET C (bathroom)
def cx(x):
    return X1 + x

block('C_floor', CC, (8, 8, 0.2), (cx(0), 1.0, 0), M['tile_floor'], anchor=(0, 0, 1), bevel=0, ol=0)
block('C_wallB', CC, (8, 0.2, 4.0), (cx(0), 2.6, 0), M['tile_wall'], bevel=0, ol=0.02)
block('C_wallB2', CC, (8, 0.22, 1.2), (cx(0), 2.59, 0), M['tile_wall2'], bevel=0, ol=0.02)
block('C_wallL', CC, (0.2, 8, 4.0), (cx(-2.9), 1.0, 0), M['tile_wall'], bevel=0, ol=0.02)
block('C_wallL2', CC, (0.22, 8, 1.2), (cx(-2.89), 1.0, 0), M['tile_wall2'], bevel=0, ol=0.02)
block('C_winF', CC, (1.3, 0.1, 1.0), (cx(-1.3), 2.5, 2.2), M['white'], bevel=0.01, ol=0.02)
block('C_winG', CC, (1.1, 0.1, 0.8), (cx(-1.3), 2.47, 2.3), M['glass'], bevel=0, ol=0)
# bak mandi (hollow tub of tiles) at x=+0.6
TUBX, TUBY = cx(0.6), 1.8
for i, (sx, sy, dx, dy) in enumerate(((1.8, 0.14, 0, -0.53), (1.8, 0.14, 0, 0.53), (0.14, 1.2, -0.83, 0), (0.14, 1.2, 0.83, 0))):
    block(f'C_tub{i}', CC, (sx, sy, 1.05), (TUBX + dx, TUBY + dy, 0), M['tub'], bevel=0.02, ol=0.025)
BATH = block('C_bathwater', CC, (1.54, 0.94, 1.0), (TUBX, TUBY, 0.02), M['bathwater'], anchor=(0, 0, -1), bevel=0, ol=0)
curve_obj('C_faucetpipe', [(TUBX + 0.2, 2.5, 1.5), (TUBX + 0.2, 2.1, 1.5), (TUBX + 0.2, 1.98, 1.42)], CC, bevel=0.07,
          mat=M['chrome'])
tube('C_faucethead', CC, 0.1, 0.16, (TUBX + 0.2, 1.97, 1.26), M['chrome'], ol=0.015)
ball('C_valve', CC, 0.1, (TUBX + 0.2, 2.42, 1.72), M['red'], ol=0.015, scale=(1, 0.6, 1))
STREAM = tube('C_stream', CC, 0.07, 1.0, (TUBX + 0.2, 1.97, 1.26), M['stream'], rot=(math.pi, 0, 0), ol=0.012)
SPLASH = lathe('C_splash', CC, [(0.12 + 0.03 * math.cos(t), 0.03 * math.sin(t)) for t in [2 * math.pi * i / 8 for i in range(8)]],
               (TUBX + 0.2, 1.97, 0.6), M['drop'], seg=20, closed=True, ol=0.008)
GAYUNG_F = empty('C_gayung_float', CC, (TUBX - 0.35, TUBY - 0.1, 0.6))
lathe('C_gf', CC, [(0.0, -0.12), (0.12, -0.12), (0.14, 0.02), (0.13, 0.02), (0.11, -0.1), (0.0, -0.1)], (0, 0, 0), M['pink'],
      GAYUNG_F, seg=20, ol=0.01)
block('C_mat', CC, (1.2, 0.8, 0.03), (cx(-0.9), 0.4, 0), M['yellow'], bevel=0.01, ol=0.012)
tube('C_soap', CC, 0.12, 0.08, (cx(1.75), 1.25, 1.05), M['pink'], ol=0.01)
tube('C_bottle', CC, 0.07, 0.3, (cx(1.75), 1.6, 1.05), M['bluefit'], ol=0.012)

# ======================================================================= HERO + props
H = Char('hero', CH, (2.6, -1.4, 0), 0.0)
SCALE = 0.42
# bucket in hand (empty), shots 1 & 4
hb, hb_w = bucket('P_handbucket', CH, water='water', s=1.0)
attach(hb, H.hands['R'], (0, 0, 0.02))
# yoke with two buckets (meters), attached to upper
YOKE = empty('P_yoke', CH)
attach(YOKE, H.upper, (0.2, 0, 0.56))
tube('P_pole', CH, 0.025, 1.5, (0, -0.75, 0), M['bamboo'], YOKE, rot=(-math.pi / 2, 0, 0), ol=0.008)
YB = []
for s_ in (-1, 1):
    hang = empty(f'P_hang{s_}', CH, (0, s_ * 0.62, 0), parent=YOKE)
    curve_obj(f'P_ropeA{s_}', [(0, 0, 0), (-0.14, 0, -0.42)], CH, bevel=0.006, mat=M['rope'], parent=hang)
    curve_obj(f'P_ropeB{s_}', [(0, 0, 0), (0.14, 0, -0.42)], CH, bevel=0.006, mat=M['rope'], parent=hang)
    yb, yw = bucket(f'P_yb{s_}', CH, water='water', s=0.95, handle=False)
    yb.parent = hang
    yb.location = (0, 0, -0.2)
    YB.append((hang, yw))
# shovel attached to right hand (meters)
SHOVEL = empty('P_shovel', CH)
attach(SHOVEL, H.hands['R'], (0, 0, 0))
tube('P_sh_handle', CH, 0.02, 1.15, (0, 0, -0.85), M['shovel_handle'], SHOVEL, ol=0.007)
blade = ball('P_sh_blade', CH, 0.13, (0, 0, -0.95), M['metal'], SHOVEL, scale=(1, 0.25, 1.3), ol=0.01, seg=12, ring=8)
TIP = empty('P_sh_tip', CH, (0, 0, -1.05), parent=SHOVEL)
SH_DIRT = ball('P_sh_dirt', CH, 0.1, (0, -0.03, -0.92), M['dirt'], SHOVEL, scale=(1.2, 0.6, 0.8), ol=0.008, seg=10, ring=6)
# full buckets carried in two hands (shots 9 & 12)
cb_clear, cbw = bucket('P_cbucket', CH, water='water', s=1.1)
attach(cb_clear, H.hands['R'], (-0.12, -0.05, 0.05))
cb_murky, cbm = bucket('P_mbucket', CH, water='murky', s=1.1)
attach(cb_murky, H.hands['R'], (-0.12, -0.05, 0.05))
# hard hat
HAT = lathe('P_hat', CH, [(0.0, 0.53), (0.25, 0.47), (0.44, 0.3), (0.54, 0.08), (0.62, 0.02), (0.62, 0.0), (0.0, 0.0)],
            (0, 0, 0.18), M['hat'], H.head, seg=32, ol=0.03)
# gayung in hand
GAY = empty('P_gayung', CH)
attach(GAY, H.hands['R'], (0, 0, 0))
lathe('P_gay_cup', CH, [(0.0, -0.1), (0.11, -0.1), (0.13, 0.04), (0.12, 0.04), (0.1, -0.08), (0.0, -0.08)],
      (0.28, 0, 0.02), M['pink'], GAY, seg=20, ol=0.01)
tube('P_gay_h', CH, 0.018, 0.25, (0.0, 0, 0.0), M['pink'], GAY, rot=(0, math.pi / 2, 0), ol=0.006)
GAY_W = lathe('P_gay_w', CH, [(0.0, 0.0), (0.11, 0.0)], (0.28, 0, 0.02), M['water'], GAY, seg=20, ol=0)

PROPS = {'hb': tree_objs(hb), 'yoke': tree_objs(YOKE), 'shovel': tree_objs(SHOVEL), 'cbc': tree_objs(cb_clear),
         'cbm': tree_objs(cb_murky), 'hat': [HAT] + list(HAT.children), 'gay': tree_objs(GAY)}
for k_, objs in PROPS.items():
    vis(objs, 0, False)

def prop_on(key, f0, f1):
    vis(PROPS[key], f0, True)
    vis(PROPS[key], f1, False)

def hero_at(f, loc, rz):
    H.move(f, loc, rz, 'CONSTANT')

# ======================================================================= SHOTS
cams = {}

def SHOT(name, keys, lens=35, dof=None, interp='BEZIER', sun_side=1, elev=48, energy=3.2, scol='#FFF4E0',
         sky=('#4DB3F2', '#D2F1FF', '#BFD8EE'), amb=0.30):
    f0, f1 = SH[name]
    cam, tgt = shot(name, CK, f0, f1 - 1, keys, lens, dof, interp)
    cams[name] = (cam, tgt)
    sun_key(SUN, f0, keys[0][1], keys[0][2], sun_side, elev, energy, scol)
    world_key(f0, *sky, strength=amb)
    return cam, tgt

NORMAL_SKY = ('#4DB3F2', '#D2F1FF', '#BFD8EE')
HOT_SKY = ('#5BB6F0', '#FFF2C8', '#FFE2B8')
DRY_SKY = ('#F0A040', '#FFE1A0', '#FFD49A')
INDOOR = ('#BFE8F5', '#EAF8FC', '#E2F2F8')

# ---------------- S01 house, empty bucket, crane reveal
f0, f1 = SH['S01']
hero_at(f0, (2.6, -1.5, 0), 0.35)
H.stand(f0, la=Char.arm_down(-1), ra=((0.62, -0.05, 0.72), (0.55, -0.1, 0.42)))
H.expr(f0, 'normal', 'sad', 'flat')
H.head_rot(f0, (0, 0, 0), 'BEZIER')
H.head_rot(f0 + 30, (0, 0, 0))
H.head_rot(f0 + 45, (0.05, 0, -0.55))
H.head_rot(f1 - 1, (0.05, 0, -0.6))
H.blink(f0 + 22)
prop_on('hb', f0, f1)
vis(hb_w, 0, False)
SHOT('S01', [(0.0, (3.7, -4.4, 1.45), (2.55, -1.3, 1.25), 34), (1.0, (-3.0, -11.5, 9.5), (6.0, 24.0, 0.0), 22)])

# ---------------- S02 walking with yoke (3/4 front tracking)
f0, f1 = SH['S02']
hero_at(f0, (8.0, 16.0, 0), math.pi)
pole_hand = ((0.62, -0.25, 0.95), (0.5, -0.55, 1.33))
H.walk(f0, f1 - 1, (8.0, 16.0, 0), (8.0, 19.6, 0), cadence=1.8, step=0.3, ra=pole_hand)
H.expr(f0, 'normal', 'angry', 'flat')
prop_on('yoke', f0, f1)
for (hang, yw) in YB:
    vis(yw, f0, False)
for f in range(f0, f1, 4):
    K(YOKE, 'rotation_euler', f, (0.06 * math.sin(f * 0.45), 0, 0), 'BEZIER')
SHOT('S02', [(0.0, (8.0 - 2.5, 16.0 - 3.6 + 7.2, 1.35), (8.0, 16.5, 1.0), 30),
             (1.0, (8.0 - 2.0, 19.6 - 3.0 + 6.4, 1.3), (8.0, 20.0, 1.05), 32)], interp='LINEAR', sun_side=-1,
     energy=3.6, scol='#FFE2B0', sky=HOT_SKY)

# ---------------- S03 drone over long path
f0, f1 = SH['S03']
hero_at(f0, (8.0, 27.0, 0), math.pi)
H.walk(f0, f1 - 1, (8.0, 27.0, 0), (8.0, 30.8, 0), cadence=1.8, step=0.3, ra=pole_hand)
prop_on('yoke', f0, f1)
for (hang, yw) in YB:
    vis(yw, f0, False)
SHOT('S03', [(0.0, (11.0, 20.0, 14.0), (7.6, 34.0, 0.0), 24), (1.0, (10.5, 24.0, 13.5), (7.4, 38.0, 0.0), 24)],
     interp='LINEAR', energy=3.6, scol='#FFE2B0', sky=HOT_SKY)

# ---------------- S04 river: dip bucket
f0, f1 = SH['S04']
hero_at(f0, (6.2, 59.75, 0.06), math.pi)
crouch_legs = (((-0.22, -0.55, 0.75), (-0.2, 0.05, 0.1)), ((0.22, -0.55, 0.75), (0.2, 0.05, 0.1)))
H.pose(f0, ((-0.5, -0.5, 0.6), (-0.25, -0.95, 0.2)), ((0.5, -0.5, 0.6), (0.15, -0.95, 0.15)), *crouch_legs, bob=-0.55, lean=0.45)
H.pose(f0 + 13, ((-0.5, -0.6, 0.3), (-0.25, -1.15, -0.25)), ((0.5, -0.6, 0.3), (0.15, -1.15, -0.3)), *crouch_legs, bob=-0.7, lean=0.75)
H.pose(f0 + 26, ((-0.5, -0.5, 0.7), (-0.25, -0.9, 0.35)), ((0.5, -0.5, 0.7), (0.15, -0.9, 0.3)), *crouch_legs, bob=-0.5, lean=0.4)
H.expr(f0, 'normal', 'neutral', 'smile')
H.expr(f0 + 16, 'happy', 'up', 'grin')
prop_on('hb', f0, f1)
vis(hb_w, f0, False)
vis(hb_w, f0 + 16, True)
# splash droplets + ripple
SPL = Vector((6.15, 60.25, 0.05))
for i in range(9):
    d = ball(f'A_spl{i}', CA, 0.05, tuple(SPL), M['drop'], ol=0.008, seg=10, ring=6)
    a = 2 * math.pi * i / 9
    vis(d, 0, False); vis(d, f0 + 12, True); vis(d, f0 + 26, False)
    K(d, 'location', f0 + 12, tuple(SPL), 'LINEAR')
    K(d, 'location', f0 + 17, tuple(SPL + Vector((0.35 * math.cos(a), 0.35 * math.sin(a), 0.55 + 0.15 * (i % 3)))), 'LINEAR')
    K(d, 'location', f0 + 25, tuple(SPL + Vector((0.6 * math.cos(a), 0.6 * math.sin(a), 0.0))), 'LINEAR')
    K(d, 'scale', f0 + 12, (1, 1, 1)); K(d, 'scale', f0 + 25, (0.3, 0.3, 0.3))
ripple = lathe('A_ripple', CA, [(1.0 + 0.04 * math.cos(t), 0.02 * math.sin(t)) for t in [2 * math.pi * i / 6 for i in range(6)]],
               tuple(SPL), M['glow_white'], seg=32, closed=True, ol=0)
vis(ripple, 0, False); vis(ripple, f0 + 12, True); vis(ripple, f1, False)
K(ripple, 'scale', f0 + 12, (0.1, 0.1, 1), 'LINEAR'); K(ripple, 'scale', f1, (0.9, 0.9, 1), 'LINEAR')
SHOT('S04', [(0.0, (4.0, 62.9, 0.85), (6.1, 59.9, 0.55), 26), (1.0, (4.3, 62.4, 0.8), (6.1, 59.9, 0.5), 27)],
     interp='LINEAR', sun_side=1, energy=3.4, scol='#FFE9C2', sky=HOT_SKY)

# ---------------- S05 tired close-up with full buckets
f0, f1 = SH['S05']
hero_at(f0, (8.0, 24.0, 0), 0.0)
for f in range(f0, f1, 4):
    ph = (f - f0) * 2 * math.pi / 8.0
    H.pose(f, ((-0.55, -0.5, 1.4), (-0.18, -0.55, 2.02 + 0.04 * math.sin(ph * 0.5))), ((0.8, 0.0, 0.8), (0.42, -0.12, 0.5)),
           Char.leg_stand(-1, 0.2), Char.leg_stand(1, 0.2), bob=-0.06 + 0.05 * math.sin(ph), lean=0.1 + 0.03 * math.sin(ph),
           interp='BEZIER')
for i, dx in enumerate((-0.75, 0.75)):
    gb, gw = bucket(f'A_gbucket{i}', CA, water='water', s=0.95)
    gb.location = (8.0 + dx, 24.25, 0.5)
    show(tree_objs(gb), f0, f1)
H.expr(f0, 'tired', 'sad', 'open')
H.head_rot(f0, (0.12, 0.08, 0.0))
H.head_rot(f0 + 18, (0.15, -0.05, 0.0))
H.head_rot(f1 - 1, (0.05, 0.12, 0.1))
# sweat drops
for i, (u, v) in enumerate(((0.33, 0.12), (-0.36, 0.02))):
    sd = ball(f'H_sweat{i}', CH, 0.05, (0, 0, 0), M['drop'], H.head, scale=(0.8, 0.5, 1.3), ol=0.012, seg=12, ring=8)
    sd.visible_shadow = False
    p0 = fpt(u, v, 0.03)
    p1 = fpt(u * 1.05, v - 0.3, 0.03)
    vis(sd, 0, False); vis(sd, f0, True); vis(sd, f1, False)
    K(sd, 'location', f0 + i * 8, tuple(p0), 'BEZIER')
    K(sd, 'location', f1 - 2, tuple(p1), 'BEZIER')
SHOT('S05', [(0.0, (8.45, 22.35, 1.63), (8.0, 24.0, 1.52), 40), (1.0, (8.33, 22.7, 1.6), (8.0, 24.0, 1.54), 42)],
     dof=2.0, interp='LINEAR', sun_side=1, energy=3.6, scol='#FFE2B0', sky=HOT_SKY)

# ---------------- S06 digging (yard)
f0, f1 = SH['S06']
dig_pos = (bx(-3.0 + 0.78), 0.55, 0)
hero_at(f0, dig_pos, face_dir(-0.78, -0.55))
H.expr(f0, 'normal', 'up', 'smile')
H.expr(f0 + 30, 'normal', 'angry', 'grin')
prop_on('shovel', f0, SH['S07'][1])
cyc = 19
DIRT_TOSSES = []
f = f0
while f + 13 < f1:
    # A: blade into hole, B: lift, C: toss to the left
    H.pose(f, ((-0.4, -0.55, 0.55), (-0.05, -0.75, 0.35)), ((0.35, -0.6, 0.45), (0.0, -0.7, 0.0)),
           Char.leg_stand(-1, 0.22), Char.leg_stand(1, 0.22), bob=-0.12, lean=0.42)
    K(SHOVEL, 'rotation_euler', f, (math.radians(-25), 0, 0))
    H.pose(f + 7, ((-0.4, -0.5, 0.8), (-0.05, -0.65, 0.8)), ((0.35, -0.55, 0.7), (0.0, -0.6, 0.45)),
           Char.leg_stand(-1, 0.22), Char.leg_stand(1, 0.22), bob=-0.04, lean=0.18)
    K(SHOVEL, 'rotation_euler', f + 7, (math.radians(-80), 0, 0))
    H.pose(f + 13, ((-0.6, -0.3, 0.95), (-0.45, -0.45, 1.05)), ((0.2, -0.55, 0.85), (-0.25, -0.6, 0.75)),
           Char.leg_stand(-1, 0.22), Char.leg_stand(1, 0.22), bob=0.0, lean=0.05)
    K(SHOVEL, 'rotation_euler', f + 13, (math.radians(-95), 0, math.radians(60)))
    DIRT_TOSSES.append(f + 13)
    f += cyc
for ft in DIRT_TOSSES:
    vis(SH_DIRT, ft - 6, True)
    vis(SH_DIRT, ft, False)
vis(SH_DIRT, 0, False)
vis(SH_DIRT, f0, True)
show(dirt_pile, f0, SH['S12'][1])
K(dirt_pile, 'scale', f0, (0.6, 0.45, 0.3), 'LINEAR')
K(dirt_pile, 'scale', SH['S07'][0], (1.2, 0.9, 0.55), 'LINEAR')
K(shaft, 'scale', 0, (1, 1, 0.06), 'CONSTANT')
K(shaft, 'scale', f0, (1, 1, 0.06), 'LINEAR')
K(shaft, 'scale', f1 - 1, (1, 1, 0.4), 'CONSTANT')
K(shaft, 'scale', SH['S07'][0], (1, 1, 1.0), 'CONSTANT')
show([sw_clear], SH['S07'][0], SH['S12'][0])
show([sw_murky], SH['S12'][0], END)
show([hole_top], f0, END)
SHOT('S06', [(0.0, (bx(-1.2), -4.3, 1.55), (bx(-2.6), 0.4, 0.35), 30), (1.0, (bx(-2.1), -3.8, 1.3), (bx(-2.75), 0.35, 0.25), 30)],
     interp='LINEAR', sun_side=1)

# ---------------- S07 cutaway 5 m
f0, f1 = SH['S07']
hero_at(f0, (bx(-3.0 + 1.0), 0.7, 0), face_dir(-0.6, -0.8))
H.stand(f0, la=((-0.55, -0.2, 0.7), (-0.4, -0.45, 0.45)), ra=((0.4, -0.45, 0.55), (0.1, -0.6, 0.35)), lean=0.25, bob=-0.03)
K(SHOVEL, 'rotation_euler', f0, (math.radians(-15), 0, 0), 'CONSTANT')
H.expr(f0, 'happy', 'up', 'grin')
H.head_rot(f0, (0.35, 0, 0))
show(tree_objs(DIM), f0, f1)
K(dim_line, 'scale', f0 + 3, (1, 1, 0.01), 'BEZIER'); K(dim_line, 'scale', f0 + 20, (1, 1, 1), 'BEZIER')
K(tip_bot, 'location', f0 + 3, (0, 0, -0.3), 'BEZIER'); K(tip_bot, 'location', f0 + 20, (0, 0, -4.75), 'BEZIER')
K(dim_txt, 'scale', f0, (0.001, 0.001, 0.001), 'CONSTANT')
K(dim_txt, 'scale', f0 + 14, (0.001, 0.001, 0.001), 'BACK'); K(dim_txt, 'scale', f0 + 22, (1, 1, 1), 'BEZIER')
K(sw_clear, 'scale', f0, (1, 1, 0.75))
SHOT('S07', [(0.0, (bx(-2.2), -5.4, 0.9), (bx(-3.0), 0.0, 0.0), 28), (0.55, (bx(-2.5), -6.6, -2.4), (bx(-3.1), 0.0, -2.6), 26),
             (1.0, (bx(-2.6), -6.9, -3.3), (bx(-3.1), 0.0, -3.4), 26)], sun_side=1, elev=40)

# ---------------- S08 celebration at the finished well
f0, f1 = SH['S08']
show(tree_objs(WELL), f0, END)
hero_at(f0, (bx(-3.0 + 1.25), 0.95, 0), face_dir(-0.25, -1.0))
for k_ in range(4):
    fa = f0 + k_ * 11
    H.pose(fa, Char.arm_up(-1, 0.85), Char.arm_up(1, 0.85), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
    H.move(fa, (bx(-1.75), 0.95, 0.0), None, 'BEZIER')
    H.move(fa + 5, (bx(-1.75), 0.95, 0.38), None, 'BEZIER')
    H.pose(fa + 5, ((-0.8, 0, 1.6), (-0.65, -0.1, 2.35)), ((0.8, 0, 1.6), (0.65, -0.1, 2.35)),
           ((-0.25, -0.2, 1.1), (-0.22, 0.1, 0.35)), ((0.25, -0.2, 1.1), (0.22, 0.1, 0.35)), bob=0.05)
H.move(f1 - 3, (bx(-1.75), 0.95, 0.0), None, 'BEZIER')
H.pose(f1 - 3, Char.arm_up(-1, 0.85), Char.arm_up(1, 0.85), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.expr(f0, 'happy', 'up', 'grin')
H.head_rot(f0, (-0.1, 0, 0))
SHOT('S08', [(0.0, (bx(-0.9), -3.6, 1.35), (bx(-2.0), 0.8, 1.15), 28), (1.0, (bx(-1.2), -2.8, 1.3), (bx(-2.0), 0.8, 1.2), 30)],
     interp='LINEAR', sun_side=1)

# ---------------- S09 bucket of clear water
f0, f1 = SH['S09']
hero_at(f0, (bx(-1.75), 0.95, 0), face_dir(-0.3, -1.0))
hold_lo = (((-0.62, -0.3, 0.55), (-0.25, -0.65, 0.35)), ((0.62, -0.3, 0.55), (0.25, -0.65, 0.35)))
hold_hi = (((-0.62, -0.45, 0.85), (-0.25, -0.75, 0.85)), ((0.62, -0.45, 0.85), (0.25, -0.75, 0.85)))
H.pose(f0, *hold_lo, Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.pose(f0 + 16, *hold_hi, Char.leg_stand(-1), Char.leg_stand(1), bob=0.02)
H.pose(f1 - 1, *hold_hi, Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.expr(f0, 'normal', 'up', 'smile')
H.expr(f0 + 14, 'happy', 'up', 'grin')
H.head_rot(f0, (0.2, 0, 0)); H.head_rot(f0 + 16, (-0.05, 0, 0.1))
prop_on('cbc', f0, f1)
SHOT('S09', [(0.0, (bx(-1.45), -1.05, 1.25), (bx(-1.8), 0.85, 1.2), 32), (1.0, (bx(-1.5), -0.72, 1.32), (bx(-1.8), 0.85, 1.25), 33)],
     dof=2.8, interp='LINEAR', sun_side=1)

# ---------------- S10 dry season
f0, f1 = SH['S10']
show(B_dry, f0, SH['S13'][0])
show(B_grass, 0, f0)
vis(B_grass, SH['S13'][0], True)
show(B_sun, f0, SH['S13'][0])
show(tree_objs(B_wilt), f0, SH['S13'][0])
hero_at(f0, (bx(-1.7), 1.1, 0), face_dir(0.2, -1.0))
for f in range(f0, f1 + 1, 5):
    up = (f - f0) // 5 % 2 == 0
    H.pose(f, ((-0.75, -0.2, 1.25), (-0.55, -0.45, 1.75 if up else 1.55)), Char.arm_down(1), Char.leg_stand(-1), Char.leg_stand(1),
           bob=-0.05, lean=0.1, interp='BEZIER')
H.expr(f0, 'tired', 'sad', 'open')
for i, (u, v) in enumerate(((0.34, 0.1), (-0.35, 0.05), (0.2, 0.3))):
    sd = ball(f'H_sweatB{i}', CH, 0.05, (0, 0, 0), M['drop'], H.head, scale=(0.8, 0.5, 1.3), ol=0.012, seg=12, ring=8)
    sd.visible_shadow = False
    vis(sd, 0, False); vis(sd, f0, True); vis(sd, f1, False)
    K(sd, 'location', f0 + i * 10, tuple(fpt(u, v, 0.03)), 'BEZIER')
    K(sd, 'location', f1 - 2, tuple(fpt(u * 1.05, v - 0.3, 0.03)), 'BEZIER')
SHOT('S10', [(0.0, (bx(-0.6), -3.6, 0.95), (bx(-2.0), 1.0, 1.5), 28), (1.0, (bx(-0.9), -2.9, 0.95), (bx(-1.95), 1.0, 1.55), 30)],
     interp='LINEAR', sun_side=-1, elev=35, energy=3.9, scol='#FFC978', sky=DRY_SKY, amb=0.33)

# ---------------- S11 water level drops (cutaway)
f0, f1 = SH['S11']
K(sw_clear, 'scale', f0 + 5, (1, 1, 0.75), 'BEZIER')
K(sw_clear, 'scale', f1 - 6, (1, 1, 0.14), 'BEZIER')
show(tree_objs(ARROW_DN), f0, f1)
for k_ in range(4):
    K(ARROW_DN, 'location', f0 + k_ * 14, (bx(-1.95), -0.1, -3.7), 'BEZIER')
    K(ARROW_DN, 'location', f0 + k_ * 14 + 7, (bx(-1.95), -0.1, -4.3), 'BEZIER')
SHOT('S11', [(0.0, (bx(-2.4), -4.2, -3.0), (bx(-3.0), 0.0, -3.9), 30), (1.0, (bx(-2.5), -3.6, -3.7), (bx(-3.0), 0.0, -4.5), 32)],
     interp='LINEAR', sun_side=1, elev=40, energy=3.9, scol='#FFC978', sky=DRY_SKY, amb=0.33)

# ---------------- S12 murky bucket
f0, f1 = SH['S12']
K(sw_murky, 'scale', f0, (1, 1, 0.14), 'CONSTANT')
hero_at(f0, (bx(-1.75), 0.95, 0), face_dir(-0.3, -1.0))
hold_mid = (((-0.62, -0.4, 0.6), (-0.25, -0.85, 0.5)), ((0.62, -0.4, 0.6), (0.25, -0.85, 0.5)))
H.pose(f0, *hold_mid, Char.leg_stand(-1), Char.leg_stand(1), bob=0.0, lean=0.0)
H.pose(f0 + 12, *hold_mid, Char.leg_stand(-1), Char.leg_stand(1), bob=0.0, lean=-0.2)
H.pose(f1 - 1, *hold_mid, Char.leg_stand(-1), Char.leg_stand(1), bob=0.0, lean=-0.22)
H.expr(f0, 'normal', 'neutral', 'flat')
H.expr(f0 + 10, 'wide', 'angry', 'wavy')
for k_, f in enumerate(range(f0 + 12, f1, 5)):
    H.head_rot(f, (-0.1, 0, 0.12 * (1 if k_ % 2 else -1)))
prop_on('cbm', f0, f1)
SHOT('S12', [(0.0, (bx(-1.5), -1.0, 1.8), (bx(-1.85), 0.7, 1.0), 32), (1.0, (bx(-1.55), -0.72, 1.75), (bx(-1.85), 0.7, 1.05), 33)],
     dof=2.8, interp='LINEAR', sun_side=1, energy=3.9, scol='#FFC978', sky=DRY_SKY, amb=0.33)

# ---------------- S13 drill rig working
f0, f1 = SH['S13']
show(tree_objs(RIG) + [ROD] + tree_objs(BIT), f0, SH['S15'][0])
show(BORE, f0, END)
hero_at(f0, (bx(0.35), 1.0, 0), face_dir(0.35, -1.0))
H.pose(f0, ((-0.7, -0.3, 1.0), (-0.85, -0.75, 1.35)), Char.arm_down(1), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.pose(f1 - 1, ((-0.7, -0.3, 1.05), (-0.9, -0.8, 1.45)), ((0.6, 0, 0.75), (0.55, -0.1, 0.35)), Char.leg_stand(-1),
       Char.leg_stand(1), bob=0.0)
H.expr(f0, 'normal', 'up', 'grin')
H.expr(f0 + 40, 'happy', 'up', 'grin')
prop_on('hat', f0, SH['S19'][0])
K(BORE, 'scale', 0, (1, 1, 0.01), 'CONSTANT')
K(BORE, 'scale', f0, (1, 1, 0.01), 'LINEAR'); K(BORE, 'scale', f1 - 1, (1, 1, 0.8), 'LINEAR')
for f in range(f0, SH['S14'][1], 2):
    j = 0.03 if (f // 2) % 2 else -0.03
    K(RIG.children[0] if False else bpy.data.objects['B_rigmotor'], 'location', f, (1.7 + j * 0.5, 1.2, 0.0 + abs(j) * 0.6), 'LINEAR')
# rod/bit depth curve: depth(f)
def depth_at(f):
    a, b = SH['S13'][0], SH['S14'][1]
    if f <= SH['S13'][1]:
        return 0.8 * (f - a) / (SH['S13'][1] - a)
    t = (f - SH['S14'][0]) / (SH['S14'][1] - SH['S14'][0])
    t = max(0.0, min(1.0, t))
    return 0.8 + (10.6 - 0.8) * (t * t * (3 - 2 * t))
for f in list(range(SH['S13'][0], SH['S14'][1], 3)) + [SH['S14'][1] - 1]:
    d = depth_at(f)
    K(ROD, 'scale', f, (1, 1, 3.9 + d), 'LINEAR')
    K(BIT, 'location', f, (DX, -0.05, -d), 'LINEAR')
    K(BIT, 'rotation_euler', f, (0, 0, f * 0.9), 'LINEAR')
    K(ROD, 'rotation_euler', f, (math.pi, 0, f * 0.9), 'LINEAR')
    if f >= SH['S14'][0]:
        K(BORE, 'scale', f, (1, 1, d + 0.5), 'LINEAR')
# exhaust puffs
for i in range(8):
    p = ball(f'B_puff{i}', CB, 0.12, (DX + 2.1, 1.0, 1.55), M['cloud'], ol=0.012, seg=10, ring=6)
    fs = f0 + i * 9
    vis(p, 0, False); vis(p, fs, True); vis(p, fs + 22, False)
    K(p, 'location', fs, (DX + 2.1, 1.0, 1.55), 'LINEAR'); K(p, 'location', fs + 22, (DX + 2.4, 1.2, 2.8), 'LINEAR')
    K(p, 'scale', fs, (0.4, 0.4, 0.4), 'LINEAR'); K(p, 'scale', fs + 22, (2.0, 2.0, 2.0), 'LINEAR')
SHOT('S13', [(0.0, (bx(0.5), -4.8, 0.6), (bx(1.3), 0.6, 2.0), 22), (1.0, (bx(0.8), -4.0, 0.7), (bx(1.35), 0.6, 2.05), 23)],
     interp='LINEAR', sun_side=1, elev=50)

# ---------------- S14 drilling down (cutaway follow)
f0, f1 = SH['S14']
keys = []
for k_ in range(6):
    fr = k_ / 5
    f = f0 + fr * (f1 - 1 - f0)
    d = depth_at(f)
    keys.append((fr, (DX + 0.9, -5.6, -d + 0.9), (DX + 0.0, 0.0, -d - 0.2), 28))
SHOT('S14', keys, interp='LINEAR', sun_side=1, elev=40)
aq = HANDLES['L_aq']['emission']
K(aq.inputs['Strength'], 'default_value', 0, 1.0, 'CONSTANT')
K(aq.inputs['Strength'], 'default_value', f1 - 12, 1.0, 'BEZIER')
K(aq.inputs['Strength'], 'default_value', f1 - 2, 1.35, 'BEZIER')

# ---------------- S15 insert pipe
f0, f1 = SH['S15']
show(tree_objs(PIPE), f0, END)
K(PIPE, 'location', f0, (DX, -0.1, 1.9), 'BEZIER')
K(PIPE, 'location', f1 - 4, (DX, -0.1, 0.5), 'BEZIER')
hero_at(f0, (DX + 0.33, 0.32, 0), face_dir(-0.33, -0.42))
H.pose(f0, ((-0.6, -0.5, 1.6), (-0.1, -1.05, 2.25)), ((0.6, -0.5, 1.4), (0.08, -1.05, 1.95)), Char.leg_stand(-1, 0.2),
       Char.leg_stand(1, 0.2), bob=0.0, lean=0.0)
H.pose(f1 - 4, ((-0.55, -0.6, 0.3), (-0.1, -1.0, -0.4)), ((0.55, -0.6, 0.2), (0.08, -1.0, -0.65)), Char.leg_stand(-1, 0.25),
       Char.leg_stand(1, 0.25), bob=-0.3, lean=0.3)
H.expr(f0, 'normal', 'angry', 'smile')
SHOT('S15', [(0.0, (DX + 1.9, -2.9, 1.55), (DX + 0.15, 0.2, 1.1), 28), (1.0, (DX + 1.6, -2.4, 1.3), (DX + 0.15, 0.2, 0.8), 30)],
     interp='LINEAR', sun_side=-1)

# ---------------- S16 pipe reaches aquifer
f0, f1 = SH['S16']
for i, b_ in enumerate(BUBBLES):
    vis(b_, 0, False); vis(b_, f0 + 8, True); vis(b_, f1, False)
    st = f0 + 8 + (i * 3) % 20
    K(b_, 'location', st, (DX + random.uniform(-0.7, 0.7), -0.08, -11.2), 'LINEAR')
    K(b_, 'location', st + 26, (DX + random.uniform(-0.3, 0.3), -0.08, -9.4), 'LINEAR')
K(aq.inputs['Strength'], 'default_value', f0 + 10, 1.35, 'BEZIER')
K(aq.inputs['Strength'], 'default_value', f0 + 25, 1.6, 'BEZIER')
SHOT('S16', [(0.0, (DX + 1.2, -5.4, -2.5), (DX, 0.0, -3.2), 28), (1.0, (DX + 1.3, -5.0, -9.4), (DX, 0.0, -10.2), 28)],
     sun_side=1, elev=40)

# ---------------- S17 confused: only a drip
f0, f1 = SH['S17']
hero_at(f0, (DX + 0.55, 0.55, 0), face_dir(-0.35, -1.0))
H.pose(f0, Char.arm_down(-1), ((0.75, -0.1, 1.5), (0.42, -0.25, 2.25)), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
for k_, f in enumerate(range(f0 + 6, f1, 6)):
    H.pose(f, Char.arm_down(-1), ((0.75, -0.1, 1.5), (0.42 + (0.05 if k_ % 2 else -0.04), -0.25, 2.25)), None, None)
H.expr(f0, 'normal', 'sad', 'flat')
H.expr(f0 + 30, 'wide', 'sad', 'wavy')
H.head_rot(f0, (0, 0.18, 0)); H.head_rot(f1 - 1, (0, 0.22, 0.1))
show(tree_objs(QMARK), f0, f1)
QMARK.location = (DX + 0.3, 0.45, 2.05)
K(QMARK, 'scale', f0, (0.001, 0.001, 0.001), 'CONSTANT')
K(QMARK, 'scale', f0 + 12, (0.001, 0.001, 0.001), 'BACK'); K(QMARK, 'scale', f0 + 20, (1, 1, 1), 'BEZIER')
for k_, f in enumerate(range(f0 + 20, f1, 8)):
    K(QMARK, 'rotation_euler', f, (math.pi / 2, 0.15 * (1 if k_ % 2 else -1), 0), 'BEZIER')
show(DROP, f0, f1)
for rep in range(2):
    s0 = f0 + 14 + rep * 24
    K(DROP, 'location', s0, (DX, -0.1, 0.52), 'BEZIER'); K(DROP, 'scale', s0, (0.2, 0.2, 0.2), 'BEZIER')
    K(DROP, 'scale', s0 + 12, (1, 1, 1.3), 'BEZIER'); K(DROP, 'location', s0 + 12, (DX, -0.1, 0.48), 'BEZIER')
    K(DROP, 'location', s0 + 18, (DX, -0.1, -0.3), 'LINEAR'); K(DROP, 'scale', s0 + 18, (0.01, 0.01, 0.01), 'CONSTANT')
SHOT('S17', [(0.0, (DX - 0.25, -2.1, 1.1), (DX + 0.3, 0.3, 1.1), 30), (1.0, (DX - 0.15, -1.75, 1.12), (DX + 0.3, 0.3, 1.12), 31)],
     dof=4.0, interp='LINEAR', sun_side=1)

# ---------------- S18 wide: pipe vs house
f0, f1 = SH['S18']
hero_at(f0, (DX + 0.6, 0.6, 0), face_dir(0.3, -1.0))
H.stand(f0, la=((-0.75, -0.2, 0.75), (-0.85, -0.45, 0.95)), ra=((0.75, -0.2, 0.75), (0.85, -0.45, 0.95)))
H.expr(f0, 'normal', 'sad', 'frown')
for i, d in enumerate(DASH):
    show(d, f0 + 4 + i * 2, f1)
    K(d, 'scale', f0 + 4 + i * 2, (0.01, 0.01, 0.01), 'BACK'); K(d, 'scale', f0 + 9 + i * 2, (1, 1, 1), 'BEZIER')
show(tree_objs(XMARK), f0 + 30, f1)
K(XMARK, 'scale', f0 + 30, (0.01, 0.01, 0.01), 'BACK'); K(XMARK, 'scale', f0 + 37, (1, 1, 1), 'BEZIER')
for k_, f in enumerate(range(f0 + 37, f0 + 50, 3)):
    K(XMARK, 'rotation_euler', f, (0, 0, 0.12 * (1 if k_ % 2 else -1)), 'LINEAR')
K(XMARK, 'rotation_euler', f0 + 52, (0, 0, 0), 'BEZIER')
SHOT('S18', [(0.0, (bx(3.6), -9.6, 3.4), (bx(5.0), 1.6, 0.8), 26), (1.0, (bx(5.2), -9.0, 3.2), (bx(6.2), 1.6, 0.8), 26)],
     interp='LINEAR', sun_side=1)

# ---------------- S19 pump drops in
f0, f1 = SH['S19']
show(tree_objs(PUMP), f0, END)
K(PUMP, 'location', f0, (bx(3.2), 0.5, 5.0), 'CONSTANT')
K(PUMP, 'location', f0 + 4, (bx(3.2), 0.5, 5.0), 'BOUNCE')
K(PUMP, 'location', f0 + 20, (bx(3.2), 0.5, 0.0), 'BEZIER')
K(PUMP, 'scale', f0 + 14, (1, 1, 1), 'BEZIER'); K(PUMP, 'scale', f0 + 16, (1.18, 1.18, 0.78), 'BEZIER')
K(PUMP, 'scale', f0 + 22, (1, 1, 1), 'BEZIER')
for obj, st, ln in ((CONN_IN, f0 + 24, 10), (OUT_PIPE, f0 + 30, 22)):
    show(obj, st, END)
    K(obj.data, 'bevel_factor_end', st, 0.0, 'BEZIER'); K(obj.data, 'bevel_factor_end', st + ln, 1.0, 'BEZIER')
hero_at(f0, (bx(1.15), 0.85, 0), face_dir(0.25, -1.0))
H.pose(f0, Char.arm_down(-1), Char.arm_down(1), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.pose(f0 + 24, Char.arm_down(-1), ((0.9, -0.3, 1.2), (1.35, -0.55, 1.35)), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.pose(f1 - 1, Char.arm_down(-1), ((0.9, -0.3, 1.25), (1.4, -0.55, 1.45)), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.expr(f0, 'wide', 'up', 'open')
H.expr(f0 + 22, 'happy', 'up', 'grin')
SHOT('S19', [(0.0, (bx(1.7), -4.3, 1.55), (bx(2.2), 0.5, 0.85), 26), (1.0, (bx(1.9), -3.6, 1.45), (bx(2.3), 0.5, 0.8), 27)],
     interp='LINEAR', sun_side=1)

# ---------------- S20 water flows up (cutaway crane)
f0, f1 = SH['S20']
show([PIPE_FLOW, CONN_IN_F, OUT_FLOW], f0, END)
vis(CONN_IN, f0 + 62, False); vis(OUT_PIPE, f0 + 95, False)
K(PIPE_FLOW, 'scale', f0, (1, 1, 0.05), 'BEZIER'); K(PIPE_FLOW, 'scale', f0 + 55, (1, 1, 1), 'BEZIER')
K(CONN_IN_F.data, 'bevel_factor_end', f0 + 50, 0.0, 'BEZIER'); K(CONN_IN_F.data, 'bevel_factor_end', f0 + 62, 1.0, 'BEZIER')
K(OUT_FLOW.data, 'bevel_factor_end', f0 + 62, 0.0, 'BEZIER'); K(OUT_FLOW.data, 'bevel_factor_end', f0 + 95, 1.0, 'BEZIER')
for f in range(f0, END, 2):
    K(PUMP, 'location', f, (bx(3.2) + (0.008 if (f // 2) % 2 else -0.008), 0.5, 0.0), 'LINEAR')
hero_at(f0, (bx(1.15), 0.85, 0), face_dir(0.25, -1.0))
H.pose(f0, Char.arm_down(-1), ((0.9, -0.3, 1.25), (1.4, -0.55, 1.45)), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.expr(f0, 'happy', 'up', 'grin')
SHOT('S20', [(0.0, (DX + 1.4, -5.2, -9.6), (DX, 0.0, -10.2), 28), (0.55, (DX + 1.9, -6.4, -2.0), (DX + 0.3, 0.0, -1.4), 28),
             (1.0, (bx(5.3), -7.6, 1.8), (bx(5.4), 1.2, 0.4), 26)], sun_side=1, elev=42)

# ---------------- S21 bathroom: faucet fills the bak mandi
f0, f1 = SH['S21']
K(BATH, 'scale', 0, (1, 1, 0.5), 'CONSTANT')
K(BATH, 'scale', f0, (1, 1, 0.5), 'LINEAR'); K(BATH, 'scale', SH['S22'][1], (1, 1, 0.94), 'LINEAR')
K(STREAM, 'scale', f0, (1, 1, 1.26 - 0.52), 'LINEAR'); K(STREAM, 'scale', SH['S22'][1], (1, 1, 1.26 - 0.96), 'LINEAR')
K(SPLASH, 'location', f0, (TUBX + 0.2, 1.97, 0.52), 'LINEAR'); K(SPLASH, 'location', SH['S22'][1], (TUBX + 0.2, 1.97, 0.96), 'LINEAR')
K(GAYUNG_F, 'location', f0, (TUBX - 0.35, TUBY - 0.1, 0.55), 'LINEAR'); K(GAYUNG_F, 'location', SH['S22'][1], (TUBX - 0.35, TUBY - 0.1, 0.99), 'LINEAR')
for f in range(f0, SH['S22'][1], 4):
    s_ = 1.0 + 0.25 * ((f // 4) % 2)
    K(SPLASH, 'scale', f, (s_, s_, 1), 'LINEAR')
SHOT('S21', [(0.0, (cx(1.55), -0.55, 3.15), (TUBX, 1.85, 0.6), 28), (1.0, (cx(1.3), 0.05, 2.8), (TUBX + 0.05, 1.85, 0.65), 30)],
     interp='LINEAR', sun_side=-1, elev=55, sky=INDOOR, amb=0.4)

# ---------------- S22 bathroom celebration
f0, f1 = SH['S22']
hero_at(f0, (cx(-0.75), 1.05, 0), face_dir(0.15, -1.0))
prop_on('gay', f0, f1)
for k_ in range(4):
    fa = f0 + k_ * 15
    H.pose(fa, Char.arm_up(-1, 0.8), ((0.85, -0.1, 1.2), (0.7, -0.3, 1.5)), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
    H.pose(fa + 7, Char.arm_up(-1, 0.85), ((0.85, -0.1, 1.6), (0.65, -0.2, 2.3)), Char.leg_stand(-1), Char.leg_stand(1), bob=0.06)
H.expr(f0, 'happy', 'up', 'grin')
for i in range(10):
    d = ball(f'C_spl{i}', CC, 0.045, (0, 0, 0), M['drop'], ol=0.008, seg=10, ring=6)
    st = f0 + 8 + (i % 4) * 15
    org = Vector((cx(-0.75) + 0.35, 0.85, 1.75))
    a = 2 * math.pi * i / 10
    vis(d, 0, False); vis(d, st, True); vis(d, st + 14, False)
    K(d, 'location', st, tuple(org), 'LINEAR')
    K(d, 'location', st + 6, tuple(org + Vector((0.5 * math.cos(a), -0.2, 0.45 + 0.2 * math.sin(a)))), 'LINEAR')
    K(d, 'location', st + 14, tuple(org + Vector((0.85 * math.cos(a), -0.3, -0.4))), 'LINEAR')
SHOT('S22', [(0.0, (cx(-1.9), -2.3, 1.5), (cx(-0.55), 1.0, 1.15), 30), (1.0, (cx(-0.2), -2.4, 1.45), (cx(-0.55), 1.0, 1.15), 30)],
     sun_side=-1, elev=55, sky=INDOOR, amb=0.4)

# ---------------- S23 hero wide: the whole system
f0, f1 = SH['S23']
hero_at(f0, (bx(1.15), 0.85, 0), face_dir(0.2, -1.0))
H.pose(f0, Char.arm_down(-1), ((0.8, -0.35, 1.1), (0.7, -0.55, 1.6)), Char.leg_stand(-1), Char.leg_stand(1), bob=0.0)
H.pose(f0 + 10, Char.arm_down(-1), ((0.8, -0.35, 1.35), (0.65, -0.6, 2.0)), Char.leg_stand(-1), Char.leg_stand(1), bob=0.04)
H.expr(f0, 'happy', 'up', 'grin')
H.blink(f0 + 60)
K(aq.inputs['Strength'], 'default_value', f0, 1.6, 'CONSTANT')
SHOT('S23', [(0.0, (bx(2.0), -4.3, 1.0), (bx(2.2), 0.6, 0.4), 26), (1.0, (bx(3.0), -13.5, -1.6), (bx(3.0), 0.0, -4.0), 22)],
     sun_side=1, elev=45)

# ======================================================================= finish
n = freeze_boundaries(BOUNDS, [o for o in bpy.data.objects if o.users_collection and o.users_collection[0].name == 'Hero'])
print('FROZEN', n)
sc.camera = cams['S01'][0]
sc.render.filepath = os.path.join(ROOT, 'render', 'frames', 'f_')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'sumur.blend'))
print('SAVED OK objects', len(bpy.data.objects))
