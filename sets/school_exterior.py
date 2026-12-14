"""School front (P2, loop 18): invented two-storey school behind a compound wall, open gate under
the SCHOOL_SIGN board, porch, yard, flower beds, trees and a bike stand. Data in
sets/school_exterior.json; the sign text comes from story/config.json (school_sign, or
public_cut_school_sign when public_cut is true). Functions only, seeded."""
import json
import math
import os
import random

import bpy

from sets import geo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load_spec():
    with open(os.path.join(HERE, "school_exterior.json")) as fh:
        return json.load(fh)


def sign_text():
    """The words on the gate board. PUBLIC_CUT swaps in the fictional name (SPEC look rules)."""
    with open(os.path.join(ROOT, "story", "config.json")) as fh:
        cfg = json.load(fh)
    return cfg["public_cut_school_sign"] if cfg.get("public_cut") else cfg["school_sign"]


def text_object(name, body, size, depth, loc, mat, coll):
    """Flat extruded text facing -y (towards the road), centred on loc."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = depth
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    ob.location = loc
    ob.rotation_euler = (math.pi / 2, 0, 0)
    coll.objects.link(ob)
    return ob


def build_road(sp, coll, m):
    L, rw, fw, kh = sp["length_m"], sp["road_width_m"], sp["footpath_width_m"], sp["kerb_h"]
    obs = [geo.box("road", (L, rw, 0.05), (0, 0, -0.025), m["road"], coll),
           geo.box("ground", (L + 40, 60, 0.05), (0, 10, -0.08), m["grass"], coll)]
    x = -L / 2
    while x < L / 2:
        obs.append(geo.box("road_dash", (1.2, 0.12, 0.01), (x + 0.6, 0, 0.003), m["road_line"], coll))
        x += 3.0
    for side in (1, -1):
        obs.append(geo.box("kerb", (L, 0.12, kh), (0, side * (rw / 2 + 0.06), kh / 2), m["kerb"], coll))
        obs.append(geo.box("footpath", (L, fw, kh), (0, side * (rw / 2 + fw / 2), kh / 2), m["footpath"], coll))
    return obs


def build_wall_gate(sp, coll, props_coll, m):
    """Compound wall with a gap, two pillars, the sign board on top and two gate leaves swung in."""
    rw, fw, L = sp["road_width_m"], sp["footpath_width_m"], sp["length_m"]
    wl, pi, sg, gl = sp["wall"], sp["pillar"], sp["sign"], sp["gate_leaf"]
    yw = rw / 2 + fw + wl["t"] / 2
    g2 = wl["gap_w"] / 2
    obs = []
    for side in (1, -1):
        a, b = side * (g2 + pi["w"]), side * L / 2
        lo, hi = min(a, b), max(a, b)
        obs.append(geo.box("cwall", (hi - lo, wl["t"], wl["h"]), ((lo + hi) / 2, yw, wl["h"] / 2), m["wall"], coll))
        obs.append(geo.box("cwall_cap", (hi - lo, wl["t"] + 0.06, 0.07), ((lo + hi) / 2, yw, wl["h"] + 0.035),
                           m["wall_cap"], coll))
        xp = side * (g2 + pi["w"] / 2)
        obs.append(geo.box("gate_pillar", (pi["w"], pi["w"], pi["h"]), (xp, yw, pi["h"] / 2), m["pillar"], props_coll))
        obs.append(geo.box("gate_pillar_cap", (pi["w"] + 0.1, pi["w"] + 0.1, 0.12), (xp, yw, pi["h"] + 0.06),
                           m["wall_cap"], coll))
        # leaf hinged at the pillar, swung into the yard: d points from the hinge along the leaf
        oa = math.radians(gl["open_deg"])
        d = (-side * math.cos(oa), math.sin(oa))
        hx, hy = side * g2, yw + wl["t"] / 2
        rot_z = math.atan2(d[1], d[0])
        for k in range(5):
            t = gl["w"] * (k + 0.5) / 5
            obs.append(geo.box("gate_bar", (0.035, 0.035, gl["h"]), (hx + d[0] * t, hy + d[1] * t, gl["h"] / 2 + 0.05),
                               m["gate"], coll))
        for z in (0.12, gl["h"] - 0.02):
            obs.append(geo.box("gate_rail", (gl["w"], 0.04, 0.06), (hx + d[0] * gl["w"] / 2, hy + d[1] * gl["w"] / 2, z),
                               m["gate"], coll, rot=(0, 0, rot_z)))
    # sign board spanning the pillars
    bw = wl["gap_w"] + 2 * pi["w"]
    obs.append(geo.box("sign_rim", (bw + 0.1, sg["t"], sg["h"] + 0.1), (0, yw, sg["z"]), m["sign_rim"], props_coll))
    obs.append(geo.box("sign_board", (bw - 0.1, sg["t"] + 0.02, sg["h"] - 0.06), (0, yw, sg["z"]), m["sign_board"],
                       coll))
    for side in (1, -1):
        obs.append(geo.box("sign_strut", (0.12, 0.12, sg["z"] - sg["h"] / 2 - pi["h"]),
                           (side * (g2 + pi["w"] / 2), yw, (sg["z"] - sg["h"] / 2 + pi["h"]) / 2), m["pillar"], coll))
    txt = text_object("school_sign_text", sign_text(), sg["text_size"], sg["text_depth"],
                      (0, yw - sg["t"] / 2 - 0.02, sg["z"] - 0.02), m["sign_text"], coll)
    obs.append(txt)
    return obs


def build_block(sp, coll, props_coll, m, rng):
    """Two-storey block: walls, floor band, window grid, parapet, porch with steps and a door."""
    bk, po = sp["block"], sp["porch"]
    rw, fw, wt = sp["road_width_m"], sp["footpath_width_m"], sp["wall"]["t"]
    yf = rw / 2 + fw + wt + bk["setback"]           # front face of the block
    yc = yf + bk["d"] / 2
    obs = [geo.box("yard", (sp["length_m"], bk["setback"], 0.03), (0, yf - bk["setback"] / 2, 0.0), m["yard"], coll),
           geo.box("block", (bk["w"], bk["d"], bk["h"]), (0, yc, bk["h"] / 2), m["block"], coll)]
    fh = bk["h"] / bk["floors"]
    obs.append(geo.box("block_band", (bk["w"] + 0.08, bk["d"] + 0.08, 0.22), (0, yc, fh), m["block_band"], coll))
    obs.append(geo.box("block_parapet", (bk["w"] + 0.2, bk["d"] + 0.2, bk["parapet"]),
                       (0, yc, bk["h"] + bk["parapet"] / 2), m["roof_parapet"], coll))
    bay = bk["w"] / bk["bays"]
    for f in range(bk["floors"]):
        for i in range(bk["bays"]):
            x = -bk["w"] / 2 + bay * (i + 0.5)
            if f == 0 and abs(x) < po["w"] / 2:
                continue  # the porch bay holds the door
            z = f * fh + fh * 0.55
            obs.append(geo.box("window_frame", (bay * 0.62, 0.06, fh * 0.5), (x, yf - 0.02, z), m["window_frame"],
                               coll))
            obs.append(geo.box("window", (bay * 0.54, 0.07, fh * 0.42), (x, yf - 0.03, z), m["window"], coll))
            obs.append(geo.box("window_mullion", (0.05, 0.08, fh * 0.42), (x, yf - 0.035, z), m["window_frame"], coll))
    # porch: two posts, a flat canopy, steps up to a double door
    obs.append(geo.box("door", (1.6, 0.08, 2.2), (0, yf - 0.03, 1.1 + 0.06 * po["steps"]), m["door"], props_coll))
    obs.append(geo.box("porch_roof", (po["w"], po["d"], 0.2), (0, yf - po["d"] / 2, po["h"]), m["porch"], props_coll))
    for side in (1, -1):
        obs.append(geo.box("porch_post", (0.22, 0.22, po["h"]), (side * (po["w"] / 2 - 0.15), yf - po["d"] + 0.15,
                                                                   po["h"] / 2), m["porch"], coll))
    for s in range(po["steps"]):
        d = po["d"] - s * 0.35
        obs.append(geo.box("porch_step", (po["w"] - 0.4 - s * 0.2, d, 0.12), (0, yf - d / 2, 0.06 + 0.12 * s),
                           m["step"], coll))
    # path from the gate to the porch
    obs.append(geo.box("yard_path", (2.6, bk["setback"] - po["d"], 0.035),
                       (0, yf - po["d"] - (bk["setback"] - po["d"]) / 2, 0.005), m["footpath"], coll))
    return obs


def build_greens(sp, coll, props_coll, m, rng):
    obs = []
    for x, y in sp["trees"]:
        th = rng.uniform(2.2, 2.8)
        obs.append(geo.cylinder("trunk", 0.14, th, (x, y, th / 2), m["trunk"], coll, segments=8))
        obs.append(geo.sphere("canopy", rng.uniform(1.4, 1.8), (x, y, th + 1.0), m["leaf"], coll,
                              scale=(1, 1, 0.85), seg=12, rings=8))
    for x, y, w in sp["beds"]:
        obs.append(geo.box("flower_bed", (w, 0.9, 0.18), (x, y, 0.09), m["wall_cap"], coll))
        for k in range(5):
            obs.append(geo.sphere("flowers", 0.22, (x - w / 2 + w * (k + 0.5) / 5, y, 0.32), m["flower"], coll,
                                  scale=(1, 1, 0.7), seg=10, rings=6))
    bs = sp["bike_stand"]
    yb = sp["road_width_m"] / 2 + sp["footpath_width_m"] + sp["wall"]["t"] + 1.2
    for k in range(bs["hoops"]):
        obs.append(geo.torus("bike_hoop", 0.32, 0.025, (bs["x"] - k * bs["pitch"], yb, 0.03),
                             m["hoop"], props_coll, rot=(math.pi / 2, 0, 0), segments=20, ring=6))
    return obs


def build_school_exterior(coll, material_fn, seed, props_coll=None, tod="bright_morning", seg=None):
    """material_fn(name, hex) -> material. Returns {"objects", "spec", "key_props", "text_objects", ...}."""
    sp = load_spec()
    rng = random.Random(seed + 18)
    props_coll = props_coll or coll
    m = {k: material_fn("sx_" + k, v) for k, v in sp["colors"].items()}
    obs = build_road(sp, coll, m)
    obs += build_wall_gate(sp, coll, props_coll, m)
    obs += build_block(sp, coll, props_coll, m, rng)
    obs += build_greens(sp, coll, props_coll, m, rng)
    texts = [o.name for o in obs if o.type == "FONT"]
    return {"objects": obs, "spec": sp, "text_objects": texts, "sign_text": sign_text(),
            "key_props": sorted({o.name.split(".")[0] for o in obs if props_coll in o.users_collection}),
            "exposure_offset": 0.0,
            "note": "invented school front; the only words are the gate sign (config school_sign); even toon set"}
