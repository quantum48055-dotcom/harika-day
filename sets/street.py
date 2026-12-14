"""Street set blockout (invented leafy lane). Data in sets/street.json. Functions only.
Road runs along +X, centred on y = 0; footpaths, low walls, painted gates, houses, pots, trees
on both sides. Seeded so every build is identical."""
import json
import math
import os
import random

import bpy

from sets import geo

HERE = os.path.dirname(os.path.abspath(__file__))


def load_spec():
    with open(os.path.join(HERE, "street.json")) as fh:
        return json.load(fh)


def build_crossing(sp, coll, props_coll, material_fn):
    """Loop 18: zebra crossing across the road at crossing.x with stop lines, pictogram crossing
    signs (blue plate, white triangle, walking-figure shapes; no words) on both kerbs and striped
    bollards. Uses no rng, so the seeded street around it is unchanged. Signs are key props."""
    cr = sp["crossing"]
    m = {k: material_fn("cr_" + k, v) for k, v in cr["colors"].items()}
    rw, fw, kh = sp["road_width_m"], sp["footpath_width_m"], sp["kerb_h"]
    x0, obs = cr["x"], []
    step = cr["stripe_w"] + cr["stripe_gap"]
    for i in range(cr["stripe_n"]):
        x = x0 + (i - (cr["stripe_n"] - 1) / 2) * step
        obs.append(geo.box("zebra", (cr["stripe_w"], rw - 0.3, 0.012), (x, 0, 0.004), m["stripe"], coll))
    half = cr["stripe_n"] * step / 2 + cr["stop_line_back_m"]
    for side in (1, -1):
        # stop line across the lane that approaches the crossing (traffic keeps left)
        obs.append(geo.box("stop_line", (cr["stop_line_w"], rw / 2 - 0.2, 0.012),
                           (x0 - side * half, side * (rw / 4), 0.004), m["stripe"], coll))
        y = side * (rw / 2 + 0.35)
        xs = x0 + side * (cr["stripe_n"] * step / 2 + 0.4)
        ph, pt, pr = cr["post_h"], cr["plate"], cr["post_r"]
        tt = cr["plate_t"]  # loop 19: plate thicker than the post, so the post never crosses its faces
        zc = kh + ph - pt / 2
        post_top = kh + ph - cr["post_top_below_m"]
        obs.append(geo.cylinder("cross_sign_post", pr, post_top - kh, (xs, y, (kh + post_top) / 2), m["sign_post"],
                                props_coll, segments=10))
        obs.append(geo.box("cross_sign_plate", (tt, pt, pt), (xs, y, zc), m["sign_plate"], props_coll))
        for face in (1, -1):
            xf = xs + face * (tt / 2 + 0.003)
            obs.append(geo.cylinder("cross_sign_tri", pt * 0.42, 0.006, (xf, y, zc - pt * 0.04), m["sign_tri"],
                                    props_coll, rot=(math.pi / 2, 0, math.pi / 2), segments=3))
            obs.append(geo.sphere("cross_sign_head", pt * 0.055, (xf + face * 0.006, y, zc + pt * 0.09),
                                  m["sign_figure"], coll, seg=10, rings=6))
            obs.append(geo.box("cross_sign_body", (0.004, pt * 0.07, pt * 0.2),
                               (xf + face * 0.006, y, zc - pt * 0.06), m["sign_figure"], coll))
        for j in range(cr["bollards"]):
            xb = x0 + (j - (cr["bollards"] - 1) / 2) * 1.1 - side * 3.4
            hb = cr["bollard_h"]
            yb = side * (rw / 2 + 0.2)
            obs.append(geo.cylinder("bollard", cr["bollard_r"], hb, (xb, yb, kh + hb / 2), m["bollard"], coll,
                                    segments=10))
            obs.append(geo.cylinder("bollard_band", cr["bollard_r"] + 0.005, 0.1, (xb, yb, kh + hb - 0.12),
                                    m["bollard_band"], coll, segments=10))
    return obs


def build_street(coll, material_fn, seed, props_coll=None, tod=None, seg=None):
    """material_fn(name, hex) -> material. props_coll (Line Art key props) and tod/seg match the
    other set builders (loop 18). Returns {"objects", "spec", "key_props", "text_objects", ...}."""
    sp = load_spec()
    rng = random.Random(seed)
    c = sp["colors"]
    m = {k: material_fn("st_" + k, v) for k, v in c.items() if isinstance(v, str)}
    gates = [material_fn(f"st_gate{i}", h) for i, h in enumerate(c["gate_choices"])]
    houses = [material_fn(f"st_house{i}", h) for i, h in enumerate(c["house_choices"])]
    x0, L = sp["x_start"], sp["length_m"]
    xc = x0 + L / 2
    rw, fw, kh = sp["road_width_m"], sp["footpath_width_m"], sp["kerb_h"]
    obs = [geo.box("road", (L, rw, 0.05), (xc, 0, -0.025), m["road"], coll),
           geo.box("ground", (L + 40, 80, 0.05), (xc, 0, -0.08), m["grass"], coll)]
    # dashed centre line
    x = x0
    while x < x0 + L:
        obs.append(geo.box("road_dash", (1.2, 0.12, 0.01), (x + 0.6, 0, 0.003), m["road_line"], coll))
        x += 3.0
    for side in (1, -1):
        yk = side * (rw / 2 + 0.06)
        yf = side * (rw / 2 + fw / 2)
        yw = side * (rw / 2 + fw + sp["wall"]["t"] / 2)
        obs.append(geo.box(f"kerb{side}", (L, 0.12, kh), (xc, yk, kh / 2), m["kerb"], coll))
        obs.append(geo.box(f"footpath{side}", (L, fw, kh), (xc, yf, kh / 2), m["footpath"], coll))
        # plots: wall segments with a painted gate in each, a house behind
        px = x0
        while px < x0 + L - 0.01:
            pl = sp["plot_m"]
            gw = sp["gate_w"]
            gx = px + rng.uniform(1.5, pl - 1.5 - gw)
            wh, wt = sp["wall"]["h"], sp["wall"]["t"]
            for a, b in ((px, gx), (gx + gw, px + pl)):
                if b - a > 0.05:
                    obs.append(geo.box("wall", (b - a, wt, wh), ((a + b) / 2, yw, wh / 2), m["wall"], coll))
                    obs.append(geo.box("wall_cap", (b - a, wt + 0.06, 0.06), ((a + b) / 2, yw, wh + 0.03),
                                       m["wall_cap"], coll))
            obs.append(geo.box("gate", (gw, 0.06, wh * 0.95), (gx + gw / 2, yw, wh * 0.475),
                               rng.choice(gates), coll))
            hs = sp["house"]
            hh = rng.uniform(hs["h_min"], hs["h_max"])
            hy = yw + side * (hs["setback"] + hs["depth"] / 2)
            obs.append(geo.box("house", (pl - 1.2, hs["depth"], hh), (px + pl / 2, hy, hh / 2),
                               rng.choice(houses), coll))
            obs.append(geo.box("roof", (pl - 0.8, hs["depth"] + 0.6, 0.25), (px + pl / 2, hy, hh + 0.12),
                               m["roof"], coll))
            px += pl
        # flower pots on the wall side of the footpath
        x = x0 + rng.uniform(0.5, 1.5)
        while x < x0 + L:
            yp = side * (rw / 2 + fw - 0.3)
            obs.append(geo.cylinder("pot", 0.17, 0.3, (x, yp, kh + 0.15), m["pot"], coll, radius2=0.22))
            obs.append(geo.sphere("flowers", 0.22, (x, yp, kh + 0.38), m["flower"], coll,
                                  scale=(1, 1, 0.7), seg=10, rings=6))
            x += sp["pot_every_m"] * rng.uniform(0.8, 1.3)
        # trees just behind the walls
        x = x0 + rng.uniform(2, 6)
        while x < x0 + L:
            yt = yw + side * rng.uniform(1.2, 2.2)
            th = rng.uniform(2.0, 2.8)
            obs.append(geo.cylinder("trunk", 0.12, th, (x, yt, th / 2), m["trunk"], coll, segments=8))
            obs.append(geo.sphere("canopy", rng.uniform(1.2, 1.7), (x, yt, th + 0.9), m["leaf"], coll,
                                  scale=(1, 1, 0.85), seg=12, rings=8))
            x += sp["tree_every_m"] * rng.uniform(0.7, 1.3)
    if sp.get("crossing"):
        obs += build_crossing(sp, coll, props_coll or coll, material_fn)
    return {"objects": obs, "spec": sp, "text_objects": [o.name for o in obs if o.type == "FONT"],
            "key_props": sorted({o.name.split(".")[0] for o in obs if props_coll and props_coll in o.users_collection}),
            "exposure_offset": 0.0,
            "note": "invented leafy lane; zebra crossing with pictogram signs only (no words); even toon set"}
