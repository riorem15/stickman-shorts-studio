# lib.py - helpers for "round-head stickman" scenes (Blender 5.2+, EEVEE): characters, meshes, cameras, keys, toon look.
# For the dense, textured world look use rich.py on top of this file.
# Toon light channels: sun = BLUE, warm lamps = RED, cool lamps = GREEN; colours come from mood(), not from the lamps.
import os, bpy, bmesh, math
from mathutils import Vector, Matrix

FONT_PATH = os.environ.get("STICKMAN_FONT", r"C:\Windows\Fonts\ARLRDBD.TTF")  # Arial Rounded MT Bold
OUTLINE_HEX = "#241C1C"
LIMB_HEX = "#2B2222"

# ---------------------------------------------------------------- colours
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hexs(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def col(h, a=1.0):
    r, g, b = hexs(h) if isinstance(h, str) else h[:3]
    return (_lin(r), _lin(g), _lin(b), a)

def shadow_hex(h, k=0.78):
    r, g, b = hexs(h)
    s = (r * k * 0.93, g * k * 0.91, b * k * 1.0 + 0.03)
    return '#%02x%02x%02x' % tuple(int(max(0, min(1, c)) * 255) for c in s)

# ---------------------------------------------------------------- keys
def K(target, path, f, val=None, interp='BEZIER', index=-1):
    if val is not None:
        setattr(target, path, val)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    target.keyframe_insert(data_path=path, frame=f, index=index)
    # Blender may copy the neighbour's interpolation on insert, so remember the wanted one (see apply_interp)
    idb = target.id_data
    full = path if target == idb else target.path_from_id(path)
    KLOG.setdefault(idb.as_pointer(), (idb, {}))[1].setdefault(full, {})[round(f, 2)] = interp

KLOG = {}

def apply_interp():
    n = 0
    for idb, paths in KLOG.values():
        for fc in fcurves_of(idb):
            d = paths.get(fc.data_path)
            if not d:
                continue
            for kp in fc.keyframe_points:
                w = d.get(round(kp.co.x, 2))
                if w and kp.interpolation != w:
                    kp.interpolation = w
                    n += 1
    return n

def vis(objs, f, on):
    if not isinstance(objs, (list, tuple)):
        objs = [objs]
    for o in objs:
        o.hide_render = not on
        o.hide_viewport = False
        o.keyframe_insert('hide_render', frame=f)

def vis_range(objs, f0, f1, total_start=0):
    """visible only in [f0, f1)"""
    vis(objs, total_start, False)
    vis(objs, f0, True)
    vis(objs, f1, False)

def fcurves_of(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action:
        return []
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception:
        return list(getattr(ad.action, 'fcurves', []))

def set_easing(idb, easing='EASE_IN_OUT', path_contains=None):
    for fc in fcurves_of(idb):
        if path_contains and path_contains not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            kp.easing = easing

# ---------------------------------------------------------------- collections / objects
def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c

def empty(name, c, loc=(0, 0, 0), parent=None, size=0.3):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = size
    c.objects.link(o)
    if parent:
        o.parent = parent
    o.location = loc
    return o

def mk(name, mesh, c, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None, mat=None, smooth=True):
    o = bpy.data.objects.new(name, mesh)
    c.objects.link(o)
    if parent:
        o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    o.scale = scale
    if mat is not None:
        mats = mat if isinstance(mat, (list, tuple)) else [mat]
        for m in mats:
            o.data.materials.append(m)
    if smooth and hasattr(mesh, 'shade_smooth') and len(mesh.polygons):
        mesh.shade_smooth()
    return o

# ---------------------------------------------------------------- materials
_MATS = {}

def _nt(mat):
    try:
        mat.use_nodes = True
    except Exception:
        pass
    return mat.node_tree

def _sock(node, name, typ=None, out=False):
    socks = node.outputs if out else node.inputs
    for s in socks:
        if s.name == name and (typ is None or s.type == typ):
            if getattr(s, 'enabled', True):
                return s
    for s in socks:
        if s.name == name and (typ is None or s.type == typ):
            return s
    raise KeyError(name)

def mix_rgb(nt, blend='MIX'):
    n = nt.nodes.new('ShaderNodeMix')
    n.data_type = 'RGBA'
    n.blend_type = blend
    return n, _sock(n, 'Factor', 'VALUE'), _sock(n, 'A', 'RGBA'), _sock(n, 'B', 'RGBA'), _sock(n, 'Result', 'RGBA', out=True)

def toon(name, base, shadow=None, k=0.78, tex=None, tex_scale=6.0, tex_amt=0.12, emit=1.0,
         tex2=None, flow=None, lo=0.30, hi=0.50, tex_rot=(0, 0, 0), tex_dist=None, rim=False, fog=1.0):
    """Flat toon material: lighting -> ramp -> mix(shadow, base) -> emission.
    tex: None | 'noise' | 'dots' | 'tiles' | 'stripes' | 'cracks' | 'wood' | 'bricks'
    Returns material; m['nodes'] gives handles for animation."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    nt = _nt(m)
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'EASE'
    e0, e1 = ramp.color_ramp.elements
    e0.position, e0.color = max(0.02, lo - 0.18), (0, 0, 0, 1)
    e1.position, e1.color = hi - 0.16, (1, 1, 1, 1)
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    sepc = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(s2r.outputs[0], sepc.inputs[0])
    nt.links.new(sepc.outputs[2], ramp.inputs[0])   # sun lives in the BLUE channel

    rgb_b = nt.nodes.new('ShaderNodeRGB'); rgb_b.outputs[0].default_value = col(base)
    rgb_s = nt.nodes.new('ShaderNodeRGB'); rgb_s.outputs[0].default_value = col(shadow or shadow_hex(base, k))
    base_out, shad_out = rgb_b.outputs[0], rgb_s.outputs[0]
    handles = {'base': rgb_b, 'shadow': rgb_s, 'ramp': ramp}

    if tex:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        mp.inputs['Rotation'].default_value = tex_rot
        handles['mapping'] = mp
        if tex == 'noise':
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = tex_scale
            t.inputs['Detail'].default_value = 2.0
            nt.links.new(mp.outputs[0], t.inputs['Vector']); fac = t.outputs['Fac']
        elif tex in ('dots', 'cracks'):
            t = nt.nodes.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value = tex_scale
            nt.links.new(mp.outputs[0], t.inputs['Vector'])
            if tex == 'cracks':
                t.feature = 'DISTANCE_TO_EDGE'
                r2 = nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.interpolation = 'CONSTANT'
                r2.color_ramp.elements[0].position = 0.0; r2.color_ramp.elements[0].color = (0, 0, 0, 1)
                r2.color_ramp.elements[1].position = 0.035; r2.color_ramp.elements[1].color = (0.5, 0.5, 0.5, 1)
            else:
                r2 = nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.interpolation = 'CONSTANT'
                r2.color_ramp.elements[0].position = 0.0; r2.color_ramp.elements[0].color = (0.18, 0.18, 0.18, 1)
                r2.color_ramp.elements[1].position = 0.22; r2.color_ramp.elements[1].color = (0.5, 0.5, 0.5, 1)
            nt.links.new(t.outputs['Distance'], r2.inputs[0]); fac = r2.outputs[0]
        elif tex in ('tiles', 'bricks'):
            t = nt.nodes.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value = tex_scale
            t.offset = 0.0 if tex == 'tiles' else 0.5
            t.inputs['Color1'].default_value = (0.5, 0.5, 0.5, 1)
            t.inputs['Color2'].default_value = (0.47, 0.47, 0.47, 1)
            t.inputs['Mortar'].default_value = (0.15, 0.15, 0.15, 1)
            t.inputs['Mortar Size'].default_value = 0.025
            if tex == 'tiles':
                t.inputs['Brick Width'].default_value = 0.5
                t.inputs['Row Height'].default_value = 0.5
            nt.links.new(mp.outputs[0], t.inputs['Vector']); fac = t.outputs['Color']
        elif tex in ('stripes', 'wood'):
            t = nt.nodes.new('ShaderNodeTexWave'); t.inputs['Scale'].default_value = tex_scale
            t.wave_type = 'BANDS'
            t.bands_direction = (flow or 'Z') if tex == 'stripes' else 'X'
            t.inputs['Distortion'].default_value = tex_dist if tex_dist is not None else (2.0 if tex == 'wood' else 0.0)
            if tex_dist:
                t.inputs['Detail'].default_value = 1.5
            nt.links.new(mp.outputs[0], t.inputs['Vector'])
            r2 = nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.interpolation = 'CONSTANT' if tex == 'stripes' else 'LINEAR'
            r2.color_ramp.elements[0].position = 0.0; r2.color_ramp.elements[0].color = (0.5, 0.5, 0.5, 1)
            r2.color_ramp.elements[1].position = 0.75 if tex == 'stripes' else 1.0
            r2.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1) if tex == 'stripes' else (0.62, 0.62, 0.62, 1)
            nt.links.new(t.outputs['Fac'], r2.inputs[0]); fac = r2.outputs[0]
        mx, f_, a_, b_, r_ = mix_rgb(nt, 'OVERLAY'); f_.default_value = tex_amt
        nt.links.new(base_out, a_); nt.links.new(fac, b_); base_out = r_
        mx2, f2, a2, b2, r2o = mix_rgb(nt, 'OVERLAY'); f2.default_value = tex_amt
        nt.links.new(shad_out, a2); nt.links.new(fac, b2); shad_out = r2o
        handles['tex'] = t

    res = mood_shade(nt, base_out, shad_out, ramp.outputs['Color'], sepc, rim, fog)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = emit
    nt.links.new(res, em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    handles['emission'] = em
    m['h'] = 0
    _MATS[name] = m
    m.diffuse_color = col(base)
    HANDLES[name] = handles
    return m

HANDLES = {}

def flat(name, color, strength=1.0, lit=None, fog=None):
    """pure emission colour. strength<=1 -> follows the mood (dark at night); >1 -> glowing light source"""
    if name in _MATS:
        return _MATS[name]
    lit = (strength <= 1.0) if lit is None else lit
    fog = (1.0 if lit else 0.25) if fog is None else fog
    m = bpy.data.materials.new(name)
    nt = _nt(m); nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = col(color) if isinstance(color, str) else color
    c = rgb.outputs[0]
    g = mood_node(nt)
    if lit:
        mx, f, a, b, r = mix_rgb(nt, 'MULTIPLY'); f.default_value = 1.0
        nt.links.new(c, a); nt.links.new(g.outputs['Flat'], b); c = r
    if fog > 0:
        c = add_fog(nt, g, c, fog)
    nt.links.new(c, em.inputs['Color'])
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    HANDLES[name] = {'emission': em, 'rgb': rgb}
    _MATS[name] = m
    return m

def outline_mat():
    m = flat('OUTLINE', OUTLINE_HEX)
    m.use_backface_culling = True
    m.use_backface_culling_shadow = True   # the hull must not shade its own object
    return m

def outline(o, thick=0.02):
    om = outline_mat()
    n = len(o.data.materials)
    o.data.materials.append(om)
    md = o.modifiers.new('Outline', 'SOLIDIFY')
    md.thickness = thick
    md.offset = 1.0
    md.use_flip_normals = True
    md.use_rim = False
    md.material_offset = n
    md.use_even_offset = False
    return md

# ---------------------------------------------------------------- MOOD SYSTEM (light / dark per shot)
# One node group shared by every material. Light channels: sun=BLUE, warm lamps=RED, cool lamps=GREEN.
MOOD_COLS = ('Key', 'Shade', 'Flat', 'Fog', 'Warm', 'Cool', 'Rim')
MOOD_VALS = ('Dens', 'RimAmt', 'RimSide')
_MOOD = {}

def mood_group():
    g = bpy.data.node_groups.get('MOOD')
    if g:
        return g
    g = bpy.data.node_groups.new('MOOD', 'ShaderNodeTree')
    go = g.nodes.new('NodeGroupOutput')
    for n in MOOD_COLS:
        g.interface.new_socket(n, in_out='OUTPUT', socket_type='NodeSocketColor')
        r = g.nodes.new('ShaderNodeRGB'); r.name = r.label = n
        g.links.new(r.outputs[0], go.inputs[n]); _MOOD[n] = r
    for n in MOOD_VALS:
        g.interface.new_socket(n, in_out='OUTPUT', socket_type='NodeSocketFloat')
        r = g.nodes.new('ShaderNodeValue'); r.name = r.label = n
        g.links.new(r.outputs[0], go.inputs[n]); _MOOD[n] = r
    d = dict(MOODS['day'], Warm='#FFB45C', Cool='#FFF2CC')      # scripts that never call mood() get plain daylight
    for n in MOOD_COLS:
        _MOOD[n].outputs[0].default_value = _rgba(d[n])
    _MOOD['Dens'].outputs[0].default_value = d['Dens']; _MOOD['RimSide'].outputs[0].default_value = 1.0
    return g

def mood_node(nt):
    n = nt.nodes.new('ShaderNodeGroup'); n.node_tree = mood_group()
    return n

def _math(nt, op, a, b=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]

def _smooth(nt, v, lo, hi):
    n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
    n.inputs['From Min'].default_value = lo; n.inputs['From Max'].default_value = hi
    nt.links.new(v, n.inputs['Value'])
    return n.outputs[0]

def _mixc(nt, fac, a, b, blend='MIX'):
    mx, f, a_, b_, r = mix_rgb(nt, blend)
    if isinstance(fac, (int, float)):
        f.default_value = fac
    else:
        nt.links.new(fac, f)
    nt.links.new(a, a_); nt.links.new(b, b_)
    return r

def add_fog(nt, g, c, amount=1.0):
    cd = nt.nodes.new('ShaderNodeCameraData')
    x = _math(nt, 'MULTIPLY', cd.outputs['View Distance'], g.outputs['Dens'])
    e = _math(nt, 'EXPONENT', _math(nt, 'MULTIPLY', x, -1.0))
    fac = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, e), amount)
    return _mixc(nt, fac, c, g.outputs['Fog'])

def mood_shade(nt, base, shad, sunfac, sepc, rim, fog):
    g = mood_node(nt)
    lit = _mixc(nt, 1.0, base, g.outputs['Key'], 'MULTIPLY')
    dark = _mixc(nt, 1.0, shad, g.outputs['Shade'], 'MULTIPLY')
    c = _mixc(nt, sunfac, dark, lit)
    if rim:
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        vt = nt.nodes.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'
        vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'
        nt.links.new(geo.outputs['Normal'], vt.inputs[0])
        sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(vt.outputs[0], sp.inputs[0])
        nx = _math(nt, 'ADD', _math(nt, 'MULTIPLY', sp.outputs[0], g.outputs['RimSide']), _math(nt, 'MULTIPLY', sp.outputs[1], 0.35))
        rf = _math(nt, 'MULTIPLY', _smooth(nt, nx, 0.74, 0.90), g.outputs['RimAmt'])
        c = _mixc(nt, rf, c, g.outputs['Rim'])
    warm = _mixc(nt, 1.0, base, g.outputs['Warm'], 'MULTIPLY')
    cool = _mixc(nt, 1.0, base, g.outputs['Cool'], 'MULTIPLY')
    c = _mixc(nt, _smooth(nt, sepc.outputs[0], 0.03, 0.42), c, warm)
    c = _mixc(nt, _smooth(nt, sepc.outputs[1], 0.03, 0.42), c, cool)
    return add_fog(nt, g, c, fog) if fog > 0 else c

# name: key, shade, flat, fog, dens, sky_top, sky_hor, rim, rim_amt
MOODS = {
    'day':    dict(Key=(1.0, 0.98, 0.93), Shade=(0.80, 0.86, 1.0), Flat=(1, 1, 1), Fog='#CBE6F8', Dens=0.0035, top='#2F8FE6', hor='#CDEBFF', Rim='#FFFFFF', RimAmt=0.0),
    'golden': dict(Key=(1.10, 0.93, 0.70), Shade=(0.70, 0.60, 0.82), Flat=(1, .95, .88), Fog='#FFCF96', Dens=0.0065, top='#5B86DA', hor='#FFD79A', Rim='#FFE7A8', RimAmt=0.9),
    'mist':   dict(Key=(0.80, 0.85, 0.90), Shade=(0.60, 0.66, 0.76), Flat=(.9, .93, .96), Fog='#B4C0CB', Dens=0.085, top='#9FADBA', hor='#B4C0CB', Rim='#E8F0F6', RimAmt=0.0),
    'dusk':   dict(Key=(0.62, 0.55, 0.78), Shade=(0.34, 0.31, 0.56), Flat=(.75, .72, .85), Fog='#5A5688', Dens=0.030, top='#2A2B66', hor='#B8687C', Rim='#F2A88E', RimAmt=0.85),
    'night':  dict(Key=(0.29, 0.36, 0.74), Shade=(0.11, 0.13, 0.33), Flat=(.62, .68, .9), Fog='#1E2C64', Dens=0.016, top='#0B0F33', hor='#31458F', Rim='#8FB4FF', RimAmt=0.9),
    'deep':   dict(Key=(0.22, 0.28, 0.56), Shade=(0.08, 0.10, 0.24), Flat=(.5, .55, .75), Fog='#0D1436', Dens=0.045, top='#060818', hor='#141E4A', Rim='#7FA4F0', RimAmt=0.85),
    'danger': dict(Key=(0.85, 0.30, 0.28), Shade=(0.30, 0.07, 0.14), Flat=(1, .75, .72), Fog='#4A0E1C', Dens=0.040, top='#22060F', hor='#8C1E28', Rim='#FF9A7A', RimAmt=0.9),
    'sick':   dict(Key=(0.42, 0.52, 0.36), Shade=(0.16, 0.22, 0.18), Flat=(.7, .78, .65), Fog='#2C3B2A', Dens=0.050, top='#0C120E', hor='#26332A', Rim='#B8D890', RimAmt=0.6),
    'fire':   dict(Key=(0.95, 0.46, 0.26), Shade=(0.34, 0.12, 0.16), Flat=(1, .85, .75), Fog='#7A2614', Dens=0.026, top='#2A0B14', hor='#D2481A', Rim='#FFC060', RimAmt=1.0),
    'predawn': dict(Key=(0.60, 0.62, 0.88), Shade=(0.34, 0.37, 0.64), Flat=(.82, .84, .95), Fog='#7F8FC0', Dens=0.070, top='#33417F', hor='#8E9CCB', Rim='#FFD9B0', RimAmt=0.7),
}

def _rgba(v):
    if isinstance(v, str):
        return col(v)
    return (v[0], v[1], v[2], 1.0)

def mood(f, name, interp='CONSTANT', warm='#FFB45C', cool='#FFF2CC', rim_side=1, **over):
    mood_group()
    d = dict(MOODS[name]); d.update(over)
    d.setdefault('Warm', warm); d.setdefault('Cool', cool)
    for n in MOOD_COLS:
        v = _rgba(d[n])
        if n in ('Warm', 'Cool'):
            v = tuple(x * 1.08 for x in v[:3]) + (1.0,)
        K(_MOOD[n].outputs[0], 'default_value', f, v, interp)
    K(_MOOD['Dens'].outputs[0], 'default_value', f, d['Dens'], interp)
    K(_MOOD['RimAmt'].outputs[0], 'default_value', f, d['RimAmt'], interp)
    K(_MOOD['RimSide'].outputs[0], 'default_value', f, float(rim_side), interp)
    h = HANDLES['WORLD']
    K(h['top'].outputs[0], 'default_value', f, _rgba(d['top']), interp)
    K(h['hor'].outputs[0], 'default_value', f, _rgba(d['hor']), interp)
    h['amb_bg'].inputs['Strength'].default_value = 0.0

def soft(name, color, alpha=0.5, power=2.0, additive=False, strength=1.0, lit=True, fog=0.0):
    """see-through puff / halo: opaque in the middle, vanishing at the silhouette"""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); nt = _nt(m); nt.nodes.clear()
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    a = _math(nt, 'POWER', _math(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), power)
    av = nt.nodes.new('ShaderNodeValue'); av.outputs[0].default_value = alpha
    a = _math(nt, 'MULTIPLY', a, av.outputs[0])
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = col(color); c = rgb.outputs[0]
    if lit:
        c = _mixc(nt, 1.0, c, mood_node(nt).outputs['Flat'], 'MULTIPLY')
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(c, em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    if additive:
        nt.links.new(_math(nt, 'MULTIPLY', a, strength), em.inputs['Strength'])
        sh = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(tr.outputs[0], sh.inputs[0]); nt.links.new(em.outputs[0], sh.inputs[1])
    else:
        em.inputs['Strength'].default_value = strength
        sh = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(a, sh.inputs[0])
        nt.links.new(tr.outputs[0], sh.inputs[1]); nt.links.new(em.outputs[0], sh.inputs[2])
    nt.links.new(sh.outputs[0], out.inputs['Surface'])
    HANDLES[name] = {'alpha': av, 'rgb': rgb}
    _MATS[name] = m
    return m

def sheet_mat(name, color=None, alpha=0.6, scale=1.6):
    """drifting fog bank on a plane: noise alpha that fades at the plane's edges (colour = mood fog)"""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); nt = _nt(m); nt.nodes.clear()
    m.surface_render_method = 'BLENDED'
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (1, 1, 2.2)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 3
    nt.links.new(mp.outputs[0], nz.inputs['Vector'])
    n = _smooth(nt, nz.outputs[0], 0.34, 0.72)
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    ex = _smooth(nt, _math(nt, 'ABSOLUTE', sp.outputs[0]), 1.0, 0.35)
    ez = _smooth(nt, _math(nt, 'ABSOLUTE', sp.outputs[2]), 1.0, 0.25)
    av = nt.nodes.new('ShaderNodeValue'); av.outputs[0].default_value = alpha
    a = _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', n, ex), ez), av.outputs[0])
    em = nt.nodes.new('ShaderNodeEmission')
    if color:
        em.inputs['Color'].default_value = col(color)
    else:
        nt.links.new(mood_node(nt).outputs['Fog'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.06
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    sh = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(a, sh.inputs[0])
    nt.links.new(tr.outputs[0], sh.inputs[1]); nt.links.new(em.outputs[0], sh.inputs[2])
    nt.links.new(sh.outputs[0], out.inputs['Surface'])
    HANDLES[name] = {'alpha': av, 'mapping': mp}
    _MATS[name] = m
    return m

def beam_mat(name, color, strength, length):
    """light cone: bright at the lamp, fading along local -Y"""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); nt = _nt(m); nt.nodes.clear()
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs[0])
    t = _smooth(nt, sp.outputs[1], -length, -0.05)
    t = _math(nt, 'POWER', t, 1.6)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    s_ = _math(nt, 'POWER', _math(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), 1.3)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = col(color)
    nt.links.new(_math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', t, s_), strength), em.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    sh = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(tr.outputs[0], sh.inputs[0]); nt.links.new(em.outputs[0], sh.inputs[1])
    nt.links.new(sh.outputs[0], out.inputs['Surface'])
    _MATS[name] = m
    return m

LIGHT_CH = {'warm': (1, 0, 0), 'cool': (0, 1, 0)}

def lamp(name, c, loc, energy, kind='warm', parent=None, radius=0.12, spot=None, rot=(0, 0, 0), blend=0.5):
    ld = bpy.data.lights.new(name, 'SPOT' if spot else 'POINT')
    ld.energy = energy; ld.color = LIGHT_CH[kind]; ld.shadow_soft_size = radius
    if spot:
        ld.spot_size = math.radians(spot); ld.spot_blend = blend
    o = bpy.data.objects.new(name, ld); c.objects.link(o)
    if parent:
        o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o

# ---------------------------------------------------------------- mesh builders
def _bm_to(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me

def sphere_mesh(name, r=1.0, seg=32, ring=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    return _bm_to(name, bm)

def box_mesh(name, sx, sy, sz, anchor=(0, 0, 0)):
    """anchor: -1/0/1 per axis: which side sits on the origin (0 = centred, -1 = min at origin)"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * sx - anchor[0] * sx * 0.5
        v.co.y = v.co.y * sy - anchor[1] * sy * 0.5
        v.co.z = v.co.z * sz - anchor[2] * sz * 0.5
    return _bm_to(name, bm)

def cyl_mesh(name, r1, r2, h, seg=24, anchor_bottom=True, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    if anchor_bottom:
        for v in bm.verts:
            v.co.z += h / 2
    return _bm_to(name, bm)

def lathe_mesh(name, prof, seg=32, a0=0.0, a1=2 * math.pi, closed=False):
    """surface of revolution around Z. prof = [(r, z), ...]"""
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    nrings = seg if full else seg + 1
    bm = bmesh.new()
    axis = {}
    rings = []
    for i in range(nrings):
        a = a0 + (a1 - a0) * i / seg
        ca, sa = math.cos(a), math.sin(a)
        rv = []
        for j, (r, z) in enumerate(prof):
            if r < 1e-6:
                if j not in axis:
                    axis[j] = bm.verts.new((0, 0, z))
                rv.append(axis[j])
            else:
                rv.append(bm.verts.new((r * ca, r * sa, z)))
        rings.append(rv)
    np_ = len(prof)
    for i in range(seg):
        A = rings[i]
        B = rings[(i + 1) % nrings] if full else rings[i + 1]
        jr = range(np_) if closed else range(np_ - 1)
        for j in jr:
            j2 = (j + 1) % np_
            vs = []
            for v in (A[j], B[j], B[j2], A[j2]):
                if v not in vs:
                    vs.append(v)
            if len(vs) >= 3:
                try:
                    bm.faces.new(vs)
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _bm_to(name, bm)

def poly_mesh(name, pts):
    """filled polygon (fan) from 3D points"""
    bm = bmesh.new()
    c = sum((Vector(p) for p in pts), Vector()) / len(pts)
    cv = bm.verts.new(c)
    vs = [bm.verts.new(p) for p in pts]
    for i in range(len(vs)):
        try:
            bm.faces.new((cv, vs[i], vs[(i + 1) % len(vs)]))
        except ValueError:
            pass
    return _bm_to(name, bm)

def curve_obj(name, pts, c, bevel=0.04, mat=None, parent=None, radii=None, kind='POLY', order=3, res=10, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.resolution_u = res
    sp = cu.splines.new(kind)
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
        if radii:
            sp.points[i].radius = radii[i]
    if kind == 'NURBS':
        sp.order_u = order
        sp.use_endpoint_u = True
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu)
    c.objects.link(o)
    if parent:
        o.parent = parent
    if mat:
        cu.materials.append(mat)
    return o

def text_obj(name, body, c, size=1.0, mat=None, out_mat=None, extrude=0.05, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0),
             parent=None, outline_w=0.06):
    font = bpy.data.fonts.get('ARLRDBD') or bpy.data.fonts.load(FONT_PATH)
    objs = []
    for k, (m, off, dy) in enumerate(((mat, 0.0, 0.0), (out_mat or outline_mat(), outline_w, 0.03))):
        cu = bpy.data.curves.new(name + ('_o' if k else ''), 'FONT')
        cu.body = body
        cu.font = font
        cu.size = size
        cu.align_x = 'CENTER'
        cu.align_y = 'CENTER'
        cu.extrude = extrude
        cu.offset = off
        o = bpy.data.objects.new(cu.name, cu)
        c.objects.link(o)
        if m:
            cu.materials.append(m)
        objs.append(o)
    main, back = objs
    if parent:
        main.parent = parent
    main.location = loc
    main.rotation_euler = rot
    back.parent = main
    back.location = (0, 0, -0.04)
    return main

# ---------------------------------------------------------------- simple prop builders
def ball(name, c, r, loc, mat, parent=None, scale=(1, 1, 1), ol=0.02, seg=24, ring=12):
    o = mk(name, sphere_mesh(name, r, seg, ring), c, loc, (0, 0, 0), scale, parent, mat)
    if ol:
        outline(o, ol)
    return o

def block(name, c, size, loc, mat, parent=None, rot=(0, 0, 0), anchor=(0, 0, -1), bevel=0.03, ol=0.025):
    o = mk(name, box_mesh(name, *size, anchor=anchor), c, loc, rot, (1, 1, 1), parent, mat, smooth=False)
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL')
        b.width = bevel
        b.segments = 2
        b.limit_method = 'ANGLE'
    if ol:
        outline(o, ol)
    return o

def tube(name, c, r1, h, loc, mat, parent=None, rot=(0, 0, 0), r2=None, seg=24, ol=0.02, bottom=True, smooth=True):
    o = mk(name, cyl_mesh(name, r1, r1 if r2 is None else r2, h, seg, bottom), c, loc, rot, (1, 1, 1), parent, mat, smooth)
    if smooth:
        # keep caps from looking blobby
        o.data.shade_smooth() if hasattr(o.data, 'shade_smooth') else None
    if ol:
        outline(o, ol)
    return o

def lathe(name, c, prof, loc, mat, parent=None, rot=(0, 0, 0), seg=32, a0=0.0, a1=2 * math.pi, closed=False, ol=0.02,
          smooth=True, scale=(1, 1, 1)):
    o = mk(name, lathe_mesh(name, prof, seg, a0, a1, closed), c, loc, rot, scale, parent, mat, smooth)
    if ol:
        outline(o, ol)
    return o

# ---------------------------------------------------------------- scene / render / world / camera
def setup_scene(f_start=0, f_end=1439, samples=12):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.frame_start, sc.frame_end = f_start, f_end
    ee = sc.eevee
    ee.taa_render_samples = samples
    ee.taa_samples = 8
    ee.use_raytracing = False
    ee.use_fast_gi = False
    ee.use_shadows = True
    ee.shadow_ray_count = 1
    ee.shadow_step_count = 4
    ee.shadow_resolution_scale = 0.75
    try:
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
    except Exception as e:
        print('VIEW TRANSFORM FAIL', e)
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 93
    sc.render.film_transparent = False
    sc.render.use_motion_blur = False
    return sc

def world(sky_top='#5DB8F0', sky_hor='#CFEFFF', amb='#BFD8EE', amb_strength=0.0):
    w = bpy.data.worlds.get('W') or bpy.data.worlds.new('W')
    bpy.context.scene.world = w
    nt = _nt(w); nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -0.05
    mr.inputs['From Max'].default_value = 0.55
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    top = nt.nodes.new('ShaderNodeRGB'); top.outputs[0].default_value = col(sky_top)
    hor = nt.nodes.new('ShaderNodeRGB'); hor.outputs[0].default_value = col(sky_hor)
    m1, f1, a1, b1, r1 = mix_rgb(nt)
    nt.links.new(mr.outputs[0], f1); nt.links.new(hor.outputs[0], a1); nt.links.new(top.outputs[0], b1)
    ambn = nt.nodes.new('ShaderNodeRGB'); ambn.outputs[0].default_value = col(amb)
    bg_sky = nt.nodes.new('ShaderNodeBackground'); nt.links.new(r1, bg_sky.inputs['Color'])
    bg_sky.inputs['Strength'].default_value = 1.0
    bg_amb = nt.nodes.new('ShaderNodeBackground'); nt.links.new(ambn.outputs[0], bg_amb.inputs['Color'])
    bg_amb.inputs['Strength'].default_value = amb_strength
    lp = nt.nodes.new('ShaderNodeLightPath')
    ms = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], ms.inputs[0])
    nt.links.new(bg_amb.outputs[0], ms.inputs[1])
    nt.links.new(bg_sky.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs['Surface'])
    HANDLES['WORLD'] = {'top': top, 'hor': hor, 'amb': ambn, 'amb_bg': bg_amb}
    return w

def sun(name='Sun', energy=3.2, rot=(math.radians(50), 0, math.radians(-35)), color='#0000FF', angle=3.0):
    """blue on purpose: toon() reads the sun from the blue channel (rich_mood() sets a real colour)"""
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = energy
    ld.color = col(color)[:3]
    ld.angle = math.radians(angle)
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = rot
    return o

def camera(name, c, lens=35, dof_fstop=None, clip_end=400):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'AUTO'
    cd.clip_start = 0.05
    cd.clip_end = clip_end
    cam = bpy.data.objects.new(name, cd)
    c.objects.link(cam)
    tgt = empty(name + '_tgt', c)
    con = cam.constraints.new('TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    if dof_fstop:
        cd.dof.use_dof = True
        cd.dof.focus_object = tgt
        cd.dof.aperture_fstop = dof_fstop
    return cam, tgt

def shot(name, c, f0, f1, keys, lens=35, dof=None, interp='LINEAR', focus=None):
    """keys: [(frac 0..1, cam_loc, tgt_loc, lens or None)]"""
    cam, tgt = camera(name, c, lens, dof)
    if focus is not None and dof:
        cam.data.dof.focus_object = None
        cam.data.dof.focus_distance = focus
    for k in keys:
        fr, cl, tl = k[0], k[1], k[2]
        f = f0 + fr * (f1 - f0)
        K(cam, 'location', f, cl, interp)
        K(tgt, 'location', f, tl, interp)
        if len(k) > 3 and k[3]:
            K(cam.data, 'lens', f, k[3], interp)
    m = bpy.context.scene.timeline_markers.new(name, frame=int(f0))
    m.camera = cam
    return cam, tgt

def compositor_bloom(threshold=0.92, size=6, strength=0.35):
    sc = bpy.context.scene
    try:
        ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree')
        sc.compositing_node_group = ng
        rl = ng.nodes.new('CompositorNodeRLayers')
        gl = ng.nodes.new('CompositorNodeGlare')
        info = {s.name: s.type for s in gl.inputs}
        print('GLARE INPUTS', info, [p.identifier for p in gl.bl_rna.properties if not p.is_readonly][:40])
        try:
            gl.glare_type = 'BLOOM'
        except Exception:
            for s in gl.inputs:
                if s.name == 'Type':
                    s.default_value = 'Bloom'
        for nm, v in (('Threshold', threshold), ('Strength', strength), ('Size', size / 9.0 if size > 1 else size),
                      ('Quality', 'Medium')):
            for s in gl.inputs:
                if s.name == nm:
                    try:
                        s.default_value = v
                    except Exception as e:
                        print('glare set', nm, e)
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        go = ng.nodes.new('NodeGroupOutput')
        ng.links.new(rl.outputs['Image'], _sock(gl, 'Image'))
        ng.links.new(_sock(gl, 'Image', out=True), go.inputs[0])
        return ng
    except Exception as e:
        print('COMPOSITOR FAIL', e)
        return None

# ---------------------------------------------------------------- character
HEAD_R = 0.5

def _fdir(a, e):
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))

def fpt(u, v, h=0.006, R=HEAD_R):
    return _fdir(u / R, v / R) * (R + h)

def ellipse_uv(cx, cy, rx, ry, n=20, t0=0.0, t1=2 * math.pi):
    return [(cx + rx * math.cos(t0 + (t1 - t0) * i / n), cy + ry * math.sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]

class Char:
    def __init__(self, name, c, loc=(0, 0, 0), rot_z=0.0, scale=0.42, shirt='#2E9E9A', hair='#8A4B1E',
                 hair_hi='#B8733A', towel=None, skin='#F4F1EC', pocket=True):
        self.name, self.c = name, c
        self.root = empty(name + '_root', c, loc)
        self.root.rotation_euler.z = rot_z
        self.root.scale = (scale,) * 3
        self.upper = empty(name + '_upper', c, (0, 0, 1.95), parent=self.root)
        self.lean = 0.0
        self.bob = 0.0
        self.m_skin = toon('skin', skin, '#CFC8DA', lo=0.28, hi=0.50, rim=True)
        self.m_shirt = toon('shirt_' + shirt, shirt, k=0.7, rim=True)
        self.m_hair = toon('hair_' + hair, hair, shadow_hex(hair, 0.62), rim=True)
        self.m_limb = toon('limb', '#33282A', '#241C20', rim=True)
        self.m_black = flat('face_black', '#16110F')
        self.m_white = flat('face_white', '#FFFFFF')
        self.m_red = flat('tongue', '#E0505A')
        self.m_hi = flat('hair_hi_' + hair_hi, hair_hi)
        self.m_shoe = toon('shoe', '#6B4226')
        # body (bean)
        me = sphere_mesh(name + '_body', 1.0, 32, 16)
        for v in me.vertices:
            z = v.co.z
            t = 1.0 - 0.13 * max(0.0, z)
            v.co.x *= 0.44 * t
            v.co.y *= 0.37 * t
            v.co.z *= 0.76
        self.body = mk(name + '_body', me, c, (0, 0, 0.72), parent=self.upper, mat=self.m_shirt)
        outline(self.body, 0.03)
        # towel / collar ring
        if towel:
            prof = [(0.36 + 0.075 * math.cos(t), 0.075 * math.sin(t) * 0.8) for t in
                    [2 * math.pi * i / 10 for i in range(10)]]
            self.towel = lathe(name + '_towel', c, prof, (0, 0, 1.36), toon('towel_' + towel, towel), self.upper,
                               seg=28, closed=True, ol=0.025, scale=(1, 0.86, 1))
        if pocket:
            def bsurf(x, z, h=0.012):
                tz = z / 0.76
                t = 1.0 - 0.13 * max(0.0, tz)
                rx, ry = 0.44 * t, 0.37 * t
                q = max(0.0, 1 - (x / rx) ** 2 - tz ** 2)
                return Vector((x, -ry * math.sqrt(q), z)) * (1 + h)
            pk = [(0.08, 0.32), (0.08, 0.14), (0.13, 0.08), (0.24, 0.08), (0.27, 0.14), (0.27, 0.32), (0.08, 0.32)]
            pts = [tuple(bsurf(x, z)) for (x, z) in pk]
            curve_obj(name + '_pocket', pts, c, bevel=0.012, mat=flat('pocket_' + shirt, shadow_hex(shirt, 0.6)),
                      parent=self.body)
        # head
        self.head = mk(name + '_head', sphere_mesh(name + '_head', HEAD_R, 40, 20), c, (0, 0, 1.78),
                       parent=self.upper, mat=self.m_skin)
        outline(self.head, 0.03)
        self._hair(hair)
        self._face()
        # arms (NURBS from shoulder through elbow-control to hand), parented to upper
        self.arms, self.hands = {}, {}
        for side, sx in (('L', -1), ('R', 1)):
            sh = (0.33 * sx, 0, 1.1)
            el = (0.62 * sx, 0, 0.72)
            ha = (0.6 * sx, 0, 0.32)
            a = curve_obj(f'{name}_arm{side}', [sh, el, ha], c, bevel=0.042, mat=self.m_limb, parent=self.upper,
                          kind='NURBS', order=3, res=12)
            self.arms[side] = a
            self.hands[side] = mk(f'{name}_hand{side}', sphere_mesh(f'{name}_hand{side}', 0.085, 16, 8), c, ha,
                                  parent=self.upper, mat=self.m_limb)
        # legs, parented to root
        self.legs, self.shoes = {}, {}
        for side, sx in (('L', -1), ('R', 1)):
            hip = (0.15 * sx, 0, 1.98)
            kn = (0.17 * sx, -0.05, 1.0)
            ft = (0.17 * sx, 0, 0.1)
            l = curve_obj(f'{name}_leg{side}', [hip, kn, ft], c, bevel=0.045, mat=self.m_limb, parent=self.root,
                          kind='NURBS', order=3, res=12)
            self.legs[side] = l
            s = mk(f'{name}_shoe{side}', sphere_mesh(f'{name}_shoe{side}', 1.0, 16, 8), c, (ft[0], ft[1] - 0.06, 0.07),
                   scale=(0.11, 0.19, 0.075), parent=self.root, mat=self.m_shoe)
            outline(s, 0.25)
            self.shoes[side] = s
        self.extras = {}

    # ---- hair: bowl cut shell
    def _hair(self, hair):
        R = HEAD_R * 1.04
        NA, NT = 64, 14
        bm = bmesh.new()
        top = bm.verts.new((0, 0, R))

        def cutoff(a):
            x = ((1 + math.cos(a)) / 2 - 0.35) / 0.5
            x = max(0.0, min(1.0, x))
            s_ = x * x * (3 - 2 * x)
            return -0.45 + 0.95 * s_
        cols = []
        for i in range(NA):
            a = 2 * math.pi * i / NA
            ce = cutoff(a)
            col_ = []
            for j in range(1, NT + 1):
                e = math.pi / 2 - (math.pi / 2 - ce) * j / NT
                col_.append(bm.verts.new(tuple(_fdir(a, e) * R)))
            cols.append(col_)
        for i in range(NA):
            A, B = cols[i], cols[(i + 1) % NA]
            bm.faces.new((top, B[0], A[0]))
            for j in range(NT - 1):
                bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = _bm_to(self.name + '_hair', bm)
        self.hair = mk(self.name + '_hair', me, self.c, (0, 0, 0), parent=self.head, mat=self.m_hair)
        so = self.hair.modifiers.new('Thick', 'SOLIDIFY')
        so.thickness = 0.06
        so.offset = 1.0
        outline(self.hair, 0.03)
        self.hair.visible_shadow = False
        # highlight strokes
        for i, (u0, v0, du, dv) in enumerate(((-0.25, 0.33, 0.16, 0.08), (-0.05, 0.38, 0.15, 0.05), (0.15, 0.36, 0.13, -0.02))):
            pts = []
            for k in range(8):
                t = k / 7
                u = u0 + du * t
                v = v0 + dv * t + 0.03 * math.sin(t * math.pi)
                pts.append(tuple(_fdir(u / HEAD_R, v / HEAD_R) * (R + 0.068)))
            curve_obj(f'{self.name}_hairhi{i}', pts, self.c, bevel=0.016, mat=self.m_hi, parent=self.head,
                      radii=[0.4 + 0.6 * math.sin(math.pi * k / 7) for k in range(8)])

    # ---- face parts (variants toggled with hide_render)
    def _fill(self, nm, uvs, mat, h=0.006, center=None):
        pts = [fpt(u, v, h) for (u, v) in uvs]
        cu = center if center is not None else (sum(p[0] for p in uvs) / len(uvs), sum(p[1] for p in uvs) / len(uvs))
        cpt = fpt(cu[0], cu[1], h)
        me = poly_mesh(nm, [tuple(p - cpt) for p in pts])
        return mk(nm, me, self.c, tuple(cpt), parent=self.head, mat=mat, smooth=False)

    def _line(self, nm, uvs, w=0.022, h=0.008, mat=None, radii=None):
        pts = [tuple(fpt(u, v, h)) for (u, v) in uvs]
        return curve_obj(nm, pts, self.c, bevel=w, mat=mat or self.m_black, parent=self.head, radii=radii)

    def _face(self):
        n = self.name
        self.face = {'eyes': {}, 'brows': {}, 'mouth': {}}
        E = self.face['eyes']
        ex, ey = 0.155, 0.03
        # normal eyes
        E['normal'] = []
        for s in (-1, 1):
            o = self._fill(f'{n}_eyeN{s}', ellipse_uv(s * ex, ey, 0.052, 0.082, 20)[:-1], self.m_black, 0.006,
                           center=(s * ex, ey))
            hl = self._fill(f'{n}_eyeNh{s}', ellipse_uv(s * ex + 0.018, ey + 0.035, 0.017, 0.017, 10)[:-1],
                            self.m_white, 0.009)
            hl.parent = o
            hl.location = tuple(Vector(hl.location) - Vector(o.location))
            E['normal'] += [o]
        # happy ∩
        E['happy'] = [self._line(f'{n}_eyeH{s}', [(s * ex + 0.065 * math.cos(t), ey - 0.025 + 0.06 * math.sin(t))
                                                   for t in [math.pi * i / 12 for i in range(13)]], 0.02)
                      for s in (-1, 1)]
        # tired: lower half filled + drooping lid line
        E['tired'] = []
        for s in (-1, 1):
            half = ellipse_uv(s * ex, ey, 0.055, 0.06, 12, math.pi, 2 * math.pi)
            o = self._fill(f'{n}_eyeT{s}', half, self.m_black, 0.006)
            lid = self._line(f'{n}_eyeTl{s}', [(s * ex - 0.075, ey + 0.006 - 0.012 * s * 0), (s * ex, ey + 0.004), (s * ex + 0.075 * 1, ey - 0.002)] if s > 0 else [(s * ex - 0.075, ey - 0.002), (s * ex, ey + 0.004), (s * ex + 0.075, ey + 0.006)], 0.016)
            E['tired'] += [o, lid]
        # wide (surprised / disgusted)
        E['wide'] = []
        for s in (-1, 1):
            o = self._fill(f'{n}_eyeW{s}', ellipse_uv(s * ex, ey + 0.01, 0.075, 0.095, 22)[:-1], self.m_white, 0.005,
                           center=(s * ex, ey + 0.01))
            ring = self._line(f'{n}_eyeWr{s}', ellipse_uv(s * ex, ey + 0.01, 0.078, 0.098, 24), 0.014, 0.007)
            p = self._fill(f'{n}_eyeWp{s}', ellipse_uv(s * ex - s * 0.012, ey + 0.0, 0.022, 0.026, 10)[:-1],
                           self.m_black, 0.01)
            E['wide'] += [o, ring, p]
        # brows
        B = self.face['brows']

        def brow(s, lift_in, lift_out, base=0.155, arch=0.015):
            pts = []
            for k in range(7):
                t = k / 6
                u = s * (ex + 0.075 - 0.15 * t)  # outer -> inner
                v = base + lift_out * (1 - t) + lift_in * t + arch * math.sin(math.pi * t)
                pts.append((u, v))
            return pts
        rad = [0.55, 0.9, 1.1, 1.15, 1.1, 0.95, 0.75]
        B['neutral'] = [self._line(f'{n}_brN{s}', brow(s, 0.0, -0.01), 0.026, radii=rad) for s in (-1, 1)]
        B['up'] = [self._line(f'{n}_brU{s}', brow(s, 0.03, 0.02, 0.185, 0.03), 0.026, radii=rad) for s in (-1, 1)]
        B['sad'] = [self._line(f'{n}_brS{s}', brow(s, 0.045, -0.025, 0.155), 0.026, radii=rad) for s in (-1, 1)]
        B['angry'] = [self._line(f'{n}_brA{s}', brow(s, -0.04, 0.02, 0.165), 0.026, radii=rad) for s in (-1, 1)]
        # mouths
        M = self.face['mouth']
        my = -0.19
        M['smile'] = [self._line(f'{n}_mS', [(u, my + 0.045 * (u / 0.09) ** 2 - 0.01) for u in
                                             [-0.09 + 0.18 * i / 12 for i in range(13)]], 0.02)]
        grin = [(0.12, my + 0.03), (-0.12, my + 0.03)] + [(-0.12 * math.cos(math.pi * i / 14), my + 0.03 - 0.12 * math.sin(math.pi * i / 14)) for i in range(1, 14)]
        g = self._fill(f'{n}_mG', grin, self.m_black, 0.006, center=(0, my - 0.02))
        teeth = self._fill(f'{n}_mGt', [(-0.1, my + 0.022), (0.1, my + 0.022), (0.09, my - 0.015), (-0.09, my - 0.015)],
                           self.m_white, 0.009)
        tongue = self._fill(f'{n}_mGtg', ellipse_uv(0, my - 0.07, 0.055, 0.028, 12)[:-1], self.m_red, 0.009)
        M['grin'] = [g, teeth, tongue]
        o_ = self._fill(f'{n}_mO', ellipse_uv(0, my - 0.02, 0.045, 0.06, 16)[:-1], self.m_black, 0.006,
                        center=(0, my - 0.02))
        o_t = self._fill(f'{n}_mOt', ellipse_uv(0, my - 0.055, 0.03, 0.017, 10)[:-1], self.m_red, 0.009)
        M['open'] = [o_, o_t]
        M['wavy'] = [self._line(f'{n}_mW', [(u, my - 0.01 + 0.014 * math.sin(u * 55)) for u in
                                            [-0.1 + 0.2 * i / 20 for i in range(21)]], 0.017)]
        M['flat'] = [self._line(f'{n}_mF', [(-0.06, my - 0.01), (0.06, my - 0.005)], 0.018)]
        M['frown'] = [self._line(f'{n}_mFr', [(u, my - 0.03 - 0.04 * (u / 0.08) ** 2 + 0.04) for u in
                                              [-0.08 + 0.16 * i / 10 for i in range(11)]], 0.019)]
        for grp in self.face.values():
            for objs in grp.values():
                for o in objs:
                    o.visible_shadow = False
                    for ch_ in o.children:
                        ch_.visible_shadow = False
        self.expr(0, 'normal', 'neutral', 'smile')

    def expr(self, f, eyes='normal', brows='neutral', mouth='smile'):
        for grp, choice in (('eyes', eyes), ('brows', brows), ('mouth', mouth)):
            for k, objs in self.face[grp].items():
                for o in objs:
                    o.hide_render = (k != choice)
                    o.hide_viewport = False
                    o.keyframe_insert('hide_render', frame=f)

    def blink(self, f):
        for o in self.face['eyes']['normal']:
            K(o, 'scale', f - 1, (1, 1, 1))
            K(o, 'scale', f + 1, (1, 1, 0.12))
            K(o, 'scale', f + 3, (1, 1, 1))

    # ---- posing
    def _hip_root(self, sx):
        lean = self.lean
        hl = Vector((0.15 * sx, 0, 0.04))
        R = Matrix.Rotation(lean, 3, 'X')
        return Vector((0, 0, 1.95 + self.bob)) + R @ hl

    def pose(self, f, la=None, ra=None, ll=None, rl=None, bob=None, lean=None, interp='BEZIER'):
        """la/ra: (elbow_ctrl, hand) in upper space. ll/rl: (knee_ctrl, foot) in root space."""
        if bob is not None:
            self.bob = bob
        if lean is not None:
            self.lean = lean
        K(self.upper, 'location', f, (0, 0, 1.95 + self.bob), interp)
        K(self.upper, 'rotation_euler', f, (self.lean, 0, 0), interp)
        for side, arm in (('L', la), ('R', ra)):
            if arm is None:
                continue
            sp = self.arms[side].data.splines[0]
            el, ha = arm
            sp.points[1].co = (*el, 1.0)
            sp.points[2].co = (*ha, 1.0)
            K(sp.points[1], 'co', f, None, interp)
            K(sp.points[2], 'co', f, None, interp)
            K(self.hands[side], 'location', f, ha, interp)
        for side, sx, leg in (('L', -1, ll), ('R', 1, rl)):
            sp = self.legs[side].data.splines[0]
            hip = self._hip_root(sx)
            sp.points[0].co = (*hip, 1.0)
            K(sp.points[0], 'co', f, None, interp)
            if leg is None:
                continue
            kn, ft = leg
            sp.points[1].co = (*kn, 1.0)
            sp.points[2].co = (*ft, 1.0)
            K(sp.points[1], 'co', f, None, interp)
            K(sp.points[2], 'co', f, None, interp)
            K(self.shoes[side], 'location', f, (ft[0], ft[1] - 0.06, max(0.07, ft[2] - 0.03)), interp)

    # convenient presets (upper space for arms)
    @staticmethod
    def arm_down(s):
        return ((0.6 * s, 0.0, 0.72), (0.58 * s, 0.0, 0.3))

    @staticmethod
    def arm_up(s, spread=0.75):
        return ((0.75 * s, 0.0, 1.45), (spread * s, -0.05, 2.25))

    @staticmethod
    def leg_stand(s, spread=0.17):
        return ((spread * s + 0.02 * s, -0.08, 1.0), (spread * s, 0.0, 0.1))

    def stand(self, f, la=None, ra=None, interp='BEZIER', bob=0.0, lean=0.0, spread=0.17):
        self.pose(f, la or self.arm_down(-1), ra or self.arm_down(1), self.leg_stand(-1, spread),
                  self.leg_stand(1, spread), bob=bob, lean=lean, interp=interp)

    def move(self, f, loc=None, rz=None, interp='BEZIER'):
        if loc is not None:
            K(self.root, 'location', f, loc, interp)
        if rz is not None:
            K(self.root, 'rotation_euler', f, (0, 0, rz), interp)

    def head_rot(self, f, r, interp='BEZIER'):
        K(self.head, 'rotation_euler', f, r, interp)

    def walk(self, f0, f1, p0, p1, cadence=2.0, step=0.3, arms=True, la=None, ra=None, bounce=0.05, lean=0.08):
        """root moves p0->p1 linearly; legs cycle. cadence = full cycles per second."""
        K(self.root, 'location', f0, p0, 'LINEAR')
        K(self.root, 'location', f1, p1, 'LINEAR')
        f = f0
        while f <= f1:
            ph = 2 * math.pi * cadence * (f - f0) / 30.0
            legs = []
            for sx, off in ((-1, 0.0), (1, math.pi)):
                p = ph + off
                y = -step * math.sin(p)
                lift = 0.16 * max(0.0, math.cos(p))
                ft = (0.17 * sx, y, 0.1 + lift)
                kn = (0.18 * sx, y * 0.5 - 0.22, 1.05 + lift * 0.6)
                legs.append((kn, ft))
            bob = bounce * abs(math.cos(ph))
            if arms:
                sw = 0.22 * math.sin(ph)
                la_ = la or ((-0.6, -sw * 0.5, 0.72), (-0.55, -sw, 0.33))
                ra_ = ra or ((0.6, sw * 0.5, 0.72), (0.55, sw, 0.33))
            else:
                la_, ra_ = la, ra
            self.pose(f, la_, ra_, legs[0], legs[1], bob=bob, lean=lean, interp='LINEAR')
            f += 2


def attach(o, parent, loc_m=(0, 0, 0), rot=(0, 0, 0), char_scale=0.42):
    o.parent = parent
    o.location = Vector(loc_m) / char_scale
    o.rotation_euler = rot
    o.scale = (1 / char_scale,) * 3
    return o

def freeze_boundaries(bounds, objs):
    """last key before each shot boundary holds, so a pose never drifts into the next shot"""
    apply_interp()
    ids = list(objs) + [o.data for o in objs if o.type == 'CURVE']
    n = 0
    for idb in ids:
        for fc in fcurves_of(idb):
            kps = fc.keyframe_points
            for i in range(len(kps) - 1):
                a, b = kps[i].co.x, kps[i + 1].co.x
                for B in bounds:
                    if a < B <= b:
                        if kps[i].interpolation != 'CONSTANT':
                            kps[i].interpolation = 'CONSTANT'
                            n += 1
                        break
    return n

def sun_key(sun_obj, f, cam_loc, tgt_loc, side=1, elev=48, energy=3.2, color=None):
    """sun from the side of the view, per shot. color is ignored: use mood() for the light colour"""
    fwd = Vector(tgt_loc) - Vector(cam_loc)
    fwd.z = 0
    if fwd.length < 1e-4:
        fwd = Vector((0, 1, 0))
    fwd.normalize()
    d = Matrix.Rotation(-math.radians(38) * side, 3, 'Z') @ fwd
    e = math.radians(elev)
    L = Vector((d.x * math.cos(e), d.y * math.cos(e), -math.sin(e)))
    rot = L.to_track_quat('-Z', 'Y').to_euler()
    K(sun_obj, 'rotation_euler', f, rot, 'CONSTANT')
    K(sun_obj.data, 'energy', f, energy, 'CONSTANT')
    sun_obj.data.color = (0, 0, 1)

def world_key(f, top, hor, amb, strength=0.0):
    """sky per shot. Ambient stays 0: it would leak into the lamp channels of toon()"""
    h = HANDLES['WORLD']
    K(h['top'].outputs[0], 'default_value', f, col(top), 'CONSTANT')
    K(h['hor'].outputs[0], 'default_value', f, col(hor), 'CONSTANT')
    K(h['amb'].outputs[0], 'default_value', f, col(amb), 'CONSTANT')
    K(h['amb_bg'].inputs['Strength'], 'default_value', f, 0.0, 'CONSTANT')

def face_dir(dx, dy):
    return math.atan2(dx, -dy)
