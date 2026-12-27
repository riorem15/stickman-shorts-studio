# build_template.py - starting point for a new short in the rich look: dense textured world, flat outlined characters.
# Copied to produksi/<slug>/blender/build.py by new_project.py. Replace SH, the set and the shots with your shot list.
#   blender -b -P build.py                                   -> <slug>.blend (about 10 s)
#   blender -b <slug>.blend -P preview.py -- 5 60 135 200    -> half-size stills for a contact sheet
# env: SAMPLES (default 24), SLUG (default = folder name)
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bpy
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import rich
rich.sticker_chars()                       # must run before any Char is created
import lib
from lib import *
from rich import *
from mathutils import noise
SLUG = os.environ.get('SLUG', os.path.basename(ROOT) or 'short')
R = random.Random(4)

# ------------------------------------------------------------------ timeline (must match SHOTS in src/data.ts)
SH = {'S01': (0, 160), 'S02': (160, 240)}   # S01 is ONE long take with three camera stations
END = max(v[1] for v in SH.values())
sc = rich_scene(0, END - 1, samples=int(os.environ.get('SAMPLES', '24')))
rich_world()
compositor_bloom(1.0, 6, .25)
W, CH, CK = coll('SetA'), coll('Hero'), coll('Cameras')     # further sets: own collection, far away on X
SUN = sun()

# ------------------------------------------------------------------ set A: forest trail
# 1. shape first: trail centre, trail mask (0 grass .. 1 dirt), height
px = lambda y: .9 * math.sin(y * .22) + .25 * math.sin(y * .6)
CAMP = (px(-.9) + .85, -.9)                 # clearing for the fire
path = lambda x, y: max(0, min(1, max(1.35 - abs(x - px(y)) / .85, 1.9 - math.hypot(x - CAMP[0], y - CAMP[1]) / .55)))
off = lambda x, y: 1 - path(x, y)
nz = lambda x, y, s, o=0: noise.noise(Vector((x * s, y * s, o)))


def hgt(x, y):
    d = max(0, abs(x - px(y)) - 1.0)        # valley: the sides rise away from the trail
    return .10 * nz(x, y, .9) + .03 * nz(x, y, 4, 3) + min(2.6, .045 * d * d) * (.6 + .4 * nz(x, y, .2, 7))


terrain('ground', W, (-16, 16, -24, 42), .14, hgt, path, ground_mat('ground'))

# 2. ground cover in five layers, denser near the action (focus)
WHITE = dict(tint=True, bump=0)             # white base: the colour comes from the palette in spread()
focus = (0, 0, 6.5)
scatter('grass', W, [p_grass(i) for i in range(6)],
        spread(R, 34000, (-13, 13, -6, 32), lambda x, y: off(x, y) ** 2, hgt, (.5, 1.25), 6, ('#86B83C', '#A6CC48', '#6C9C34', '#C2CC5C'), focus=focus),
        pbr('grass', '#FFFFFF', '#E8E8D8', rough=.9, trans=.35, **WHITE), up=.75, shadow=False)
scatter('pebble', W, [p_stone(i) for i in range(5)],
        spread(R, 9000, (-4, 4, -6, 26), lambda x, y: .9 if .05 < path(x, y) < .75 else .30 if path(x, y) else .04, hgt, (.012, .05), 5,
               ('#8C8074', '#A89A86', '#6F675F', '#B7A78C'), tilt=1, focus=focus),
        pbr('stone', '#FFFFFF', '#D8D4CC', rough=.85, tint=True, bump=.4, bump_scale=30))
rock = pbr('rock', '#FFFFFF', '#B9B4AA', rough=.9, tint=True, bump=.6, bump_scale=9, scale=1.4, top='#5E7B33', top_lo=.75)
scatter('rock', W, [p_stone(20 + i, 3) for i in range(4)],
        spread(R, 260, (-12, 12, -5, 30), lambda x, y: off(x, y) * .6, hgt, (.10, .42), 4, ('#8A857E', '#9C9488', '#77736E'), tilt=.4, sink=.25), rock)
leaf = pbr('leaf', '#FFFFFF', rough=.7, trans=.3, **WHITE)
scatter('leaf', W, [p_leaf(i) for i in range(4)],
        spread(R, 5200, (-7, 7, -6, 20), lambda x, y: .75, lambda x, y: hgt(x, y) + .012, (.6, 1.3), 4, ('#C8772B', '#D9A136', '#9A4F22', '#8A8A3A'), tilt=.5, focus=focus), leaf)
scatter('flower', W, [p_flower(i) for i in range(3)],
        spread(R, 1500, (-9, 9, -5, 22), lambda x, y: off(x, y) * (1 if nz(x, y, .5, 9) > .05 else .1), hgt, (.8, 1.6), 3, ('#F4F0E0', '#F2C33C', '#E0668A', '#9A7BE0'), focus=focus),
        pbr('flower', '#FFFFFF', rough=.8, trans=.3, **WHITE))

# 3. trees on every side the camera will see, a few placed by hand as a frame
PINE = ('#3F7A42', '#4F8C46', '#336A44', '#64994A')
pines = spread(R, 420, (-15, 15, 3, 42), lambda x, y: abs(x - px(y)) > 3.0 + .06 * y, hgt, (.75, 1.45), 4, PINE, tilt=.03)
pines += spread(R, 170, (-15, 15, -24, -6.5), lambda x, y: abs(x - px(y)) > 2.6, hgt, (.75, 1.35), 4, PINE, tilt=.03)
for side in (-1, 1):
    for y, d in ((2.2, 3.0), (5.0, 2.8), (-1.5, 3.9)):
        x = px(y) + side * d
        pines.append((x, y, hgt(x, y), 0, 0, R.uniform(0, 6), R.uniform(.9, 1.15), R.randrange(4), *tint(R, *PINE)))
bark = pbr('bark', '#FFFFFF', '#8A7A6A', rough=.95, tint=True, bump=.8, bump_scale=14)
scatter('pines', W, [p_conifer(i) for i in range(4)], pines, pbr('needle', '#FFFFFF', '#DDE6C8', rough=.85, bump=.2, tint=True, trans=.25, scale=4), up=.35)
scatter('trunks', W, [p_trunk(3.65)], [(*t[:7], 0, *tint(R, '#6B4A34', '#57402F')) for t in pines], bark)
autumn = []
for side, y, d in ((-1, 7.5, 3.1), (1, 8.8, 3.3), (1, 12, 3.6), (-1, 13.5, 3.8), (-1, 3.6, 4.2), (1, 18, 4.4), (-1, 21, 4.6)):
    x = px(y) + side * d
    autumn.append((x, y, hgt(x, y), 0, 0, R.uniform(0, 6), R.uniform(.8, 1.1), R.randrange(3), *tint(R, '#E08A2A', '#E8B03A', '#C8552A', '#8FA038')))
scatter('crowns', W, [p_crown(i) for i in range(3)], autumn, pbr('foliage', '#FFFFFF', '#E6E0C8', rough=.8, trans=.4, **WHITE), up=.35)
scatter('ctrunks', W, [p_trunk(2.8, .13)], [(*t[:7], 0, *tint(R, '#7A5A42')) for t in autumn], bark)

# 4. far layers
ridge('far', W, [(-60, 75, 10), (-30, 70, 17), (-8, 72, 24), (4, 74, 33), (18, 72, 21), (40, 70, 15), (70, 76, 11)], 34,
      pbr('mount', '#7C8A9A', '#56616F', rough=.95, scale=.25, bump=1.0, bump_scale=.9, top='#F4F7FA', top_lo=.62), 2)
ridge('near_hill', W, [(-50, 52, 5), (-24, 50, 9), (-6, 51, 6.5), (10, 50, 5.5), (28, 52, 10), (50, 54, 6)], 20,
      pbr('hill', '#4A6B48', '#34503A', rough=1, scale=.5, bump=1.0, bump_scale=2.5), 5)

# 5. readable prop: built from real parts (planks, nails, moss)
wood = pbr('wood', '#9A6A3E', '#6B4527', rough=.85, scale=1.5, bump=.6, bump_scale=22, top='#6F8238', top_lo=.8)
sx = px(2.0) + 1.15
sign = empty('sign', W, (sx, 2.0, hgt(sx, 2.0))); sign.rotation_euler = (0, .03, -.18)
block('post', W, (.09, .08, 1.35), (0, 0, 0), wood, sign, bevel=.012, ol=0)                 # ol=0: no outline on the world
for i, (z, dx) in enumerate(((1.00, 0), (1.18, .02))):
    block(f'plank{i}', W, (.86, .035, .155), (dx, -.06, z), wood, sign, bevel=.012, ol=0, rot=(0, .015 * (-1) ** i, 0))
text_obj('sign_txt', 'JALUR', W, size=.15, mat=flat('ink', '#F3E6C6'), extrude=.004, outline_w=.004, loc=(0, -.10, 1.08), parent=sign)
rivets('nails', W, [(-.30, -.085, 1.05), (.34, -.085, 1.05)], .64, .012, pbr('iron', '#3C3A3A', rough=.4, metal=1), sign)

# ------------------------------------------------------------------ hero: flat sticker, outlined
P = Vector((px(0), 0, hgt(px(0), 0)))
H = Char('hero', CH, P, 0, shirt='#F07A1E', hair='#6A3A22', hair_hi='#A8683C', towel='#D8352B')
K(H.root, 'rotation_euler', 0, (0, 0, .25))
pack = sticker('pack', '#1E8C8C')
B = empty('pack', CH, (0, .50, .78), H.upper)
shell = [block('pk_body', CH, (.86, .42, 1.15), (0, .10, -.42), pack, B, bevel=.12, ol=.03),
         block('pk_pocket', CH, (.62, .16, .42), (0, .36, -.36), sticker('pack2', '#166A6E'), B, bevel=.06, ol=.02)]
tube('pk_roll', CH, .17, .98, (-.49, .10, .86), sticker('roll', '#D9A136'), B, rot=(0, math.pi / 2, 0), ol=.025)
for s in (-1, 1):
    curve_obj(f'strap{s}', [(s * .25, -.08, 1.40), (s * .30, -.30, 1.12), (s * .27, -.36, .74), (s * .20, -.30, .30)], CH, bevel=.034, mat=pack, parent=H.upper, kind='NURBS')

# x-ray beat: swap the shell for a hologram and show what is inside
inside = [block('xr_shell', CH, (.86, .42, 1.15), (0, .10, -.42), xray('xray', lines=9), B, bevel=.12, ol=0),
          tube('in_bag', CH, .15, .66, (-.33, .10, -.22), sticker('bag', '#8E5BD0'), B, rot=(0, math.pi / 2, 0), ol=.02),
          tube('in_water', CH, .095, .42, (-.24, .10, .06), sticker('water', '#3FA9F5'), B, ol=.02),
          tube('in_cap', CH, .05, .07, (-.24, .10, .48), sticker('cap', '#F3E6C6'), B, ol=.015),
          block('in_aid', CH, (.34, .18, .28), (.16, .10, .02), sticker('aid', '#F4F1EC'), B, bevel=.03, ol=.02),
          block('in_aid1', CH, (.20, .02, .06), (.16, .205, .13), flat('aidr', '#E0352B'), B, bevel=0, ol=0),
          block('in_aid2', CH, (.06, .02, .20), (.16, .205, .06), flat('aidr', '#E0352B'), B, bevel=0, ol=0),
          tube('in_lamp', CH, .06, .26, (.16, .10, .42), sticker('lamp', '#F2C21B'), B, ol=.015)]
X0, X1 = 112, SH['S01'][1]
vis_range(inside, X0, X1); vis(shell, 0, True); vis(shell, X0, False); vis(shell, X1, True)

# ------------------------------------------------------------------ S01: one unbroken take, front -> low side -> behind the pack
f0, f1 = SH['S01']
cam, _ = take('S01', CK, [(0, (px(-4.6) + .5, -4.6, 1.05), (.12, .4, .86), 30),
                          (52, (-1.5, -2.4, .55), (.05, .2, .95), 26),
                          (104, (-.75, 2.35, 1.30), (.02, .25, 1.00), 47),
                          (f1 - 1, (-.2, 2.2, 1.25), (.02, .25, 1.00), 47)], dof=4.5)
cam.data.dof.focus_object = H.head
rich_mood(f0, 'day', SUN, (0, -4.6, 1), (0, 0, 1))
drift('fall', W, [p_leaf(i) for i in range(4)], 34, (-2.6, 2.6, -3.6, 5, .05, 3.4), f0, f1, leaf, ('#E08A2A', '#E8B03A', '#C8552A'), R, size=(.8, 1.4))
H.expr(0, 'normal', 'up', 'grin'); H.blink(30); H.expr(52, 'happy', 'up', 'smile')
H.stand(0); H.stand(48); H.stand(60, la=Char.arm_up(-1)); H.stand(94, la=Char.arm_up(-1)); H.stand(104); H.stand(f1 - 1)

# ------------------------------------------------------------------ S02: night camp (joined with the "mist" transition in Remotion)
f0, f1 = SH['S02']
cam2, _ = take('S02', CK, [(f0, (1.7, -3.9, 1.15), (.36, .3, .86), 35), (f1 + 9, (1.3, -3.5, 1.05), (.36, .3, .86), 35)], dof=4.5)
cam2.data.dof.focus_object = H.head
rich_mood(f0, 'night', SUN, (0, -4.6, 1), (0, 0, 1))
F = Vector((*CAMP, hgt(*CAMP)))
before = set(W.objects)
for i in range(5):
    a = i * 1.257
    tube(f'log{i}', W, .045, .55, F + Vector((math.cos(a) * .26, math.sin(a) * .26, .03)), bark, rot=(0, -1.48, a + .9), ol=0)
scatter('ring', W, [p_stone(40 + i, 2) for i in range(4)],
        [(F.x + math.cos(i * .628) * .40, F.y + math.sin(i * .628) * .40, F.z + .03, 0, 0, i, .085, i % 4, .5, .47, .44) for i in range(10)], rock)
L = fire('fire', W, F + Vector((0, 0, .06)), f0, f1, .42, 85, R)
drift('spark', W, [p_stone(3)], 26, (F.x - .3, F.x + .3, F.y - .3, F.y + .3, F.z + .3, F.z + 2.4), f0, f1, flat('spark', '#FFB545', 7), ('#FFFFFF',), R,
      fall=-1.1, sway=.16, size=(.006, .013), step=5)
vis_range([o for o in W.objects if o not in before and o.type != 'LIGHT'], f0, f1)
K(L.data, 'energy', 0, 0, 'CONSTANT'); K(L.data, 'energy', f0 - 1, 0, 'CONSTANT')
steam('smoke', W, F + Vector((0, 0, .55)), f0 - 30, f1 - 2, 5, 50, 2.0, .26, color='#7C86A0', alpha=.22, rnd=R)
warm = dict(la=((-.60, -.22, .86), (-.18, -.62, .80)), ra=((.60, -.22, .86), (.26, -.66, .80)))
H.expr(f0, 'normal', 'up', 'grin'); H.blink(f0 + 40); H.stand(f0, **warm); H.stand(f0 + 40, bob=.02, **warm); H.stand(f1 - 1, **warm)

# ------------------------------------------------------------------ finish
freeze_boundaries(sorted(v[0] for v in SH.values() if v[0] > 0), list(CH.objects))
sc.camera = bpy.data.objects['S01']
os.makedirs(os.path.join(ROOT, 'render', 'frames'), exist_ok=True)
sc.render.filepath = os.path.join(ROOT, 'render', 'frames', 'f_')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, SLUG + '.blend'))
print('SAVED OK', SLUG, 'vertices', sum(len(o.data.vertices) for o in bpy.data.objects if o.type == 'MESH'), 'frames', END)
