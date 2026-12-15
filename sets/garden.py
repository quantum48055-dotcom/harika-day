"""Garden (P2, loop 23): the back garden of Harika's invented house for the golden-hour finale,
s25-s30. Lawn with seeded grass tufts, the house's back wall with a veranda door, steps and two
windows on the left, a low garden wall along the back (Luna's stage in s28) with a marigold bed in
front, a mango tree with a clustered canopy and a few mangoes, stepping stones and pots. The
sketchbook lies on the wall cap (key prop, inked). Data in sets/garden.json. No words, numbers,
logos or religious objects; never a real place. Functions only, seeded."""
import json
import math
import os
import random

from mathutils import Matrix, Vector

from sets import geo

HERE = os.path.dirname(os.path.abspath(__file__))


def load_spec():
    with open(os.path.join(HERE, "garden.json")) as fh:
        return json.load(fh)


def build_lawn(sp, coll, m, rng):
    lw = sp["lawn"]
    obs = [geo.box("lawn", (lw["w"], lw["d"], 0.04), (0, 0, -0.02), m["lawn"], coll),
           geo.box("ground_far", (80, 80, 0.04), (0, 0, -0.07), m["lawn_tuft"], coll)]
    for _ in range(lw["tufts"]):   # low grass tufts: flattened three-blade cones, seeded
        x, y = rng.uniform(-lw["w"] / 2 + 1.5, lw["w"] / 2 - 0.5), rng.uniform(-lw["d"] / 2 + 0.5, 3.0)
        if math.hypot(x - 0.0, y - 0.5) < 1.2:   # keep the dance spot clear
            continue
        obs.append(geo.cylinder("tuft", 0.07, 0.09, (x, y, 0.045), m["lawn_tuft"], coll, segments=3,
                                radius2=0.0, rot=(0, 0, rng.uniform(0, math.pi))))
    for x, y in sp["stones"]:
        obs.append(geo.cylinder("stone", 0.26, 0.04, (x, y, 0.01), m["stone"], coll, segments=12))
    return obs


def build_house(sp, coll, m):
    hs = sp["house"]
    x, h, d = hs["x"], hs["h"], hs["d"]
    t = 0.25
    dy, dw, dh = hs["door_y"], hs["door_w"], hs["door_h"]
    obs = []
    # back wall of the house in pieces around the door and two windows
    for a, b in ((-d / 2, dy - dw / 2), (dy + dw / 2, d / 2)):
        obs.append(geo.box("house_wall", (t, b - a, h), (x - t / 2, (a + b) / 2, h / 2), m["house_wall"], coll))
    obs.append(geo.box("house_wall", (t, dw, h - dh), (x - t / 2, dy, (dh + h) / 2), m["house_wall"], coll))
    obs.append(geo.box("house_door", (0.05, dw, dh), (x - t + 0.06, dy, dh / 2), m["door"], coll))
    obs.append(geo.sphere("door_knob", 0.035, (x + 0.03, dy + dw / 2 - 0.12, 1.0), m["door_knob"], coll, seg=10,
                          rings=6))
    for name, size, loc in (("door_frame", (0.08, 0.08, dh + 0.08), (x + 0.02, dy - dw / 2 - 0.04, (dh + 0.08) / 2)),
                            ("door_frame", (0.08, 0.08, dh + 0.08), (x + 0.02, dy + dw / 2 + 0.04, (dh + 0.08) / 2)),
                            ("door_frame", (0.08, dw + 0.16, 0.08), (x + 0.02, dy, dh + 0.04))):
        obs.append(geo.box(name, size, loc, m["house_trim"], coll))
    z0, z1 = hs["window_z"]
    ww = hs["window_w"]
    for wy in hs["window_ys"]:
        obs.append(geo.box("window_glass", (0.03, ww, z1 - z0), (x + 0.005, wy, (z0 + z1) / 2), m["window_glass"], coll))
        for name, size, loc in (("window_frame", (0.06, ww + 0.12, 0.07), (x + 0.03, wy, z0)),
                                ("window_frame", (0.06, ww + 0.12, 0.07), (x + 0.03, wy, z1)),
                                ("window_frame", (0.06, 0.07, z1 - z0), (x + 0.03, wy - ww / 2 - 0.03, (z0 + z1) / 2)),
                                ("window_frame", (0.06, 0.07, z1 - z0), (x + 0.03, wy + ww / 2 + 0.03, (z0 + z1) / 2)),
                                ("window_bar", (0.05, 0.04, z1 - z0), (x + 0.03, wy, (z0 + z1) / 2))):
            obs.append(geo.box(name, size, loc, m["window_frame"], coll))
    obs.append(geo.box("house_skirt", (0.04, d, 0.25), (x + 0.02, 0, 0.125), m["house_trim"], coll))
    # roof eave over the veranda side
    obs.append(geo.box("house_roof", (hs["eave"] * 2 + t, d + 0.6, 0.18), (x + hs["eave"] - t / 2, 0, h + 0.09),
                       m["house_roof"], coll))
    # veranda steps down from the door to the lawn
    for k in range(hs["steps"]):
        sh = hs["step_h"] * (hs["steps"] - k)
        obs.append(geo.box("step", (hs["step_d"], dw + 0.5, sh), (x + hs["step_d"] * (k + 0.5), dy, sh / 2), m["step"],
                           coll))
    return obs


def build_wall(sp, coll, m):
    wl = sp["wall"]
    y, h, t = wl["y"], wl["h"], wl["t"]
    obs = [geo.box("garden_wall", (wl["x1"] - wl["x0"], t, h), ((wl["x0"] + wl["x1"]) / 2, y + t / 2, h / 2), m["wall"],
                   coll),
           geo.box("garden_wall_cap", (wl["x1"] - wl["x0"] + 0.06, t + 0.08, 0.06),
                   ((wl["x0"] + wl["x1"]) / 2, y + t / 2, h + 0.03), m["wall_cap"], coll)]
    sx = wl["side_x"]
    obs.append(geo.box("garden_wall", (t, y - wl["side_y0"], h), (sx + t / 2, (y + wl["side_y0"]) / 2, h / 2), m["wall"],
                       coll))
    obs.append(geo.box("garden_wall_cap", (t + 0.08, y - wl["side_y0"] + 0.06, 0.06),
                       (sx + t / 2, (y + wl["side_y0"]) / 2, h + 0.03), m["wall_cap"], coll))
    return obs


def build_marigolds(sp, coll, m, rng):
    bd = sp["marigold_bed"]
    y, x0, x1, d = bd["y"], bd["x0"], bd["x1"], bd["d"]
    obs = [geo.box("bed_soil", (x1 - x0, d, 0.08), ((x0 + x1) / 2, y, 0.02), m["bed_soil"], coll)]
    n = bd["plants"]
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + rng.uniform(-0.08, 0.08)
        yy = y + rng.uniform(-d / 4, d / 4)
        hgt = rng.uniform(0.32, 0.48)
        obs.append(geo.sphere("bed_leaf", 0.2, (x, yy, hgt * 0.45), m["bed_leaf"], coll, scale=(1.0, 0.9, hgt / 0.4),
                              seg=10, rings=6))
        for k in range(bd["flowers_per"]):
            a = 2 * math.pi * k / bd["flowers_per"] + rng.uniform(-0.4, 0.4)
            fx, fy = x + 0.12 * math.cos(a), yy + 0.12 * math.sin(a)
            fz = hgt * 0.75 + rng.uniform(0.0, 0.12)
            col = m["marigold_a"] if rng.random() < 0.6 else m["marigold_b"]
            obs.append(geo.sphere("marigold", 0.055, (fx, fy, fz), col, coll, scale=(1, 1, 0.7), seg=10, rings=6))
            obs.append(geo.sphere("marigold_core", 0.022, (fx, fy - 0.01, fz + 0.03), m["marigold_core"], coll,
                                  seg=8, rings=4))
    return obs


def build_mango_tree(sp, coll, m, rng):
    mt = sp["mango_tree"]
    tx, ty = mt["at"]
    th, tr = mt["trunk_h"], mt["trunk_r"]
    obs = [geo.cylinder("mango_trunk", tr, th, (tx, ty, th / 2), m["trunk"], coll, segments=10, radius2=tr * 0.8)]
    top = (tx, ty, th - 0.1)
    for dx, dy, z in mt["branches"]:   # branches fan out from the trunk top into the canopy
        obs.append(geo.limb("mango_branch", top, (tx + dx, ty + dy, z), tr * 0.45, m["trunk"], coll, segments=8))
    for i, (cx, cy, cz, r) in enumerate(mt["canopy"]):
        obs.append(geo.sphere("mango_canopy", r, (tx + cx, ty + cy, cz), m["leaf_a" if i % 2 == 0 else "leaf_b"], coll,
                              scale=(1, 1, 0.72), seg=16, rings=10))
    for k in range(mt["mangoes"]):   # a few ripe mangoes hanging under the canopy edge
        a = 2 * math.pi * k / mt["mangoes"] + rng.uniform(-0.2, 0.2)
        rr = rng.uniform(1.1, 1.5)
        obs.append(geo.sphere("mango", 0.065, (tx + rr * math.cos(a), ty + rr * math.sin(a), rng.uniform(2.25, 2.55)),
                              m["mango"], coll, scale=(0.8, 0.8, 1.15), seg=10, rings=6))
    return obs


def build_pots(sp, coll, m, rng):
    obs = []
    for x, y, r in sp["pots"]:
        obs.append(geo.cylinder("pot", r, r * 1.6, (x, y, r * 0.8), m["pot"], coll, segments=14, radius2=r * 0.75))
        for k in range(5):
            a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
            obs.append(geo.sphere("pot_leaf", r * 0.9, (x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a),
                                                        r * 1.6 + r * 0.5), m["pot_leaf"], coll,
                                  scale=(1, 0.5, 0.3), rot=(0.5, 0, a), seg=8, rings=5))
    return obs


def build_sketchbook(sp, coll, props_coll, m):
    """Loop 24: the sketchbook stands open on the wall cap, propped back (sketchbook.prop_deg from
    vertical) and facing the lawn, so it reads as her book of drawings, not a grey plank."""
    sb, wl = sp["sketchbook"], sp["wall"]
    (x, _y), (w, d, t) = sb["at"], sb["size"]
    tilt = math.radians(90.0 - sb.get("prop_deg", 30.0))
    rot = (tilt, 0, math.radians(sb["turn"]))
    up = Vector((0.0, math.cos(tilt), math.sin(tilt)))      # page height direction before the turn
    nrm = Vector((0.0, -math.sin(tilt), math.cos(tilt)))    # page face normal before the turn
    rz = Matrix.Rotation(math.radians(sb["turn"]), 3, "Z")
    base = Vector((x, wl["y"] + wl["t"] / 2, wl["h"] + 0.06))
    c = base + rz @ (up * (d / 2) + nrm * (t / 2))
    obs = [geo.box("sketchbook", (2 * w, d, t), tuple(c), m["sketchbook"], props_coll, rot=rot)]
    for side in (-1, 1):   # two open pages with a spine gap
        off = rz @ (Vector((side * (w / 2 + 0.006), 0, 0)) + nrm * (t / 2 + 0.002))
        obs.append(geo.box("sketchbook_page", (w - 0.03, d - 0.03, 0.004), tuple(c + off), m["sketchbook_page"],
                           props_coll, rot=rot))
    return obs


def build_garden(coll, material_fn, seed, props_coll=None, tod="golden_hour", seg=None):
    """material_fn(name, hex) -> material. Returns {"objects", "spec", "key_props", "text_objects", ...}."""
    sp = load_spec()
    rng = random.Random(seed + 23)
    props_coll = props_coll or coll
    m = {k: material_fn("gd_" + k, v) for k, v in sp["colors"].items()}
    obs = build_lawn(sp, coll, m, rng)
    obs += build_house(sp, coll, m)
    obs += build_wall(sp, coll, m)
    obs += build_marigolds(sp, coll, m, rng)
    obs += build_mango_tree(sp, coll, m, rng)
    obs += build_pots(sp, coll, m, rng)
    obs += build_sketchbook(sp, coll, props_coll, m)
    return {"objects": obs, "spec": sp, "text_objects": [o.name for o in obs if o.type == "FONT"],
            "key_props": sorted({o.name.split(".")[0] for o in obs if props_coll in o.users_collection}),
            "exposure_offset": 0.0,
            "note": "invented back garden at golden hour: lawn, veranda, low wall with marigolds, mango tree, sketchbook; "
                    "no words or numbers"}
