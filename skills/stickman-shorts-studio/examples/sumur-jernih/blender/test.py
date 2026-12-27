import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importlib, lib
importlib.reload(lib)
from lib import *

OUT = r"C:\Antigravity\Web\proyek video\produksi\sumur\render\test"
os.makedirs(OUT, exist_ok=True)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = setup_scene(0, 10, samples=int(os.environ.get('SAMPLES', '12')))
world()
sn = sun()
c = coll('TEST')

ground = block('ground', c, (40, 40, 0.3), (0, 10, 0), toon('grass', '#7CC444', tex='noise', tex_scale=3, tex_amt=0.15),
               anchor=(0, 0, 1), bevel=0, ol=0)
# cutaway layers in front
layers = [('#5E3A1E', 1.0), ('#B5713A', 2.5), ('#D9A85B', 2.0), ('#8C8790', 3.5), ('#3E7FD9', 2.5)]
z = 0
for i, (h, th) in enumerate(layers):
    block(f'layer{i}', c, (14, 1.0, th), (0, -0.5, z), toon(f'L{i}', h, tex='dots', tex_scale=2.5, tex_amt=0.25),
          anchor=(0, 0, 1), bevel=0, ol=0.03)
    z -= th
# house
wall = toon('wall', '#F2D27A', tex='noise', tex_scale=4, tex_amt=0.1)
roof = toon('roof', '#E0352B')
block('house', c, (3, 2.5, 2.2), (4, 3, 0), wall)
block('roof', c, (3.4, 2.9, 0.25), (4, 3, 2.2), roof)

ch = Char('hero', c, (0, 0.6, 0))
ball('testball', c, 0.5, (-1.6, 1.5, 0.5), toon('red', '#E0352B'))
block('crate', c, (0.8, 0.8, 0.8), (1.5, 1.2, 0), toon('wood', '#C98A4B', tex='wood', tex_scale=3))
ch.stand(0, la=Char.arm_up(-1), ra=Char.arm_down(1))
ch.expr(0, 'normal', 'neutral', 'smile')

def still(name, camloc, tgt, lens, dof=None, expr=None):
    cam, t = camera('cam_' + name, c, lens, dof)
    cam.location = camloc
    t.location = tgt
    sc.camera = cam
    if expr:
        ch.expr(0, *expr)
    sc.frame_set(0)
    sc.render.filepath = os.path.join(OUT, name + '.jpg')
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'RENDER {name} {time.time() - t0:.2f}s')

if os.environ.get('BLOOM'):
    compositor_bloom()
still('close', (0.6, -2.2, 1.75), (0, 0.6, 1.55), 50, 2.8)
still('close_grin', (0.6, -2.2, 1.75), (0, 0.6, 1.55), 50, 2.8, ('happy', 'up', 'grin'))
still('mid', (2.5, -6, 2.2), (0, 0.8, 0.9), 30)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'test.blend'))
