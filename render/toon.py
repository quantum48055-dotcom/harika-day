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


def luminance(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def shadow_color(base, tint, shadow_mix, max_ratio=0.8):
    """Darken toward the tint by multiply (never brightens dark bases, keeps leaves saturated):
    base x mix(1, tint/max(tint), shadow_mix), then clamp luminance to <= max_ratio x base."""
    peak = max(max(tint), 1e-6)
    filt = mix((1.0, 1.0, 1.0), tuple(t / peak for t in tint), shadow_mix)
    sh = tuple(b * f for b, f in zip(base, filt))
    lb, ls = luminance(base), luminance(sh)
    if lb > 1e-6 and ls > max_ratio * lb:
        k = max_ratio * lb / ls
        sh = tuple(c * k for c in sh)
    return sh


def eevee_engine_id():
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    for cand in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        if cand in ids:
            return cand
    return None


def night_grade(cols, seg):
    """Loop 17: a segment's optional "grade" {"mul": hex, "amount": 0..1} multiplies every toon band
    (set and cast alike) toward a moonlit colour, so night reads blue and the cast dims with the room.
    Flat emission glows (lamp, pools, moon) are not toon materials and stay warm/bright."""
    g = seg.get("grade")
    if not g:
        return cols
    f = mix((1.0, 1.0, 1.0), hex_rgb(g["mul"]), g.get("amount", 1.0))
    return {k: tuple(c * m for c, m in zip(v, f)) for k, v in cols.items()}


def toon_material(name, base_hex, style, seg):
    """Diffuse -> Shader to RGB -> constant ramp (shadow/base/highlight) -> Emission."""
    ramp_spec = style["toon_ramp"]
    base = hex_rgb(base_hex)
    shadow = shadow_color(base, hex_rgb(seg["shadow_tint"]), ramp_spec["shadow_mix"],
                          ramp_spec.get("shadow_max_lum_ratio", 0.8))
    high = mix(base, hex_rgb(seg["key_color"]), ramp_spec["highlight_mix"])
    # loop 9: per-material lift toward the base colour (1.0 = flat). Lids shade flat so a closed
    # lid reads as skin with no embossed dome rings; the visor keeps its colour in side view.
    ovs = style.get("toon_overrides", {})
    # loop 15: cast lids (lid_<name>) shade flat like Harika's
    ov = ovs.get(name) or (ovs.get("lid_harika", {}) if name.startswith("lid_") else {})
    shadow = mix(shadow, base, ov.get("shadow_lift", 0.0))
    high = mix(high, base, ov.get("highlight_lift", 0.0))
    cols = {"shadow": shadow, "base": base, "highlight": high}
    cols = night_grade(cols, seg)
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
    # loop 24: a low sun (golden hour) lights flat ground at a grazing angle, so lit lawn and cast
    # shadow both fell below the base stop and no shadow showed. A segment may scale the stops
    # (style.json ramp_stop_scale) so the lit side reads as base and only cast shadow as shadow.
    scale = seg.get("ramp_stop_scale", 1.0)
    for el, (pos, key) in zip(els, stops):
        el.position = pos * scale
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
    if hasattr(sun, "angle"):   # loop 24: a segment may sharpen its cast shadows (golden hour)
        sun.angle = math.radians(seg.get("sun_angle_deg", 2.0))
    if "shadow_filter_radius" in seg and hasattr(sun, "shadow_filter_radius"):
        sun.shadow_filter_radius = seg["shadow_filter_radius"]
    ob = bpy.data.objects.new("key_sun", sun)
    # Blender sun points down -Z; tilt it so light arrives from elevation/azimuth.
    ob.rotation_euler = (math.pi / 2 - elev, 0.0, azim)
    coll.objects.link(ob)
    return ob


# Loop 4 calibration: GP v3 Line Art radius 0.03 drew ~2 px lines at 480x270 with a 28 mm lens
# at ~4.7 m, i.e. radius ~= 1.2 x px x metres-per-pixel (measured on s06, frame 1100).
LINE_ART_CAL = 1.2


def line_radius(style, camera, res_x, preview_scale, subject_dist_m):
    """World radius so character lines land at weights_px_1080 x preview_scale pixels at the
    subject distance, floored at min_px_preview so they stay visible in 480x270 previews."""
    la = style["line_art"]
    px = la["weights_px_1080"]["characters"] * (preview_scale if la.get("scale_with_resolution") else 1)
    px = max(px, la.get("min_px_preview", 1.6))
    sensor = getattr(camera.data, "sensor_width", 36.0)
    m_per_px = subject_dist_m * sensor / (camera.data.lens * res_x)
    return LINE_ART_CAL * px * m_per_px, px


def stroke_count(ob, frame):
    """Evaluated Line Art stroke count at a frame (asserted > 0 by the build)."""
    scene = bpy.context.scene
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    gp = ob.evaluated_get(dg).data
    n = 0
    for layer in gp.layers:
        for fr in layer.frames:
            n += len(fr.drawing.strokes)
    return n


def line_art(scene, source_coll, camera, style, preview_scale, subject_dist_m=5.0):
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
    # radius is in world units: computed from metres-per-pixel at the subject distance.
    mod.radius, _ = line_radius(style, camera, scene.render.resolution_x, preview_scale,
                                subject_dist_m)
    mod.opacity = la["opacity"]
    mod.use_crease = True
    mod.crease_threshold = math.radians(la["crease_deg"])
    # loop 7: clothes sit just outside the body, so intersection lines draw jagged seams where
    # shells touch; silhouettes/borders already outline every piece. Chain smoothing joins dashes.
    if hasattr(mod, "use_intersection"):
        mod.use_intersection = bool(la.get("intersections", False))
    if hasattr(mod, "smooth_tolerance"):
        mod.smooth_tolerance = la.get("smooth_tolerance", 0.1)
    if hasattr(mod, "chaining_image_threshold"):
        mod.chaining_image_threshold = la.get("chain_image_threshold", 0.01)
    return ob
