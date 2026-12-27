# Render selected frames of a .blend at reduced size (for contact sheets).
#   blender -b <slug>.blend -P preview.py -- 40 100 170 ...
# env: PCT (resolution %, default 50), OUT (folder, default ../render/preview next to the .blend)
import bpy, sys, os, time

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
pct = int(os.environ.get('PCT', '50'))
blend_dir = os.path.dirname(bpy.data.filepath) or os.getcwd()
# absolute: Blender resolves a relative filepath from the drive root (C:\render), not the current folder
out = os.path.abspath(os.environ.get('OUT', os.path.join(blend_dir, '..', 'render', 'preview')))
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.resolution_percentage = pct
for a in args:
    f = int(a)
    sc.frame_set(f)
    sc.render.filepath = os.path.join(out, f'p_{f:04d}.jpg')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'PREVIEW {f} {time.time() - t:.2f}s')
