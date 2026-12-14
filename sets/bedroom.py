"""Harika's bedroom (P2, loop 16). Data in sets/bedroom.json. Functions only, seeded.

Room centred on the origin: back wall at +y, window in the left (-x) wall over the bed head
(invented rooftops and the sky outside), door ajar in the right (+x) wall. The walls cast no
shadows so the room reads as an evenly lit toon set; the window's light is painted as a flat
"sun patch" on the back wall or floor, projected from the time-of-day key direction.
Key props (bedside lamp, sketchbook, backpack) go to props_coll, the Line Art source; set
geometry never does (G3). No text objects anywhere."""
import json
import math
import os
import random

import bpy
from mathutils import Vector

from sets import geo

HERE = os.path.dirname(os.path.abspath(__file__))


def load_spec():
    with open(os.path.join(HERE, "bedroom.json")) as fh:
        return json.load(fh)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def glow_material(name, hex_color, strength=1.0):
    """Flat emission (unlit): sky discs, lamp glow, sun patch."""
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*hex_rgb(hex_color), 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mat.diffuse_color = (*hex_rgb(hex_color), 1.0)
    return mat


def mix_hex(a, b, t):
    ca = [int(a.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ca, cb))


def graded_hex(hex_color, seg):
    """The colour a toon material's base band shows after the segment's night grade (render/toon.night_grade),
    as sRGB hex, so flat glows can be mixed against it."""
    g = (seg or {}).get("grade")
    if not g:
        return hex_color
    base = [int(hex_color.lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    mul = [int(g["mul"].lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in base]
    mlin = [(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in mul]
    amt = g.get("amount", 1.0)
    out = [b * (1 + (mm - 1) * amt) for b, mm in zip(lin, mlin)]
    srgb = [(12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) for v in out]
    return "#" + "".join(f"{round(max(0.0, min(1.0, v)) * 255):02X}" for v in srgb)


def no_shadow(ob):
    if hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    return ob


def quad(name, pts, mat, coll):
    """One flat polygon from 3+ world points."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [list(range(len(pts)))])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def key_dir(seg):
    """Direction the key light travels (same convention as render/toon.key_light)."""
    elev, azim = (math.radians(a) for a in seg["key_angle_deg"])
    c, s = math.cos(elev), math.sin(elev)
    return Vector((-c * math.sin(azim), c * math.cos(azim), -s)).normalized()


def sun_patch(sp, seg, coll, m):
    """Project the window rectangle along the key direction onto the back wall (all corners above
    the floor) or the floor (corners clamped inside the room). Returns the patch object or None."""
    if seg is None or "patch" not in m:
        return None
    rm, win = sp["room"], sp["window"]
    d = key_dir(seg)
    if d.x <= 0.05:   # light not coming in through the left-wall window
        return None
    xw = -rm["w"] / 2
    yb = rm["d"] / 2 - 0.004
    corners = [Vector((xw, y, z)) for y, z in ((win["y0"], win["z0"]), (win["y1"], win["z0"]),
                                               (win["y1"], win["z1"]), (win["y0"], win["z1"]))]
    hits = []
    if d.y > 0.05:
        for p in corners:
            t = (yb - p.y) / d.y
            hits.append(p + d * t)
        if all(h.z > 0.02 for h in hits) and all(h.x < rm["w"] / 2 for h in hits):
            return no_shadow(quad("sunpatch_wall", hits, m["patch_wall"], coll))
    hits = []
    for p in corners:
        t = (p.z - 0.004) / -d.z
        h = p + d * t
        h.x = min(max(h.x, -rm["w"] / 2 + 0.01), rm["w"] / 2 - 0.01)
        h.y = min(max(h.y, -rm["d"] / 2 + 0.01), rm["d"] / 2 - 0.01)
        hits.append(h)
    return no_shadow(quad("sunpatch_floor", hits, m["patch_floor"], coll))


def build_room(sp, coll, m):
    rm, win, door = sp["room"], sp["window"], sp["door"]
    w, d, h, t = rm["w"], rm["d"], rm["h"], rm["wall_t"]
    obs = [geo.box("floor", (w, d, 0.04), (0, 0, -0.02), m["floor"], coll)]
    obs.append(no_shadow(geo.box("ceiling", (w + 0.2, d + 0.2, 0.06), (0, 0, h + 0.03), m["wall"], coll)))
    x = -w / 2 + 0.3
    while x < w / 2:   # board seams along y
        obs.append(geo.box("floor_seam", (0.012, d, 0.004), (x, 0, 0.002), m["floor_seam"], coll))
        x += 0.3
    walls = []
    # back wall (+y): upper paint + lower wainscot band
    walls.append(geo.box("wall_back", (w, t, h), (0, d / 2 + t / 2, h / 2), m["wall"], coll))
    walls.append(geo.box("wall_back_low", (w, 0.01, 0.9), (0, d / 2 - 0.004, 0.45), m["wall_low"], coll))
    # left wall (-x) with the window opening
    xl = -w / 2 - t / 2
    y0, y1, z0, z1 = win["y0"], win["y1"], win["z0"], win["z1"]
    for name, (ya, yb_, za, zb) in {"below": (-d / 2, d / 2, 0, z0), "above": (-d / 2, d / 2, z1, h),
                                    "front": (-d / 2, y0, z0, z1), "back": (y1, d / 2, z0, z1)}.items():
        walls.append(geo.box(f"wall_left_{name}", (t, yb_ - ya, zb - za),
                             (xl, (ya + yb_) / 2, (za + zb) / 2), m["wall"], coll))
    walls.append(geo.box("wall_left_low", (0.01, d, 0.9), (-w / 2 + 0.004, 0, 0.45), m["wall_low"], coll))
    # right wall (+x) with the door opening
    xr = w / 2 + t / 2
    dy0, dy1, dh = door["y0"], door["y1"], door["h"]
    for name, (ya, yb_, za, zb) in {"front": (-d / 2, dy0, 0, h), "back": (dy1, d / 2, 0, h),
                                    "above": (dy0, dy1, dh, h)}.items():
        walls.append(geo.box(f"wall_right_{name}", (t, yb_ - ya, zb - za),
                             (xr, (ya + yb_) / 2, (za + zb) / 2), m["wall"], coll))
    for ob in walls:
        no_shadow(ob)
    obs += walls
    # skirting boards
    obs.append(geo.box("skirting_back", (w, 0.02, 0.08), (0, d / 2 - 0.01, 0.04), m["skirting"], coll))
    obs.append(geo.box("skirting_left", (0.02, d, 0.08), (-w / 2 + 0.01, 0, 0.04), m["skirting"], coll))
    # window: frame, cross bar, sill, curtains, rod
    f = win["frame"]
    xf = -w / 2 + 0.01
    for name, size, loc in (("win_frame_l", (0.08, f, z1 - z0), (xf, y0 + f / 2, (z0 + z1) / 2)),
                            ("win_frame_r", (0.08, f, z1 - z0), (xf, y1 - f / 2, (z0 + z1) / 2)),
                            ("win_frame_b", (0.08, y1 - y0, f), (xf, (y0 + y1) / 2, z0 + f / 2)),
                            ("win_frame_t", (0.08, y1 - y0, f), (xf, (y0 + y1) / 2, z1 - f / 2)),
                            ("win_bar_v", (0.05, 0.035, z1 - z0), (xf - 0.03, (y0 + y1) / 2, (z0 + z1) / 2)),
                            ("win_bar_h", (0.05, y1 - y0, 0.035), (xf - 0.03, (y0 + y1) / 2, z0 + (z1 - z0) * 0.62)),
                            ("win_sill", (0.2, y1 - y0 + 0.16, 0.04), (-w / 2 + 0.06, (y0 + y1) / 2, z0 - 0.02))):
        obs.append(geo.box(name, size, loc, m["window_frame"], coll))
    for name, yc in (("curtain_front", y0 - 0.12), ("curtain_back", y1 + 0.12)):
        obs.append(geo.box(name, (0.06, 0.26, z1 - z0 + 0.35), (-w / 2 + 0.06, yc, (z0 + z1) / 2 + 0.05),
                           m["curtain"], coll))
    obs.append(geo.cylinder("curtain_rod", 0.015, y1 - y0 + 0.8, (-w / 2 + 0.08, (y0 + y1) / 2, z1 + 0.22),
                            m["furniture_dark"], coll, rot=(math.pi / 2, 0, 0), segments=8))
    # door frame + leaf ajar (hinged at the back jamb, swung into the room)
    for name, size, loc in (("door_jamb_f", (0.14, 0.06, dh), (w / 2, dy0 - 0.03, dh / 2)),
                            ("door_jamb_b", (0.14, 0.06, dh), (w / 2, dy1 + 0.03, dh / 2)),
                            ("door_head", (0.14, dy1 - dy0 + 0.12, 0.06), (w / 2, (dy0 + dy1) / 2, dh + 0.03))):
        obs.append(geo.box(name, size, loc, m["window_frame"], coll))
    a = math.radians(door["open_deg"])
    lw = dy1 - dy0
    hinge = Vector((w / 2 - 0.02, dy1, 0))
    centre = hinge + Vector((-math.sin(a) * lw / 2, -math.cos(a) * lw / 2, dh / 2))
    obs.append(geo.box("door_leaf", (0.04, lw, dh - 0.02), tuple(centre), m["furniture"], coll, rot=(0, 0, a)))
    return obs


def build_bed(sp, coll, m, rng):
    b = sp["bed"]
    x0, x1, y0, y1 = b["x0"], b["x1"], b["y0"], b["y1"]
    fz0, fz1 = b["frame_z"]
    top = b["mattress_top"]
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    obs = [geo.box("bed_frame", (x1 - x0, y1 - y0, fz1 - fz0), (xc, yc, (fz0 + fz1) / 2), m["bed_wood"], coll)]
    for lx in (x0 + 0.05, x1 - 0.05):
        for ly in (y0 + 0.05, y1 - 0.05):
            obs.append(geo.box("bed_leg", (0.07, 0.07, fz0), (lx, ly, fz0 / 2), m["bed_wood"], coll))
    obs.append(geo.box("headboard", (0.06, y1 - y0, 0.85), (x0 + 0.03, yc, 0.425), m["bed_wood"], coll))
    obs.append(geo.cylinder("headboard_cap", (y1 - y0) / 2, 0.06, (x0 + 0.03, yc, 0.85), m["bed_wood"], coll,
                            rot=(0, math.pi / 2, 0), segments=24))
    obs.append(geo.box("footboard", (0.05, y1 - y0, 0.58), (x1 - 0.025, yc, 0.29), m["bed_wood"], coll))
    obs.append(geo.box("mattress", (x1 - x0 - 0.12, y1 - y0 - 0.06, top - fz1), (xc - 0.02, yc, (fz1 + top) / 2),
                       m["mattress"], coll))
    obs.append(geo.sphere("pillow", 0.3, (x0 + 0.3, yc, top + 0.05), m["pillow"], coll, scale=(0.62, 1.25, 0.32),
                          seg=16, rings=8))
    # patchwork quilt over the lower two-thirds, folded back at the top, hanging over the open side
    nx, ny = b["quilt_grid"]
    qx0, qx1 = x0 + 0.62, x1 - 0.07
    qy0, qy1 = y0 - 0.04, y1 - 0.03
    cw, chh = (qx1 - qx0) / nx, (qy1 - qy0) / ny
    for i in range(nx):
        for j in range(ny):
            col = m["quilt"][(i + 2 * j + rng.randrange(2)) % len(m["quilt"])]
            obs.append(geo.box("quilt_patch", (cw - 0.006, chh - 0.006, 0.035),
                               (qx0 + (i + 0.5) * cw, qy0 + (j + 0.5) * chh, top + 0.0175), col, coll))
    obs.append(geo.box("quilt_fold", (0.12, qy1 - qy0, 0.05), (qx0 - 0.04, (qy0 + qy1) / 2, top + 0.03),
                       m["quilt"][0], coll))
    obs.append(geo.box("quilt_drape", (qx1 - qx0, 0.03, 0.26), ((qx0 + qx1) / 2, qy0 - 0.015, top - 0.11),
                       m["quilt"][3], coll))
    return obs


def build_lamp(sp, coll_props, m, tod):
    bs, lp = sp["bedside"], sp["lamp"]
    x, y = bs["xy"]
    sw, sd, sh = bs["size"]
    obs = []
    z = sh + 0.02
    obs.append(geo.cylinder("bedside_lamp_base", lp["base_r"], 0.04, (x, y, z), m["lamp_base"], coll_props))
    obs.append(geo.cylinder("bedside_lamp_stem", 0.012, lp["stem_h"], (x, y, z + lp["stem_h"] / 2),
                            m["lamp_base"], coll_props, segments=8))
    r1, r2 = lp["shade_r"]
    zs = z + lp["stem_h"] + 0.02
    lit = tod in lp["on_tods"]
    obs.append(geo.cylinder("bedside_lamp_shade", r1, lp["shade_h"], (x, y, zs), m["lamp_glow"] if lit
                            else m["lamp_shade"], coll_props, radius2=r2, segments=20))
    light = None
    if lit and lp.get("pool"):
        # loop 17: painted warm pool as stepped rings (toon soft edge), on the left wall around the
        # shade and on the floor below. The wall rings are clipped below the window sill so no glow
        # lands on the glass or the rooftops.
        pl = lp["pool"]
        w_ = sp["room"]["w"]
        zclip = sp["window"]["z0"] - pl.get("clip_below_sill_m", 0.03)
        for i, (ry, rz, _mx) in enumerate(pl["wall_rings"]):
            pts = [(-w_ / 2 + 0.012 + 0.001 * i,   # in front of the wainscot (face at -w/2 + 0.009)
                     y + ry * math.cos(a), min(zs + rz * math.sin(a), zclip))
                   for a in (2 * math.pi * k / 32 for k in range(32))]
            obs.append(no_shadow(quad(f"lamp_pool_wall{i}", pts, m["pool_wall"][i], m["_set_coll"])))
        for i, (r, _mx) in enumerate(pl["floor_rings"]):
            pts = [(x + 0.15 + r * math.cos(a), y - 0.05 + r * math.sin(a), 0.003 + 0.001 * i)
                   for a in (2 * math.pi * k / 32 for k in range(32))]
            obs.append(no_shadow(quad(f"lamp_pool_floor{i}", pts, m["pool_floor"][i], m["_set_coll"])))
    if lit:
        ld = bpy.data.lights.new("lamp_light", "POINT")
        ld.color = hex_rgb(lp["light_color"])
        ld.energy = lp["light_w"]
        if hasattr(ld, "shadow_soft_size"):
            ld.shadow_soft_size = 0.05
        light = bpy.data.objects.new("lamp_light", ld)
        light.location = (x, y, zs - 0.02)
        coll_props.objects.link(light)
    return obs, light


def build_furniture(sp, coll, coll_props, m, rng):
    obs = []
    bs = sp["bedside"]
    (x, y), (sw, sd, sh) = bs["xy"], bs["size"]
    obs.append(geo.box("bedside_table", (sw, sd, sh), (x, y, sh / 2), m["furniture"], coll))
    obs.append(geo.box("bedside_drawer", (sw * 0.8, 0.01, sh * 0.25), (x, y - sd / 2 - 0.004, sh * 0.68),
                       m["furniture_dark"], coll))
    dk = sp["desk"]
    dx, dy = (dk["x0"] + dk["x1"]) / 2, (dk["y0"] + dk["y1"]) / 2
    tz = dk["top_z"]
    obs.append(geo.box("desk_top", (dk["x1"] - dk["x0"], dk["y1"] - dk["y0"], 0.04), (dx, dy, tz - 0.02),
                       m["furniture"], coll))
    for lx in (dk["x0"] + 0.04, dk["x1"] - 0.04):
        for ly in (dk["y0"] + 0.04, dk["y1"] - 0.04):
            obs.append(geo.box("desk_leg", (0.045, 0.045, tz - 0.04), (lx, ly, (tz - 0.04) / 2), m["furniture_dark"],
                               coll))
    cx, cy = dx, dk["y0"] - 0.28
    obs.append(geo.box("chair_seat", (0.36, 0.34, 0.035), (cx, cy, 0.36), m["furniture"], coll))
    obs.append(geo.box("chair_back", (0.36, 0.03, 0.36), (cx, cy - 0.16, 0.56), m["furniture"], coll))
    for lx in (cx - 0.15, cx + 0.15):
        for ly in (cy - 0.14, cy + 0.14):
            obs.append(geo.box("chair_leg", (0.03, 0.03, 0.34), (lx, ly, 0.17), m["furniture_dark"], coll))
    # sketchbook + pencil on the desk (key props), pencil cup
    obs.append(geo.box("sketchbook_cover", (0.25, 0.18, 0.012), (dx - 0.18, dy - 0.04, tz + 0.006),
                       m["sketchbook_cover"], coll_props, rot=(0, 0, 0.12)))
    obs.append(geo.box("sketchbook_pages", (0.24, 0.17, 0.006), (dx - 0.18, dy - 0.04, tz + 0.015),
                       m["sketchbook"], coll_props, rot=(0, 0, 0.12)))
    obs.append(geo.cylinder("pencil", 0.005, 0.17, (dx + 0.0, dy - 0.08, tz + 0.006), m["pencil"], coll_props,
                            rot=(0, math.pi / 2, 0.4), segments=6))
    obs.append(geo.cylinder("pencil_cup", 0.04, 0.1, (dx + 0.33, dy + 0.1, tz + 0.05), m["lamp_base"], coll))
    for i, cname in enumerate(("doodle_red", "doodle_green", "doodle_yellow")):
        obs.append(geo.cylinder("cup_pencil", 0.005, 0.16, (dx + 0.31 + 0.02 * i, dy + 0.1, tz + 0.1), m[cname],
                                coll, rot=(0.15 * (i - 1), 0.12, 0), segments=6))
    # shelf with books above the desk
    sh_ = sp["shelf"]
    sx = (sh_["x0"] + sh_["x1"]) / 2
    yb = sp["room"]["d"] / 2 - sh_["depth"] / 2
    obs.append(geo.box("shelf", (sh_["x1"] - sh_["x0"], sh_["depth"], 0.03), (sx, yb, sh_["z"]), m["furniture"], coll))
    bx = sh_["x0"] + 0.08
    for i in range(sh_["books"]):
        bw = rng.uniform(0.035, 0.06)
        bh = rng.uniform(0.18, 0.26)
        tilt = 0.18 if i == sh_["books"] - 1 else 0.0
        obs.append(geo.box("book", (bw, 0.16, bh), (bx + bw / 2, yb, sh_["z"] + 0.015 + bh / 2),
                           m["book"][i % len(m["book"])], coll, rot=(0, tilt, 0)))
        bx += bw + 0.008
    obs.append(geo.cylinder("plant_pot", 0.06, 0.1, (sh_["x1"] - 0.15, yb, sh_["z"] + 0.065), m["basket"], coll,
                            radius2=0.075))
    obs.append(geo.sphere("plant", 0.1, (sh_["x1"] - 0.15, yb, sh_["z"] + 0.19), m["doodle_green"], coll,
                          scale=(1, 1, 0.8), seg=10, rings=6))
    # wardrobe on the right wall, with a door split + two knobs
    wd = sp["wardrobe"]
    wx = (wd["x0"] + sp["room"]["w"] / 2) / 2
    wy = (wd["y0"] + wd["y1"]) / 2
    ww = sp["room"]["w"] / 2 - wd["x0"]
    obs.append(geo.box("wardrobe", (ww, wd["y1"] - wd["y0"], wd["h"]), (wx, wy, wd["h"] / 2), m["wardrobe"], coll))
    obs.append(geo.box("wardrobe_split", (0.01, 0.012, wd["h"] - 0.12), (wd["x0"] - 0.004, wy, wd["h"] / 2),
                       m["furniture_dark"], coll))
    for ky in (wy - 0.06, wy + 0.06):
        obs.append(geo.sphere("wardrobe_knob", 0.018, (wd["x0"] - 0.015, ky, wd["h"] * 0.52), m["furniture_dark"],
                              coll, seg=8, rings=6))
    # rug
    rg = sp["rug"]
    obs.append(geo.cylinder("rug", rg["r"], 0.012, (rg["xy"][0], rg["xy"][1], 0.006), m["rug"], coll, segments=40))
    obs.append(geo.cylinder("rug_inner", rg["r"] * 0.62, 0.014, (rg["xy"][0], rg["xy"][1], 0.007), m["rug_inner"],
                            coll, segments=40))
    # Coco's basket with a cushion
    bk = sp["basket"]
    (kx, ky), r, sy = bk["xy"], bk["r"], bk["sy"]
    obs.append(geo.cylinder("basket", r, 0.16, (kx, ky, 0.08), m["basket"], coll, segments=28))
    obs.append(geo.cylinder("basket_cushion", r * 0.86, 0.1, (kx, ky, 0.13), m["cushion"], coll, segments=28))
    for ob in obs[-2:]:
        ob.scale = (1.0, sy, 1.0)
    # backpack leaning by the desk (key prop)
    px, py = sp["backpack"]["xy"]
    obs.append(geo.box("backpack", (0.26, 0.14, 0.34), (px, py, 0.18), m["backpack"], coll_props, rot=(0.12, 0, 0.3)))
    obs.append(geo.box("backpack_pocket", (0.18, 0.05, 0.14), (px - 0.02, py - 0.09, 0.12), m["backpack"],
                       coll_props, rot=(0.12, 0, 0.3)))
    return obs


def build_drawings(sp, coll, m):
    """Children's drawings pinned on the back wall: paper + simple shapes, no text."""
    yb = sp["room"]["d"] / 2 - 0.006
    obs = []
    for k, dr in enumerate(sp["drawings"]):
        x, z, w, h = dr["x"], dr["z"], dr["w"], dr["h"]
        tilt = (-0.06, 0.05, -0.03, 0.07, -0.05)[k % 5]
        obs.append(geo.box("drawing_paper", (w, 0.004, h), (x, yb, z), m["paper"], coll, rot=(0, tilt, 0)))
        obs.append(geo.sphere("drawing_pin", 0.012, (x, yb - 0.006, z + h / 2 - 0.02), m["pin"], coll, seg=8, rings=5))
        yd = yb - 0.004
        rot = (math.pi / 2, 0, 0)
        kind = dr["doodle"]
        if kind == "sun":
            obs.append(geo.cylinder("doodle", h * 0.22, 0.002, (x, yd, z), m["doodle_yellow"], coll, rot=rot))
            for i in range(8):
                a = i * math.pi / 4
                obs.append(geo.box("doodle", (0.006, 0.002, h * 0.12),
                                   (x + math.cos(a) * h * 0.34, yd, z + math.sin(a) * h * 0.34), m["doodle_yellow"],
                                   coll, rot=(0, math.pi / 2 - a, 0)))
        elif kind in ("dog", "cat"):
            col = m["doodle_brown"] if kind == "dog" else m["doodle_grey"]
            obs.append(geo.sphere("doodle", h * 0.26, (x - w * 0.08, yd, z - h * 0.1), col, coll,
                                  scale=(1.35, 0.05, 0.8), seg=12, rings=6))
            obs.append(geo.sphere("doodle", h * 0.17, (x + w * 0.22, yd, z + h * 0.08), col, coll,
                                  scale=(1, 0.05, 1), seg=12, rings=6))
            for s in (-1, 1):
                ear = (0, 0, 0) if kind == "cat" else (0, 0.5 * s, 0)
                obs.append(geo.sphere("doodle", h * 0.07, (x + w * 0.22 + s * h * 0.09, yd, z + h * 0.24), col,
                                      coll, scale=(0.8, 0.05, 1.5 if kind == "dog" else 1.1), rot=ear, seg=8, rings=5))
        elif kind == "flower":
            obs.append(geo.box("doodle", (0.006, 0.002, h * 0.45), (x, yd, z - h * 0.18), m["doodle_green"], coll))
            for i in range(5):
                a = i * 2 * math.pi / 5
                obs.append(geo.cylinder("doodle", h * 0.08, 0.002,
                                        (x + math.cos(a) * h * 0.12, yd, z + h * 0.1 + math.sin(a) * h * 0.12),
                                        m["doodle_red"], coll, rot=rot))
            obs.append(geo.cylinder("doodle", h * 0.06, 0.003, (x, yd - 0.001, z + h * 0.1), m["doodle_yellow"],
                                    coll, rot=rot))
        elif kind == "house":
            obs.append(geo.box("doodle", (w * 0.42, 0.002, h * 0.34), (x, yd, z - h * 0.15), m["doodle_yellow"], coll))
            obs.append(geo.cylinder("doodle", w * 0.3, 0.002, (x, yd, z + h * 0.13), m["doodle_red"], coll,
                                    rot=(math.pi / 2, math.pi / 2, 0), segments=3))
    return obs


def build_outside(sp, coll, m, rng, tod):
    """Invented rooftops beyond the left-wall window, and the sun/moon disc. Never a real place."""
    out = sp["outside"]
    obs = []
    for i in range(out["rooftops"]):
        x = rng.uniform(out["x_far"], out["x_near"])
        y = rng.uniform(-6.0, 9.0)
        top = rng.uniform(*out["top_z"]) - (x - out["x_near"]) * -0.02
        wdt, dep = rng.uniform(2.2, 4.0), rng.uniform(2.5, 4.5)
        hgt = top + 6.0
        obs.append(geo.box("rooftop_house", (dep, wdt, hgt), (x, y, top - hgt / 2), rng.choice(m["house"]), coll))
        obs.append(geo.box("rooftop_parapet", (dep + 0.1, wdt + 0.1, 0.18), (x, y, top + 0.09), m["roof"], coll))
        if i % 4 == 1:
            obs.append(geo.cylinder("rooftop_tank", 0.45, 0.8, (x, y, top + 0.58), m["tank"], coll))
    for i in range(3):
        x, y = rng.uniform(-9.0, -5.5), rng.uniform(-3.0, 6.0)
        obs.append(geo.sphere("rooftop_tree", rng.uniform(1.0, 1.5), (x, y, rng.uniform(-0.2, 0.6)), m["tree"], coll,
                              scale=(1, 1, 0.85), seg=12, rings=8))
    disc = sp["sky_disc"].get(tod)
    if disc:
        obs.append(geo.sphere("sky_disc", disc["r"], tuple(disc["pos"]), m["sky_disc"], coll, seg=24, rings=12))
    for ob in obs:
        no_shadow(ob)
    return obs


def build_bedroom(coll, material_fn, seed, props_coll=None, tod="dawn", seg=None):
    """material_fn(name, hex) -> material. props_coll: Line Art collection for key props (defaults
    to coll). seg: the colour-script segment (sun patch direction). Returns {"objects", "spec", ...}."""
    sp = load_spec()
    rng = random.Random(seed + 16)
    props_coll = props_coll or coll
    c = sp["colors"]
    m = {k: material_fn("bd_" + k, v) for k, v in c.items() if isinstance(v, str)}
    m["quilt"] = [material_fn(f"bd_quilt{i}", h) for i, h in enumerate(c["quilt_choices"])]
    m["book"] = [material_fn(f"bd_book{i}", h) for i, h in enumerate(c["book_choices"])]
    m["house"] = [material_fn(f"bd_house{i}", h) for i, h in enumerate(c["house_choices"])]
    m["lamp_glow"] = glow_material("bd_lamp_glow", c["lamp_shade"], 1.6)
    m["_set_coll"] = coll
    pool = sp["lamp"].get("pool")
    if pool:
        # rings mix the lamp colour into the wall/floor as the toon set shows them (night grade
        # applied), so the outer ring steps softly into the moonlit wall
        wall_n, floor_n = graded_hex(c["wall"], seg), graded_hex(c["floor"], seg)
        m["pool_wall"] = [glow_material(f"bd_pool_wall{i}", mix_hex(wall_n, sp["lamp"]["light_color"], r[2]), 1.0)
                          for i, r in enumerate(pool["wall_rings"])]
        m["pool_floor"] = [glow_material(f"bd_pool_floor{i}", mix_hex(floor_n, sp["lamp"]["light_color"], r[1]),
                                         1.0) for i, r in enumerate(pool["floor_rings"])]
    disc = sp["sky_disc"].get(tod)
    if disc:
        m["sky_disc"] = glow_material("bd_sky_disc", disc["color"], 1.0)
    if seg is not None and tod != "blue_night":
        k = sp.get("sunpatch_mix", 0.5)
        m["patch"] = True
        m["patch_wall"] = glow_material("bd_patch_wall", mix_hex(c["wall"], seg["key_color"], k), 1.0)
        m["patch_floor"] = glow_material("bd_patch_floor", mix_hex(c["floor"], seg["key_color"], k), 1.0)
    obs = build_room(sp, coll, m)
    obs += build_bed(sp, coll, m, rng)
    obs += build_furniture(sp, coll, props_coll, m, rng)
    obs += build_drawings(sp, coll, m)
    lamp, light = build_lamp(sp, props_coll, m, tod)
    obs += lamp
    obs += build_outside(sp, coll, m, rng, tod)
    patch = sun_patch(sp, seg, coll, m) if m.get("patch") else None
    if patch is not None:
        obs.append(patch)
    texts = [o.name for o in obs if o.type == "FONT"]
    return {"objects": obs, "spec": sp, "lamp_light": light, "sun_patch": patch.name if patch else None,
            "key_props": sorted({o.name.split(".")[0] for o in obs if props_coll in o.users_collection}),
            "text_objects": texts, "exposure_offset": sp.get("exposure_offset", {}).get(tod, 0.0),
            "note": "walls cast no shadows (even toon set); window light painted as a flat sun patch from the key direction"}
