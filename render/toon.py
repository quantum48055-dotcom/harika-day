"""Toon look helpers: Shader-to-RGB ramp materials, sky world, color-script lights, Line Art.
Driven by story/style.json. Functions only; guards API differences with bpy.app.version."""
import math

import bpy


def hex_rgb(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def eevee_engine_id():
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    for cand in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        if cand in ids:
            return cand
    return None


def toon_material(name, base_hex, style, seg):
    """Diffuse -> Shader to RGB -> constant ramp (shadow/base/highlight) -> Emission."""
    ramp_spec = style["toon_ramp"]
    base = hex_rgb(base_hex)
    shadow = mix(base, hex_rgb(seg["shadow_tint"]), ramp_spec["shadow_mix"])
    high = mix(base, hex_rgb(seg["key_color"]), ramp_spec["highlight_mix"])
    cols = {"shadow": shadow, "base": base, "highlight": high}
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = ramp_spec["interpolation"]
    els = ramp.color_ramp.elements
    stops = ramp_spec["stops"]
    while len(els) < len(stops):
        els.new(0.5)
    for el, (pos, key) in zip(els, stops):
        el.position = pos
        el.color = (*cols[key], 1.0)
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(dif.outputs["BSDF"], s2r.inputs["Shader"])
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    mat.diffuse_color = (*base, 1.0)
    return mat


def sky_world(scene, seg, strength=0.35):
    """Vertical gradient sky_bottom -> sky_top on the view direction; dim so it barely lights."""
    world = bpy.data.worlds.new("sky")
    scene.world = world
    if bpy.app.version < (5, 0, 0):
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*hex_rgb(seg["sky_bottom"]), 1)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (*hex_rgb(seg["sky_top"]), 1)
    # Camera rays see the full gradient; lighting uses a flat dim fill so the toon ramp stays clean.
    lp = nt.nodes.new("ShaderNodeLightPath")
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_light = nt.nodes.new("ShaderNodeBackground")
    bg_light.inputs["Color"].default_value = (*hex_rgb(seg["fill_color"]), 1)
    bg_light.inputs["Strength"].default_value = strength
    mixs = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg_cam.inputs["Color"])
    nt.links.new(lp.outputs["Is Camera Ray"], mixs.inputs["Fac"])
    nt.links.new(bg_light.outputs["Background"], mixs.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mixs.inputs[2])
    nt.links.new(mixs.outputs["Shader"], out.inputs["Surface"])
    return world


def key_light(scene, coll, seg, energy_scale=0.4):
    """Sun from the segment's key angle [elevation, azimuth] deg. Strength scaled so lit faces sit
    in the ramp's base band and only grazing faces reach the highlight."""
    elev, azim = (math.radians(a) for a in seg["key_angle_deg"])
    sun = bpy.data.lights.new("key_sun", "SUN")
    sun.color = hex_rgb(seg["key_color"])
    sun.energy = seg["key_energy"] * energy_scale
    if hasattr(sun, "angle"):
        sun.angle = math.radians(2.0)
    ob = bpy.data.objects.new("key_sun", sun)
    # Blender sun points down -Z; tilt it so light arrives from elevation/azimuth.
    ob.rotation_euler = (math.pi / 2 - elev, 0.0, azim)
    coll.objects.link(ob)
    return ob


def line_art(scene, source_coll, camera, style, preview_scale):
    """Grease Pencil Line Art on the cast + key-prop collection only (G3). Returns the GP object,
    or None when this Blender has no GP v3 Line Art (logged by the caller)."""
    la = style["line_art"]
    if not hasattr(bpy.data, "grease_pencils"):
        return None
    gp = bpy.data.grease_pencils.new("line_art")
    ob = bpy.data.objects.new("line_art", gp)
    scene.collection.objects.link(ob)
    layer = gp.layers.new("lines")
    mat = bpy.data.materials.new("line_ink")
    bpy.data.materials.create_gpencil_data(mat)
    mat.grease_pencil.color = (*hex_rgb(la["color"]), la["opacity"])
    gp.materials.append(mat)
    mod = ob.modifiers.new("line_art", "LINEART")
    mod.source_type = "COLLECTION"
    mod.source_collection = source_coll
    mod.target_layer = layer.name
    mod.target_material = mat
    mod.use_custom_camera = True
    mod.source_camera = camera
    # radius is in world units; tuned so ~2.2 px at 1080 lines read at the shot's distance.
    mod.radius = 0.007 * la["weights_px_1080"]["characters"] / 2.2
    mod.opacity = la["opacity"]
    mod.use_crease = True
    mod.crease_threshold = math.radians(la["crease_deg"])
    return ob
