import bpy
print("ENGINES", [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items])
s = bpy.context.scene
print("HAS_EEVEE", hasattr(s, "eevee"))
print("EEVEE_PROPS", [p for p in dir(s.eevee) if not p.startswith("_")][:80])
print("NODE ShaderToRGB", hasattr(bpy.types, "ShaderNodeShaderToRGB"))
print("SCENE COMPOSITOR", hasattr(s, "compositing_node_group"), hasattr(s, "node_tree"))
print("VIEW", [e.identifier for e in s.view_settings.bl_rna.properties['view_transform'].enum_items])
print("MAT", [p for p in dir(bpy.types.Material) if 'backface' in p or 'blend' in p or 'surface_render' in p])
print("FONT", bpy.data.fonts.keys())
