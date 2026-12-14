"""Dance hall (P2, loop 20): the school's dance hall for s15-s19 at warm afternoon. A wooden
plank floor, one long wall of mirror panels (+y) that the class faces, tall windows in the left
wall, a door and a bench on the right with a pair of practice ankle bells, a shoe rack on the back
wall, and the teacher's corner: a woven mat with the wooden beating block and stick she keeps the
rhythm on. Data in sets/dance_hall.json. No words, numbers, logos or statues. Functions only.

The mirror is a near-black-free metallic surface (not toon-shaded) with a planar light probe, and
Eevee ray tracing is switched on for the scene, so the class shows in it (s19 over the shoulder)."""
import json
import math
import os
import random

import bpy

from sets import geo
from sets.bedroom import no_shadow

HERE = os.path.dirname(os.path.abspath(__file__))


def load_spec():
    with open(os.path.join(HERE, "dance_hall.json")) as fh:
        return json.load(fh)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def mirror_material(spec):
    mat = bpy.data.materials.new("dh_mirror")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*hex_rgb(spec["tint"]), 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = spec["roughness"]
    return mat


def enable_reflections(scene, mr, y):
    """Eevee ray tracing + a planar probe over the mirror. Returns the probe object (or None)."""
    ee = getattr(scene, "eevee", None)
    if ee is not None and hasattr(ee, "use_raytracing"):
        ee.use_raytracing = True
    try:
        probe = bpy.data.lightprobes.new("mirror_probe", "PLANE")
    except (TypeError, RuntimeError):
        return None
    ob = bpy.data.objects.new("mirror_probe", probe)
    scene.collection.objects.link(ob)
    ob.location = ((mr["x0"] + mr["x1"]) / 2, y - 0.01, (mr["z0"] + mr["z1"]) / 2)
    ob.rotation_euler = (math.pi / 2, 0.0, 0.0)   # probe normal local +z -> -y (into the room)
    ob.scale = ((mr["x1"] - mr["x0"]) / 2, (mr["z1"] - mr["z0"]) / 2, 1.0)
    return ob


def build_room(sp, coll, m):
    rm, wn, dr = sp["room"], sp["windows"], sp["door"]
    w, d, h, t = rm["w"], rm["d"], rm["h"], rm["wall_t"]
    obs = [geo.box("floor_base", (w, d, 0.04), (0, 0, -0.025), m["floor_seam"], coll)]
    pw, tones = sp["floor"]["plank_w"], sp["floor"]["tones"]
    n = int(w / pw)
    for i in range(n):   # planks run toward the mirror; a hairline gap between them shows the seam
        x = -w / 2 + pw * (i + 0.5)
        obs.append(geo.box("plank", (pw - 0.008, d, 0.02), (x, 0, -0.01), m[tones[(i * 7) % 3]], coll))
    walls = [geo.box("ceiling", (w + 0.3, d + 0.3, 0.08), (0, 0, h + 0.04), m["ceiling"], coll),
             geo.box("wall_front", (w, t, h), (0, d / 2 + t / 2, h / 2), m["wall"], coll),
             geo.box("wall_back", (w, t, h), (0, -d / 2 - t / 2, h / 2), m["wall"], coll)]
    xl = -w / 2 - t / 2
    z0, z1, hw = wn["z0"], wn["z1"], wn["w"] / 2
    walls.append(geo.box("wall_left_low", (t, d, z0), (xl, 0, z0 / 2), m["wall"], coll))
    walls.append(geo.box("wall_left_high", (t, d, h - z1), (xl, 0, (z1 + h) / 2), m["wall"], coll))
    edges = [-d / 2] + [v for y in wn["ys"] for v in (y - hw, y + hw)] + [d / 2]
    for a, b in zip(edges[0::2], edges[1::2]):
        walls.append(geo.box("wall_left_pier", (t, b - a, z1 - z0), (xl, (a + b) / 2, (z0 + z1) / 2), m["wall"], coll))
    xr = w / 2 + t / 2
    for name, (a, b, za, zb) in {"front": (dr["y1"], d / 2, 0, h), "back": (-d / 2, dr["y0"], 0, h),
                                 "above": (dr["y0"], dr["y1"], dr["h"], h)}.items():
        walls.append(geo.box(f"wall_right_{name}", (t, b - a, zb - za), (xr, (a + b) / 2, (za + zb) / 2),
                             m["wall"], coll))
    for ob in walls:
        no_shadow(ob)
    obs += walls
    # door with a frame and a knob
    dy0, dy1, dh = dr["y0"], dr["y1"], dr["h"]
    # loop 23: door face flush with the frame's inner face, so no pale reveal shows along its edge
    obs.append(geo.box("door", (0.07, dy1 - dy0 + 0.02, dh + 0.01), (w / 2, (dy0 + dy1) / 2, dh / 2),
                       m["door"], coll))
    for name, size, loc in (("door_frame", (0.06, 0.07, dh + 0.07), (w / 2 - 0.01, dy0 - 0.035, (dh + 0.07) / 2)),
                            ("door_frame", (0.06, 0.07, dh + 0.07), (w / 2 - 0.01, dy1 + 0.035, (dh + 0.07) / 2)),
                            ("door_frame", (0.06, dy1 - dy0 + 0.14, 0.07), (w / 2 - 0.01, (dy0 + dy1) / 2, dh + 0.035))):
        obs.append(geo.box(name, size, loc, m["skirting"], coll))
    obs.append(geo.sphere("door_knob", 0.035, (w / 2 - 0.055, dy1 - 0.12, 1.0), m["door_knob"], coll, seg=10, rings=6))
    # wainscot + skirting on the back and right walls (the mirror wall has its own frame)
    wh = rm["wainscot_h"]
    obs.append(geo.box("wainscot_back", (w, 0.01, wh), (0, -d / 2 + 0.006, wh / 2), m["wall_low"], coll))
    obs.append(geo.box("wainscot_left", (0.01, d, min(wh, z0)), (-w / 2 + 0.006, 0, min(wh, z0) / 2),
                       m["wall_low"], coll))
    for name, size, loc in (("skirting_back", (w, 0.02, 0.09), (0, -d / 2 + 0.012, 0.045)),
                            ("skirting_left", (0.02, d, 0.09), (-w / 2 + 0.012, 0, 0.045)),
                            ("skirting_front", (w, 0.02, 0.09), (0, d / 2 - 0.012, 0.045))):
        obs.append(geo.box(name, size, loc, m["skirting"], coll))
    f, xf = wn["frame"], -w / 2 + 0.01
    for y in wn["ys"]:
        for name, size, loc in (("win_frame", (0.08, f, z1 - z0), (xf, y - hw + f / 2, (z0 + z1) / 2)),
                                ("win_frame", (0.08, f, z1 - z0), (xf, y + hw - f / 2, (z0 + z1) / 2)),
                                ("win_frame", (0.08, 2 * hw, f), (xf, y, z0 + f / 2)),
                                ("win_frame", (0.08, 2 * hw, f), (xf, y, z1 - f / 2)),
                                ("win_bar", (0.05, 0.035, z1 - z0), (xf - 0.03, y, (z0 + z1) / 2)),
                                ("win_bar", (0.05, 2 * hw, 0.035), (xf - 0.03, y, z0 + (z1 - z0) * 0.62)),
                                ("win_sill", (0.2, 2 * hw + 0.16, 0.04), (-w / 2 + 0.06, y, z0 - 0.02))):
            obs.append(geo.box(name, size, loc, m["window_frame"], coll))
    obs.append(no_shadow(geo.box("outside_grass", (8.0, d + 12, 0.05), (-w / 2 - 4.2, 0, 0.2), m["outside_grass"],
                                 coll)))
    obs.append(no_shadow(geo.box("outside_sky", (0.05, d + 14, 7.0), (-w / 2 - 8.0, 0, 3.5), m["glass_sky"], coll)))
    for x in (-3.0, 0.0, 3.0):
        for y in (-2.2, 2.0):
            obs.append(no_shadow(geo.box("ceiling_panel", (1.2, 0.5, 0.03), (x, y, h - 0.015), m["ceiling_panel"],
                                         coll)))
    return obs


def build_mirror(sp, coll, props_coll, m, mirror_mat):
    """Mirror panels on the front wall with a wooden frame (frame inked as a key prop)."""
    mr, d = sp["mirror"], sp["room"]["d"]
    y = d / 2 - 0.02
    x0, x1, z0, z1, fr = mr["x0"], mr["x1"], mr["z0"], mr["z1"], mr["frame"]
    obs = [geo.box("mirror_glass", (x1 - x0, 0.01, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), mirror_mat, coll)]
    for name, size, loc in (("mirror_frame", (x1 - x0 + 2 * fr, 0.04, fr), ((x0 + x1) / 2, y - 0.012, z1 + fr / 2)),
                            ("mirror_frame", (x1 - x0 + 2 * fr, 0.04, fr), ((x0 + x1) / 2, y - 0.012, z0 - fr / 2)),
                            ("mirror_frame", (fr, 0.04, z1 - z0), (x0 - fr / 2, y - 0.012, (z0 + z1) / 2)),
                            ("mirror_frame", (fr, 0.04, z1 - z0), (x1 + fr / 2, y - 0.012, (z0 + z1) / 2))):
        obs.append(geo.box(name, size, loc, m["mirror_frame"], props_coll))
    step = (x1 - x0) / mr["panels"]
    for k in range(1, mr["panels"]):   # thin joins between the panels (not inked)
        obs.append(geo.box("mirror_join", (0.012, 0.02, z1 - z0), (x0 + k * step, y - 0.008, (z0 + z1) / 2),
                           m["mirror_frame"], coll))
    return obs, y


def bell_strap(bl, at, turn_deg, m, coll, prefix=""):
    """Practice ankle bells (loop 22): a red pad, rows of gold bells (r = bl["r"]) each with a dark
    mouth slit, and a tie cord looped at one end. Shapes only; all inked as key props."""
    x0, y0, z0 = at
    t = math.radians(turn_deg)
    c, s_ = math.cos(t), math.sin(t)

    def p(u, v, z):   # strap-local (u across, v along) -> room
        return (x0 + u * c - v * s_, y0 + u * s_ + v * c, z0 + z)
    pw, pl, r = bl["pad"][0], bl["pad"][1], bl["r"]
    obs = [geo.box(prefix + "bell_strap", (pw, pl, 0.014), p(0, 0, 0.007), m["bell_strap"], coll, rot=(0, 0, t))]
    rows, cols = bl["rows"], bl["cols"]
    for i in range(rows):
        for j in range(cols):
            u = (i - (rows - 1) / 2) * r * 2.3
            v = (j - (cols - 1) / 2) * r * 2.4 - pl * 0.08
            obs.append(geo.sphere(prefix + "bell", r, p(u, v, 0.014 + r * 0.85), m["bells"], coll, seg=10, rings=6))
            obs.append(geo.box(prefix + "bell_slit", (r * 1.3, r * 0.22, r * 0.3), p(u, v, 0.014 + r * 1.62),
                               m["bell_slit"], coll, rot=(0, 0, t)))
    obs.append(geo.torus(prefix + "bell_tie", 0.045, 0.006, p(0, pl / 2 + 0.04, 0.008), m["bell_tie"], coll, segments=16,
                         ring=6))
    return obs


def build_furniture(sp, coll, props_coll, m, rng):
    rm = sp["room"]
    w, d = rm["w"], rm["d"]
    obs = []
    # bench on the right wall, practice ankle bells on it
    b = sp["bench"]
    obs.append(geo.box("bench_top", (b["d"], b["y1"] - b["y0"], 0.05), (b["x"], (b["y0"] + b["y1"]) / 2, b["h"]),
                       m["bench"], coll))
    for yy in (b["y0"] + 0.1, b["y1"] - 0.1):
        obs.append(geo.box("bench_leg", (b["d"] - 0.06, 0.05, b["h"]), (b["x"], yy, b["h"] / 2), m["bench"], coll))
    bl = sp["bells"]
    for k, yb in enumerate(bl["bench_ys"]):   # a pair of bell straps on the bench (key props, inked)
        obs += bell_strap(bl, (b["x"], yb, b["h"] + 0.025), bl["bench_turn_deg"][k], m, props_coll)
    for x, y, turn in bl.get("floor", []):    # one pair set down on the floor by Harika (s16)
        obs += bell_strap(bl, (x, y, 0.0), turn, m, props_coll, prefix="floor_")
    # shoe rack on the back wall with a few small pairs of sandals
    sr = sp["shoe_rack"]
    ys = -d / 2 + sr["d"] / 2 + 0.02
    obs.append(geo.box("shoe_rack", (sr["x1"] - sr["x0"], sr["d"], 0.04), ((sr["x0"] + sr["x1"]) / 2, ys, sr["h"]),
                       m["rack"], coll))
    obs.append(geo.box("shoe_rack_shelf", (sr["x1"] - sr["x0"], sr["d"], 0.03), ((sr["x0"] + sr["x1"]) / 2, ys, 0.2),
                       m["rack"], coll))
    for xx in (sr["x0"] + 0.03, sr["x1"] - 0.03):
        obs.append(geo.box("shoe_rack_side", (0.04, sr["d"], sr["h"]), (xx, ys, sr["h"] / 2), m["rack"], coll))
    step = (sr["x1"] - sr["x0"]) / sr["pairs"]
    keys = ["shoe_a", "shoe_b", "shoe_c", "shoe_d", "shoe_e", "shoe_f"]
    for k in range(sr["pairs"]):
        key = keys[k % len(keys)]
        z = sr["h"] + 0.04 if k % 2 == 0 else 0.235
        for s in (-1, 1):
            obs.append(geo.box("sandal", (0.07, 0.17, 0.03),
                               (sr["x0"] + step * (k + 0.5) + s * 0.045, ys + rng.uniform(-0.03, 0.03), z),
                               m[key], coll, rot=(0, 0, rng.uniform(-0.15, 0.15))))
    # teacher's corner: striped woven mat, wooden beating block and its stick (key props, inked)
    tc = sp["teacher_corner"]
    mx, my, mw, md = tc["mat"]
    obs.append(geo.box("mat", (mw, md, 0.012), (mx, my, 0.006), m["mat"], coll))
    for k in range(4):
        obs.append(geo.box("mat_stripe", (mw, 0.05, 0.002), (mx, my - md / 2 + md * (k + 0.5) / 4, 0.013),
                           m["mat_stripe"], coll))
    bx, by = tc["block"]
    obs.append(geo.box("beat_block", (0.36, 0.2, 0.07), (bx, by, 0.048), m["block"], props_coll))
    turn = math.radians(tc["stick_turn_deg"])
    obs.append(geo.cylinder("beat_stick", 0.014, 0.32, (bx + 0.05, by - 0.17, 0.03), m["stick"], props_coll,
                            rot=(0, math.pi / 2, turn), segments=8))
    # two ceiling fans
    h = rm["h"]
    for fx, fy in sp["fans"]:
        obs.append(geo.cylinder("fan_rod", 0.015, 0.4, (fx, fy, h - 0.2), m["fan"], coll, segments=8))
        obs.append(geo.cylinder("fan_hub", 0.1, 0.1, (fx, fy, h - 0.42), m["fan"], coll, segments=12))
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.4
            obs.append(no_shadow(geo.box("fan_blade", (0.55, 0.12, 0.012),
                                         (fx + 0.36 * math.cos(a), fy + 0.36 * math.sin(a), h - 0.43), m["fan"], coll,
                                         rot=(0, 0, a))))
    return obs


def build_dance_hall(coll, material_fn, seed, props_coll=None, tod="warm_afternoon", seg=None):
    """material_fn(name, hex) -> material. Returns {"objects", "spec", "key_props", "text_objects", ...}."""
    sp = load_spec()
    rng = random.Random(seed + 20)
    props_coll = props_coll or coll
    m = {k: material_fn("dh_" + k, v) for k, v in sp["colors"].items()}
    obs = build_room(sp, coll, m)
    mirror_obs, mirror_y = build_mirror(sp, coll, props_coll, m, mirror_material(sp["mirror"]))
    obs += mirror_obs
    obs += build_furniture(sp, coll, props_coll, m, rng)
    probe = enable_reflections(bpy.context.scene, sp["mirror"], mirror_y)
    return {"objects": obs, "spec": sp, "text_objects": [o.name for o in obs if o.type == "FONT"],
            "key_props": sorted({o.name.split(".")[0] for o in obs if props_coll in o.users_collection}),
            "exposure_offset": 0.0, "mirror_probe": probe is not None,
            "note": "invented dance hall; mirror wall, plank floor, beating block + stick; no words, numbers or statues"}
