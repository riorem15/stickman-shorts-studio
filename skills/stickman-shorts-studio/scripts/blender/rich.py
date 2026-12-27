# rich.py - "dense world, flat character" look (Blender 5.x, EEVEE). Sits on top of lib.py.
# World: textured PBR, no outlines, tens of thousands of small things (grass, stones, leaves) merged into a few meshes.
# Characters: flat sticker with a black outline, so they pop out of the dense world.
#
#   import rich; rich.sticker_chars()        # BEFORE creating any Char
#   from lib import *; from rich import *
#   rich_scene(0, 299); rich_world(); SUN = sun(); rich_mood(0, 'day', SUN, cam, tgt)
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
import lib
from lib import K, col, hexs, coll, empty, mk, flat, curve_obj, mood_group, mood_node, HANDLES, _MATS
from lib import _nt, _math, _mixc, _smooth, mix_rgb, _MOOD, _rgba


# ---------------------------------------------------------------- scene
def rich_scene(f0, f1, samples=32, blur=True):
    sc = lib.setup_scene(f0, f1, samples)
    e = sc.eevee
    e.use_raytracing = True                 # reflections + ambient occlusion
    e.ray_tracing_method = 'SCREEN'
    e.use_fast_gi = True
    e.fast_gi_method = 'AMBIENT_OCCLUSION_ONLY'
    e.fast_gi_distance = 1.2
    e.shadow_ray_count = 2
    e.shadow_step_count = 6
    e.shadow_resolution_scale = 1.0
    sc.view_settings.view_transform = 'Khronos PBR Neutral'   # AgX/Filmic wash out cartoon colours; this keeps them
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    sc.render.use_motion_blur = blur        # whip moves smear instead of strobing
    sc.render.motion_blur_shutter = 0.45
    e.motion_blur_steps = 3                 # 1 = ghost images on fast whips
    return sc


def rich_world(clouds=0.75, cloud_scale=2.2):
    """gradient sky with painted clouds for the camera, plain ambient for the lighting"""
    w = lib.world()
    nt = w.node_tree
    h = HANDLES['WORLD']
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND' and n.inputs['Strength'].default_value == 1.0)
    src = bg.inputs['Color'].links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    t = nt.nodes.new('ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = cloud_scale; t.inputs['Detail'].default_value = 7; t.inputs['Roughness'].default_value = 0.56
    nt.links.new(mp.outputs[0], t.inputs['Vector'])
    amt = nt.nodes.new('ShaderNodeValue'); amt.outputs[0].default_value = clouds
    cc = nt.nodes.new('ShaderNodeRGB'); cc.outputs[0].default_value = (1, 1, 1, 1)
    f = _math(nt, 'MULTIPLY', _smooth(nt, t.outputs[0], 0.50, 0.66), amt.outputs[0])
    nt.links.new(_mixc(nt, f, src, cc.outputs[0]), bg.inputs['Color'])
    h.update(cloud=cc, cloud_amt=amt, cloud_map=mp)
    return w


# sun colour/energy/elevation, ambient colour/strength, sky, fog, character tint, cloud colour/amount
RICH = {
    'day':      dict(sun='#FFEFD2', e=4.4, el=40, amb='#A9CCF2', a=0.85, top='#2C7FD6', hor='#BFE0F4', fog='#A9CBE6', dens=.0055, flat=(1, 1, 1), cl='#FFFFFF', ca=.9),
    'golden':   dict(sun='#FFB765', e=5.2, el=20, amb='#8C9CD8', a=0.55, top='#4A78C8', hor='#FFCB8E', fog='#F0B27C', dens=.0085, flat=(1, .93, .84), cl='#FFE3C0', ca=.8),
    'overcast': dict(sun='#E6ECF2', e=1.5, el=58, amb='#B7C4D2', a=0.95, top='#8D9BA8', hor='#BCC7D0', fog='#AAB6C0', dens=.045, flat=(.9, .93, .96), cl='#DDE3E8', ca=.5),
    'dusk':     dict(sun='#FF8E6A', e=2.0, el=12, amb='#5A5FA8', a=0.50, top='#27306E', hor='#C87A80', fog='#6A6296', dens=.026, flat=(.82, .76, .88), cl='#E89A90', ca=.7),
    'night':    dict(sun='#8FB2FF', e=3.0, el=38, amb='#34539F', a=0.75, top='#081030', hor='#2B4488', fog='#1D2F66', dens=.020, flat=(.66, .72, .92), cl='#3D5596', ca=.45),
    'danger':   dict(sun='#FF6A4A', e=2.6, el=30, amb='#5A1C2C', a=0.45, top='#22070F', hor='#A02C28', fog='#58151E', dens=.030, flat=(1, .72, .68), cl='#7A2420', ca=.7),
}


def rich_mood(f, name, sun_o, cam, tgt, side=1, **over):
    """one line per shot: light, sky, fog and character tint together"""
    mood_group()
    d = dict(RICH[name]); d.update(over)
    fwd = Vector(tgt) - Vector(cam); fwd.z = 0; fwd.normalize()
    v = Matrix.Rotation(-math.radians(52) * side, 3, 'Z') @ fwd
    el = math.radians(d['el'])
    L = Vector((v.x * math.cos(el), v.y * math.cos(el), -math.sin(el)))
    K(sun_o, 'rotation_euler', f, L.to_track_quat('-Z', 'Y').to_euler(), 'CONSTANT')
    K(sun_o.data, 'energy', f, d['e'], 'CONSTANT')
    K(sun_o.data, 'color', f, col(d['sun'])[:3], 'CONSTANT')
    sun_o.data.angle = math.radians(1.2)
    h = HANDLES['WORLD']
    for k, v_ in (('top', d['top']), ('hor', d['hor']), ('amb', d['amb']), ('cloud', d['cl'])):
        K(h[k].outputs[0], 'default_value', f, col(v_), 'CONSTANT')
    K(h['cloud_amt'].outputs[0], 'default_value', f, d['ca'], 'CONSTANT')
    K(h['amb_bg'].inputs['Strength'], 'default_value', f, d['a'], 'CONSTANT')
    K(_MOOD['Fog'].outputs[0], 'default_value', f, _rgba(d['fog']), 'CONSTANT')
    K(_MOOD['Dens'].outputs[0], 'default_value', f, d['dens'], 'CONSTANT')
    K(_MOOD['Flat'].outputs[0], 'default_value', f, _rgba(d['flat']), 'CONSTANT')


def glow(name, c, loc, energy, color='#FFB45C', radius=0.15):
    """real coloured lamp (campfire, lantern, torch pool)"""
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = col(color)[:3]; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); c.objects.link(o); o.location = loc
    return o


# ---------------------------------------------------------------- materials
def _noise(nt, vec, scale, detail=4, rough=.55):
    t = nt.nodes.new('ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Roughness'].default_value = rough
    nt.links.new(vec, t.inputs['Vector'])
    return t.outputs[0]


def pbr(name, base, base2=None, rough=0.8, metal=0.0, scale=2.5, grain=0.22, bump=0.25, bump_scale=45, tint=False,
        top=None, top_lo=0.45, emit=0.0, trans=0.0, coat=0.0, fog=1.0):
    """textured surface: two colours blended by large noise + fine grain + bump.
    tint=True multiplies the 'tint' colour attribute written by scatter(); top='#hex' covers upward faces (moss, snow, dust)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); nt = _nt(m); nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    vec = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    a = nt.nodes.new('ShaderNodeRGB'); a.outputs[0].default_value = col(base)
    b = nt.nodes.new('ShaderNodeRGB'); b.outputs[0].default_value = col(base2 or lib.shadow_hex(base, .62))
    c = _mixc(nt, _smooth(nt, _noise(nt, vec, scale), .36, .64), a.outputs[0], b.outputs[0])
    fine = _noise(nt, vec, bump_scale, 5, .65)
    g = _math(nt, 'ADD', 1.0 - grain, _math(nt, 'MULTIPLY', fine, 2 * grain))
    gc = nt.nodes.new('ShaderNodeCombineColor')
    for i in range(3):
        nt.links.new(g, gc.inputs[i])
    c = _mixc(nt, 1.0, c, gc.outputs[0], 'MULTIPLY')
    if tint:
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tint'
        c = _mixc(nt, 1.0, c, at.outputs['Color'], 'MULTIPLY')
    if top:
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Normal'], sp.inputs[0])
        z = _math(nt, 'ADD', sp.outputs[2], _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', _noise(nt, vec, scale * 3), .5), .9))
        tc = nt.nodes.new('ShaderNodeRGB'); tc.outputs[0].default_value = col(top)
        c = _mixc(nt, _smooth(nt, z, top_lo, top_lo + .18), c, tc.outputs[0])
    nt.links.new(c, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    for nm, v in (('Specular IOR Level', .35), ('Coat Weight', coat), ('Coat Roughness', .15)):
        if nm in p.inputs:
            p.inputs[nm].default_value = v
    if emit:
        nt.links.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    if bump:
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = .03
        nt.links.new(fine, bn.inputs['Height']); nt.links.new(bn.outputs[0], p.inputs['Normal'])
    s = p.outputs[0]
    if trans:                                # thin leaves and cloth let light through
        tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(c, tl.inputs['Color'])
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = trans
        nt.links.new(s, mx.inputs[1]); nt.links.new(tl.outputs[0], mx.inputs[2]); s = mx.outputs[0]
    nt.links.new(_fog_shader(nt, s, fog), out.inputs['Surface'])
    _MATS[name] = m; HANDLES[name] = {'bsdf': p, 'base': a, 'base2': b}
    m.diffuse_color = col(base)
    return m


def _fog_shader(nt, shader, amount=1.0):
    g = mood_node(nt); cd = nt.nodes.new('ShaderNodeCameraData')
    e = _math(nt, 'EXPONENT', _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', cd.outputs['View Distance'], g.outputs['Dens']), -1.0))
    f = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, e), amount)
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(g.outputs['Fog'], em.inputs['Color'])
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, mx.inputs[0])
    nt.links.new(shader, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    return mx.outputs[0]


def ground_mat(name, grass='#4E7A2C', grass2='#7C8F3A', dirt='#A07A4C', dirt2='#6E5236', rough=.95):
    """grass/dirt blend driven by the 'path' attribute (1 = trail) with a ragged noise edge"""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); nt = _nt(m); nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    vec = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'path'
    big, mid, fine = _noise(nt, vec, .9, 4), _noise(nt, vec, 5, 5, .65), _noise(nt, vec, 38, 4, .7)

    def rgb(h):
        n = nt.nodes.new('ShaderNodeRGB'); n.outputs[0].default_value = col(h); return n.outputs[0]
    gr = _mixc(nt, _smooth(nt, big, .40, .62), rgb(grass), rgb(grass2))
    di = _mixc(nt, _smooth(nt, mid, .38, .66), rgb(dirt), rgb(dirt2))
    edge = _math(nt, 'ADD', at.outputs['Fac'], _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', mid, .5), 1.1))
    c = _mixc(nt, _smooth(nt, edge, .42, .60), gr, di)
    gv = _math(nt, 'ADD', .62, _math(nt, 'MULTIPLY', fine, .76)); cc = nt.nodes.new('ShaderNodeCombineColor')
    for i in range(3):
        nt.links.new(gv, cc.inputs[i])
    c = _mixc(nt, 1.0, c, cc.outputs[0], 'MULTIPLY')
    nt.links.new(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = .55; bn.inputs['Distance'].default_value = .04
    nt.links.new(_math(nt, 'ADD', mid, _math(nt, 'MULTIPLY', fine, .5)), bn.inputs['Height']); nt.links.new(bn.outputs[0], p.inputs['Normal'])
    nt.links.new(_fog_shader(nt, p.outputs[0]), out.inputs['Surface'])
    _MATS[name] = m
    return m


# ---------------------------------------------------------------- flat characters
STICKER_GAIN = 1.0       # raise to ~1.75 if you switch the view transform to AgX


def sticker(name, base, shadow=None, *a, rim=False, emit=1.0, **k):
    """drop-in for lib.toon on characters: flat colour, one soft shade from below, tinted by the mood,
    plus a little of the real light so a campfire still warms the face"""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); nt = _nt(m); nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); g = mood_node(nt)
    b = nt.nodes.new('ShaderNodeRGB'); b.outputs[0].default_value = col(base)
    s = nt.nodes.new('ShaderNodeRGB'); s.outputs[0].default_value = col(lib.shadow_hex(base, .80))
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    vt = nt.nodes.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'
    nt.links.new(geo.outputs['Normal'], vt.inputs[0])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(vt.outputs[0], sp.inputs[0])
    d = _math(nt, 'ADD', _math(nt, 'MULTIPLY', sp.outputs[0], -.45), _math(nt, 'MULTIPLY', sp.outputs[1], .75))
    c = _mixc(nt, _smooth(nt, d, -.62, -.18), s.outputs[0], b.outputs[0])
    c = _mixc(nt, 1.0, c, g.outputs['Flat'], 'MULTIPLY')
    df = nt.nodes.new('ShaderNodeBsdfDiffuse'); sr = nt.nodes.new('ShaderNodeShaderToRGB'); nt.links.new(df.outputs[0], sr.inputs[0])
    lit = _mixc(nt, 1.0, b.outputs[0], sr.outputs[0], 'MULTIPLY')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = STICKER_GAIN * emit * .78; nt.links.new(c, em.inputs['Color'])
    e2 = nt.nodes.new('ShaderNodeEmission'); e2.inputs['Strength'].default_value = .45; nt.links.new(lit, e2.inputs['Color'])
    ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(e2.outputs[0], ad.inputs[1])
    nt.links.new(_fog_shader(nt, ad.outputs[0], .8), out.inputs['Surface'])
    _MATS[name] = m; HANDLES[name] = {'base': b, 'shadow': s, 'emission': em}
    m.diffuse_color = col(base)
    return m


def sticker_chars():
    """call before creating any Char: characters use sticker(), the world uses pbr()"""
    lib.toon = sticker


# ---------------------------------------------------------------- scatter: many small things, one mesh
def proto(v, f, shade=None):
    v = np.asarray(v, np.float32)
    return dict(v=v, f=np.asarray(f, np.int32).reshape(-1, 3), s=np.ones(len(v), np.float32) if shade is None else np.asarray(shade, np.float32))


def _ico(sub=1):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    v = [tuple(x.co) for x in bm.verts]; bm.verts.index_update(); f = [[x.index for x in p.verts] for p in bm.faces]; bm.free()
    return v, f


def p_stone(seed=0, sub=1, flat_=.62):
    v, f = _ico(sub); o = Vector((seed * 7.3, seed * 3.1, 0)); r = []
    for p in v:
        q = Vector(p); q *= 1 + .38 * noise.noise(q * 1.1 + o) + .12 * noise.noise(q * 3 + o)
        r.append((q.x, q.y * .82, q.z * flat_))
    return proto(r, f, [.72 + .28 * max(0, min(1, p[2] + .5)) for p in r])


def p_grass(seed=0, blades=7, h=.26, w=.016, spread=.07, bend=.5):
    """tuft of curved blades; roots dark, tips bright"""
    rnd = random.Random(seed); v, f, s = [], [], []
    for _ in range(blades):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0, spread); hh = h * rnd.uniform(.55, 1.15); b = bend * rnd.uniform(.3, 1.2) * hh
        dx, dy = math.cos(a), math.sin(a); bx, by = dx * r, dy * r; n = len(v)
        for i, t in enumerate((0, .4, .75)):
            ww = w * (1 - .55 * t)
            for sg in (-1, 1):
                v.append((bx + dx * b * t * t - dy * ww * sg, by + dy * b * t * t + dx * ww * sg, hh * t)); s.append(.60 + .55 * t)
        v.append((bx + dx * b, by + dy * b, hh * .97)); s.append(1.2)
        f += [(n, n + 1, n + 3), (n, n + 3, n + 2), (n + 2, n + 3, n + 5), (n + 2, n + 5, n + 4), (n + 4, n + 5, n + 6)]
    return proto(v, f, s)


def p_leaf(seed=0, size=.055):
    """fallen leaf: pointed, folded on the midrib"""
    rnd = random.Random(seed); c = rnd.uniform(.15, .5)
    o = [(0, -1), (.42, -.55), (.60, 0), (.36, .55), (0, 1), (-.36, .55), (-.60, 0), (-.42, -.55)]
    v = [(0, 0, 0)] + [(x * size, y * size, abs(x) * c * size) for x, y in o]
    return proto(v, [(0, i + 1, (i + 1) % 8 + 1) for i in range(8)], [.8] + [1.0] * 8)


def p_flower(seed=0, h=.17, r=.030, petals=6):
    v, f, s = [(-.003, 0, 0), (.003, 0, 0), (0, 0, h)], [(0, 1, 2)], [.35, .35, .5]
    for i in range(petals):
        a = 6.283 * i / petals; n = len(v)
        for da, rr in ((0, .25), (-.42, 1), (.42, 1)):
            v.append((math.cos(a + da) * r * rr, math.sin(a + da) * r * rr, h + (.012 if rr == 1 else 0))); s.append(1.3 if rr == 1 else .9)
        f.append((n, n + 1, n + 2))
    return proto(v, f, s)


def scatter(name, c, protos, places, mat, up=0.0, shadow=True):
    """places: rows of (x, y, z, rot_x, rot_y, rot_z, scale, proto_index, r, g, b).
    up 0..1 bends normals upward (grass then shades like the ground instead of sparkling)."""
    V, F, C, N, base = [], [], [], [], 0
    P = np.asarray(places, np.float32)
    for pi, p in enumerate(protos):
        R = P[P[:, 7].astype(int) == pi]
        if not len(R):
            continue
        cx, sx, cy, sy, cz, sz = (g(R[:, 3 + i]) for i in range(3) for g in (np.cos, np.sin))
        M = np.stack([np.stack([cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx], 1),
                      np.stack([sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx], 1),
                      np.stack([-sy, cy * sx, cy * cx], 1)], 1)
        v = np.einsum('nij,vj->nvi', M, p['v']) * R[:, 6][:, None, None] + R[:, None, :3]
        n, k = len(R), len(p['v'])
        V.append(v.reshape(-1, 3)); F.append((p['f'][None] + (np.arange(n) * k)[:, None, None] + base).reshape(-1, 3)); base += n * k
        C.append((p['s'][None, :, None] * R[:, None, 8:11]).reshape(-1, 3))
    V, F, C = np.concatenate(V), np.concatenate(F).astype(np.int32), np.concatenate(C)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32))
    me.update(calc_edges=True)
    ca = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.c_[C, np.ones(len(C), np.float32)].astype(np.float32).ravel())
    if up > 0:
        nn = np.array([x.vector[:] for x in me.vertex_normals], np.float32) * (1 - up); nn[:, 2] = np.abs(nn[:, 2]) + up
        nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-6
        me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices(nn.tolist())
    o = bpy.data.objects.new(name, me); c.objects.link(o); o.data.materials.append(mat); o.visible_shadow = shadow
    return o


def tint(rnd, *hexes, v=.16):
    """random pick from a palette with brightness jitter -> (r, g, b) multiplier, linear"""
    c = col(rnd.choice(hexes)); k = 1 + rnd.uniform(-v, v)
    return c[0] * k, c[1] * k, c[2] * k


def spread(rnd, n, area, keep, height, scale, nproto, palette, tilt=.15, sink=0.0, focus=None, v=.16):
    """random placements in area=(x0, x1, y0, y1); keep(x, y) -> probability; focus=(x, y, r) packs more near the camera path"""
    out = []
    for _ in range(n):
        if focus and rnd.random() < .6:
            a, r = rnd.uniform(0, 6.283), focus[2] * math.sqrt(rnd.random()); x, y = focus[0] + r * math.cos(a), focus[1] + r * math.sin(a)
        else:
            x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        if rnd.random() > keep(x, y):
            continue
        s = rnd.uniform(*scale)
        out.append((x, y, height(x, y) - sink * s, rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt), rnd.uniform(0, 6.283), s,
                    rnd.randrange(nproto), *tint(rnd, *palette, v=v)))
    return out


# ---------------------------------------------------------------- terrain and trees
def terrain(name, c, area, res, height, path, mat):
    """grid with real bumps; path(x, y) -> 0..1 goes to the 'path' attribute (used by ground_mat)"""
    x0, x1, y0, y1 = area; nx, ny = int((x1 - x0) / res), int((y1 - y0) / res)
    v = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, height(x, y)) for x, y in v], [], f); me.shade_smooth()
    at = me.attributes.new('path', 'FLOAT', 'POINT'); at.data.foreach_set('value', [path(x, y) for x, y in v])
    return mk(name, me, c, mat=mat)


def p_conifer(seed=0, h=4.0, r=1.15, tiers=15, boughs=13):
    """pine made of drooping jagged boughs; dark inside, light tips"""
    rnd = random.Random(seed); v, f, s = [], [], []
    for t in range(tiers):
        k = t / (tiers - 1); z = h * (.16 + .80 * k); R = r * (1 - k) ** .85 + .08
        for b in range(max(5, int(boughs * (1 - .55 * k)))):
            a = rnd.uniform(0, 6.283); L = R * rnd.uniform(.75, 1.12); w = L * .30; dr = L * rnd.uniform(.32, .55); n = len(v); sh = rnd.uniform(.85, 1.12)
            dx, dy = math.cos(a), math.sin(a); S = 6
            for i in range(S + 1):
                u = i / S; wd = w * math.sin(math.pi * min(1, .18 + u * .82)) * (1.25 if i % 2 else .62); zz = z - dr * u * u + .10 * L * (1 - u)
                for sg in (-1, 0, 1):
                    v.append((dx * L * u - dy * wd * sg, dy * L * u + dx * wd * sg, zz - abs(sg) * .10 * L)); s.append(sh * (.55 + .75 * u) * (1.0 if sg == 0 else 1.08))
            for i in range(S):
                for q in (0, 1):
                    A = n + i * 3 + q; f += [(A, A + 1, A + 4), (A, A + 4, A + 3)]
    return proto(v, f, s)


def p_trunk(h=4.0, r=.11, lean=.05, seg=7):
    v, f = [], []
    for i in range(5):
        t = i / 4; rr = r * (1 - .85 * t) * (1.5 if i == 0 else 1)
        v += [(math.cos(6.283 * k / seg) * rr + lean * t * t, math.sin(6.283 * k / seg) * rr, h * t) for k in range(seg)]
    for i in range(4):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg; f += [(a, b, b + seg), (a, b + seg, a + seg)]
    return proto(v, f)


def p_crown(seed=0, h=3.2, r=1.2, leaves=5200, size=.062):
    """broadleaf crown: leaf cards on the surface of overlapping blobs"""
    rnd = random.Random(seed); v, f, s = [], [], []
    bl = [(rnd.uniform(-.55, .55) * r, rnd.uniform(-.55, .55) * r, h * rnd.uniform(.62, 1.0), r * rnd.uniform(.45, .72)) for _ in range(7)]
    for _ in range(leaves):
        bx, by, bz, br = rnd.choice(bl); d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        p = Vector((bx, by, bz)) + d * br * rnd.uniform(.82, 1.08); q = (d + Vector((rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), rnd.uniform(-.2, .8)))).normalized()
        t = q.cross(Vector((rnd.random(), rnd.random(), .3))).normalized(); u = q.cross(t); z = size * rnd.uniform(.7, 1.3); n = len(v)
        v += [tuple(p + t * z), tuple(p + u * z * .6), tuple(p - t * z), tuple(p - u * z * .6)]
        k = (.50 + .50 * (d.z * .5 + .5) + .12 * (p.z / h)) * rnd.uniform(.85, 1.15); s += [k * 1.1, k, k * .9, k]
        f += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
    return proto(v, f, s)


def ridge(name, c, pts, depth, mat, seed=0, seg=90, rows=14):
    """far mountain range with real ridges. pts: [(x, y, height)] along the skyline"""
    v, f = [], []
    for i in range(seg + 1):
        u = i / seg * (len(pts) - 1); k = min(int(u), len(pts) - 2); t = u - k; t = t * t * (3 - 2 * t)
        x, y, h = (pts[k][m] * (1 - t) + pts[k + 1][m] * t for m in range(3))
        h *= 1 + .26 * noise.fractal(Vector((x * .06, seed, 0)), 1.0, 2.0, 4)
        for j in range(rows + 1):
            w = j / rows; rr = noise.ridged_multi_fractal(Vector((x * .09 + seed, w * 1.6, seed)), .9, 2.1, 5, 1.0, 2.0)
            v.append((x, y - depth * w, max(-.5, h * (1 - w) ** 1.25 * (.78 + .20 * rr) if j else h)))
    R = rows + 1
    f = [(i * R + j, i * R + j + 1, (i + 1) * R + j + 1, (i + 1) * R + j) for i in range(seg) for j in range(rows)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.shade_smooth()
    return mk(name, me, c, mat=mat)


# ---------------------------------------------------------------- small construction details
def along(pts, step):
    """evenly spaced points on a polyline (for rivets, stitches, pegs)"""
    P = [Vector(p) for p in pts]; out, left = [], 0.0
    for a, b in zip(P, P[1:]):
        L = (b - a).length; d = left
        while d <= L:
            out.append(a.lerp(b, d / L)); d += step
        left = d - L
    return out


def rivets(name, c, pts, step, r, mat, parent=None):
    o = scatter(name, c, [p_stone(0, 1, .8)], [(*p, 0, 0, 0, r, 0, 1, 1, 1) for p in along(pts, step)], mat)
    if parent:
        o.parent = parent
    return o


def stitches(name, c, pts, step, mat, parent=None, w=.006):
    """dashed seam"""
    q = along(pts, step)
    return [curve_obj(f'{name}{i}', [tuple(a), tuple(a.lerp(b, .55))], c, bevel=w, mat=mat, parent=parent) for i, (a, b) in enumerate(zip(q, q[1:]))]


# ---------------------------------------------------------------- long takes
def take(name, c, stations, lens=30, whip=9, dof=None, drift=.35):
    """one unbroken camera move through several stations instead of many cuts.
    stations: [(frame_arrive, cam, tgt, lens or None)]. The camera drifts slowly at each station, then whips to the next in `whip` frames."""
    cam, tgt = lib.camera(name, c, lens, dof)
    for i, st in enumerate(stations):
        f, cl, tl = st[0], Vector(st[1]), Vector(st[2]); z = st[3] if len(st) > 3 and st[3] else lens
        K(cam, 'location', f, cl, 'LINEAR'); K(tgt, 'location', f, tl, 'LINEAR'); K(cam.data, 'lens', f, z, 'LINEAR')
        if i + 1 < len(stations):
            g = stations[i + 1][0] - whip                        # leave for the next station
            d = (tl - cl).normalized() * drift
            K(cam, 'location', g, cl + d, 'BEZIER'); K(tgt, 'location', g, tl, 'BEZIER'); K(cam.data, 'lens', g, z * 1.04, 'BEZIER')
    m = bpy.context.scene.timeline_markers.new(name, frame=int(stations[0][0])); m.camera = cam
    return cam, tgt


# ---------------------------------------------------------------- air: leaves, dust, sparks, steam, fire
def drift(name, c, protos, n, box, f0, f1, mat, palette, rnd, fall=.5, sway=.35, spin=1.5, size=(.7, 1.3), step=8):
    """floating things that loop inside box=(x0, x1, y0, y1, z0, z1). fall in m/s: leaves .5, snow .8, dust .05, sparks -1.2"""
    x0, x1, y0, y1, z0, z1 = box; H = z1 - z0; out = []
    for i in range(n):
        o = scatter(f'{name}{i}', c, [protos[i % len(protos)]], [(0, 0, 0, 0, 0, 0, rnd.uniform(*size), 0, *tint(rnd, *palette))], mat, shadow=False)
        x, y, ph, v, a = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.random(), fall * rnd.uniform(.7, 1.4), rnd.uniform(0, 6.283); last = None
        for f in range(int(f0), int(f1) + step, step):
            t = (f - f0) / 30; q = ph - v * t / H; lap = math.floor(q); z = z0 + H * (q - lap)
            if last is not None and lap != last:                     # wrapped: jump instead of streaking across the frame
                lib.KLOG[o.as_pointer()][1]['location'][round(f - step, 2)] = 'CONSTANT'
            K(o, 'location', f, (x + sway * math.sin(a + t * 1.9), y + sway * .6 * math.cos(a * 2 + t * 1.3), z), 'LINEAR')
            K(o, 'rotation_euler', f, (a + spin * t, a * 2 + spin * .7 * t, a), 'LINEAR')
            last = lap
        out.append(o)
    return out


def steam(name, c, loc, f0, f1, every=4, life=44, rise=1.5, size=.32, wind=(.35, .1), color='#EEF2F6', alpha=.42, rnd=None):
    """soft puffs rising from a point: pot steam, chimney, breath (small size), campfire smoke (darker colour)"""
    rnd = rnd or random.Random(1); m = lib.soft('steam_' + color, color, alpha, 2.2); me = lib.sphere_mesh(name, 1, 20, 10); out = []
    for i, b in enumerate(range(int(f0), int(f1), every)):
        o = mk(f'{name}{i}', me, c, loc, mat=m); o.visible_shadow = False; s = size * rnd.uniform(.7, 1.25)
        w = (wind[0] * rnd.uniform(.5, 1.4), wind[1] * rnd.uniform(-1, 1.5))
        for u, k in ((0, .15), (.3, .7), (.75, 1.1), (1, .02)):
            K(o, 'location', b + u * life, (loc[0] + w[0] * u * u, loc[1] + w[1] * u, loc[2] + rise * u), 'LINEAR'); K(o, 'scale', b + u * life, (s * k,) * 3, 'LINEAR')
        lib.vis_range([o], b, b + life); out.append(o)
    return out


def fire(name, c, loc, f0, f1, size=.35, energy=90, rnd=None):
    """nested see-through flames (additive, so they stay orange instead of clipping to white) plus a lamp that flickers with them"""
    rnd = rnd or random.Random(2)
    pf = [(0, 0), (.30, .05), (.42, .22), (.34, .50), (.16, .85), (0, 1.15)]
    for i, (k, h, g) in enumerate(((1, '#FF6A00', .62), (.70, '#FFA010', .45), (.40, '#FFD860', .45))):
        for j, dx in enumerate((-.22, .20, 0)):
            q = k * (.72 if j < 2 else 1)
            o = lib.lathe(f'{name}{i}{j}', c, [(r * size * q, z * size * q) for r, z in pf], (loc[0] + dx * size, loc[1] - .03 * i, loc[2]), lib.soft(f'flame{i}', h, 1, .8, additive=True, strength=g, lit=False), seg=18, ol=0); o.visible_shadow = False
            for f in range(int(f0), int(f1) + 3, 3):
                K(o, 'scale', f, (rnd.uniform(.85, 1.1), rnd.uniform(.85, 1.1), rnd.uniform(.75, 1.25)), 'LINEAR'); K(o, 'rotation_euler', f, (rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), 0), 'LINEAR')
    L = glow(name + '_lamp', c, (loc[0], loc[1], loc[2] + size * .9), energy, '#FF9A45', .12)
    for f in range(int(f0), int(f1) + 3, 3):
        K(L.data, 'energy', f, energy * rnd.uniform(.78, 1.15), 'LINEAR')
    return L


def xray(name, color='#4FD8FF', rim=1.5, fill=.10, lines=26):
    """see-through hologram shell for cutaways: bright edges, faint fill, thin scan lines"""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); nt = _nt(m); nt.nodes.clear(); m.surface_render_method = 'BLENDED'; m.use_backface_culling = True
    out = nt.nodes.new('ShaderNodeOutputMaterial'); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    ln = _smooth(nt, _math(nt, 'SINE', _math(nt, 'MULTIPLY', sp.outputs[2], lines * 6.283)), .75, 1.0)
    k = _math(nt, 'ADD', _math(nt, 'ADD', _math(nt, 'MULTIPLY', _math(nt, 'POWER', lw.outputs['Facing'], 2.2), rim), fill), _math(nt, 'MULTIPLY', ln, .10))
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = col(color); nt.links.new(k, em.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.55, .68, .75, 1); ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs['Surface'])
    _MATS[name] = m; HANDLES[name] = {'emission': em}
    return m
