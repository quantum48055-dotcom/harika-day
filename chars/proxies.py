"""Gray proxy characters + key props for layout (P0/P3). Replaced by the P1 character factory.
Proportions follow style.json (Harika ~4.5 heads, 8 years old). Safety props (helmet) and the
bike keep their palette colours so safety reads even in blockout. Functions only, no classes.
Each builder parents its parts to an empty rig root and returns {"root", "parts", named bits}."""
import math

import bpy

from sets import geo

HARIKA_H = 1.28            # m, 8-year-old
HEAD_D = HARIKA_H / 4.5    # ~4.5 heads tall
WHEEL_R = 0.254            # 20-inch wheel (spec)
GRAY = {"cast": "#A7A7AD", "cast_dark": "#7D7D85", "pet": "#BDBDBD", "pet_dark": "#8E8E8E"}


def _root(name, coll):
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = 0.3
    coll.objects.link(root)
    return root


def _parent(parts, root):
    for p in parts:
        p.parent = root


def bike(coll, mat_fn, palette, seat=(-0.18, 0.62), bar=(0.32, 0.84), crank_len=0.0):
    """Child-size bike proxy facing +X. Wheels are separate objects that spin about local Y.
    seat/bar: (x, z) of the saddle post top and handlebar (loop 8: fitted to the factory rider).
    crank_len > 0 adds a crank (empty at the bottom bracket, spun about local Y) with two arms
    and pedals; returns it as "crank" with "pedal_y"."""
    root = _root("bike_rig", coll)
    frame = mat_fn("bike_frame", palette["bike_frame"])
    tyre = mat_fn("bike_tyre", "#3A3A3A")
    metal = mat_fn("bike_metal", "#E6E4DE")
    parts, wheels = [], []
    spokes = []
    for name, x in (("wheel_rear", -0.42), ("wheel_front", 0.42)):
        # Tyre = torus ring (open centre); light hub + 3 light spokes (6 arms) read the spin.
        # Spokes are thinner than the ink line at preview scale, so they stay out of Line Art
        # (loop 4 lesson: inked spokes turned the wheel into a dark disc).
        w = geo.torus(name, WHEEL_R - 0.022, 0.022, (x, 0, WHEEL_R), tyre, coll,
                      rot=(math.pi / 2, 0, 0), segments=32, ring=8)
        hub = geo.cylinder(f"{name}_hub", 0.04, 0.06, (0, 0, 0), metal, coll, segments=12)
        hub.parent = w
        for i in range(3):
            s = geo.box(f"{name}_spoke{i}", (2 * (WHEEL_R - 0.03), 0.024, 0.014), (0, 0, 0), metal,
                        coll, rot=(0, 0, i * math.pi / 3))
            s.parent = w
            spokes.append(s)
        for ob in [hub] + spokes[-3:]:
            if hasattr(ob, "lineart"):
                ob.lineart.usage = "EXCLUDE"
        wheels.append(w)
        parts.append(w)
    pts = {"rear": (-0.42, 0, WHEEL_R), "front": (0.42, 0, WHEEL_R), "crank": (0.0, 0, 0.30),
           "seat": (seat[0], 0, seat[1]), "head": (0.30, 0, 0.74)}
    for a, b in (("rear", "crank"), ("crank", "seat"), ("seat", "rear"), ("crank", "head"),
                 ("seat", "head"), ("head", "front")):
        parts.append(geo.limb(f"frame_{a}_{b}", pts[a], pts[b], 0.022, frame, coll))
    parts.append(geo.box("seat", (0.22, 0.12, 0.05), (seat[0], 0, seat[1] + 0.03), tyre, coll))
    bx, bz = bar
    parts.append(geo.limb("bar_stem", pts["head"], (bx, 0, bz), 0.018, metal, coll))
    parts.append(geo.limb("handlebar", (bx, -0.25, bz), (bx, 0.25, bz), 0.016, metal, coll))
    parts.append(geo.cylinder("bell", 0.025, 0.02, (bx, 0.18, bz + 0.03), metal, coll))
    _parent(parts, root)
    out = {"root": root, "parts": parts, "wheels": wheels, "spokes": spokes,
           "seat_top": (seat[0], seat[1] + 0.055), "grips_x_z": (bx, bz)}
    if crank_len > 0:
        crank = _root("bike_crank", coll)
        crank.empty_display_size = 0.05
        crank.parent = root
        crank.location = pts["crank"]
        py = 0.115
        cparts = [geo.cylinder("chainring", 0.075, 0.012, (0, -0.045, 0), metal, coll, rot=(math.pi / 2, 0, 0),
                               segments=16)]
        for sgn, ph in ((1, 0.0), (-1, math.pi)):
            ex, ez = crank_len * math.cos(ph), -crank_len * math.sin(ph)
            cparts.append(geo.limb(f"crank_arm{sgn}", (0, sgn * 0.06, 0), (ex, sgn * 0.06, ez), 0.012, metal, coll))
            cparts.append(geo.box(f"pedal{sgn}", (0.08, 0.07, 0.02), (ex, sgn * py, ez), tyre, coll))
        _parent(cparts, crank)
        out.update(crank=crank, crank_len=crank_len, pedal_y=py, crank_parts=cparts)
    return out


def harika_riding(coll, mat_fn, palette):
    """Seated gray Harika on the bike (bike-local coordinates). Helmet + backpack in colour."""
    root = _root("harika_rig", coll)
    body = mat_fn("harika_proxy", GRAY["cast"])
    limbs = mat_fn("harika_proxy_limbs", GRAY["cast_dark"])
    helmet = mat_fn("helmet", palette["helmet"])
    pack = mat_fn("backpack", palette["backpack"])
    r = HEAD_D / 2
    hip, chest, head = (-0.15, 0, 0.72), (-0.02, 0, 1.02), (0.05, 0, 0.71 + 0.33 + 0.08 + r)
    parts = [geo.sphere("h_hips", 0.12, hip, body, coll, scale=(1, 1.1, 0.8)),
             geo.limb("h_torso", hip, chest, 0.11, body, coll),
             geo.limb("h_neck", chest, (0.03, 0, head[2] - r), 0.04, limbs, coll),
             geo.sphere("h_head", r, head, body, coll, seg=20, rings=12),
             geo.sphere("helmet", r * 1.12, (head[0] - 0.01, 0, head[2] + 0.015), helmet, coll,
                        scale=(1.08, 1.0, 0.92), seg=20, rings=12, top_half=True),
             geo.box("backpack", (0.13, 0.24, 0.28), (-0.17, 0, 0.98), pack, coll, rot=(0, 0.35, 0))]
    for side in (1, -1):
        sh = (chest[0] + 0.01, side * 0.13, chest[2] + 0.02)
        elbow = (0.15, side * 0.19, 0.92)
        grip = (0.32, side * 0.22, 0.84)
        parts += [geo.limb(f"h_upperarm{side}", sh, elbow, 0.04, limbs, coll),
                  geo.limb(f"h_forearm{side}", elbow, grip, 0.035, limbs, coll)]
        hp = (hip[0] + 0.02, side * 0.08, hip[2] - 0.02)
        knee = (0.10, side * 0.12, 0.62)
        pedal = (0.06 if side > 0 else -0.06, side * 0.13, 0.30 + (0.13 if side > 0 else -0.13))
        parts += [geo.limb(f"h_thigh{side}", hp, knee, 0.055, limbs, coll),
                  geo.limb(f"h_shin{side}", knee, pedal, 0.045, limbs, coll),
                  geo.box(f"h_shoe{side}", (0.16, 0.08, 0.06), (pedal[0] + 0.03, pedal[1], pedal[2] - 0.02),
                          limbs, coll)]
    _parent(parts, root)
    return {"root": root, "parts": parts}


def coco(coll, mat_fn):
    """Gray dog proxy (~0.45 m at the shoulder) facing +X. Legs pivot at the hip for a trot."""
    root = _root("coco_rig", coll)
    fur = mat_fn("coco_proxy", GRAY["pet"])
    dark = mat_fn("coco_proxy_dark", GRAY["pet_dark"])
    parts = [geo.sphere("c_body", 0.17, (0, 0, 0.42), fur, coll, scale=(1.9, 1.0, 0.95)),
             geo.sphere("c_head", 0.12, (0.36, 0, 0.60), fur, coll),
             geo.sphere("c_snout", 0.06, (0.47, 0, 0.57), dark, coll, scale=(1.4, 1, 0.9)),
             geo.sphere("c_ear_l", 0.05, (0.33, 0.08, 0.70), dark, coll, scale=(0.6, 0.9, 1.4)),
             geo.sphere("c_ear_r", 0.05, (0.33, -0.08, 0.70), dark, coll, scale=(0.6, 0.9, 1.4))]
    tail = geo.limb("c_tail", (-0.30, 0, 0.50), (-0.48, 0, 0.66), 0.03, fur, coll)
    legs = []
    for name, x, y in (("c_leg_fl", 0.20, 0.08), ("c_leg_fr", 0.20, -0.08),
                       ("c_leg_bl", -0.20, 0.08), ("c_leg_br", -0.20, -0.08)):
        pivot = bpy.data.objects.new(name + "_pivot", None)
        pivot.empty_display_size = 0.05
        pivot.location = (x, y, 0.40)
        coll.objects.link(pivot)
        leg = geo.limb(name, (x, y, 0.40), (x, y, 0.04), 0.04, dark, coll)
        leg.parent = pivot
        leg.location = (0, 0, 0)
        legs.append(pivot)
        parts.append(pivot)
    parts += [tail]
    _parent(parts, root)
    return {"root": root, "parts": parts, "legs": legs, "tail": tail}
