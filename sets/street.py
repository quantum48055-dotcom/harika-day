"""Street set blockout (invented leafy lane). Data in sets/street.json. Functions only.
Road runs along +X, centred on y = 0; footpaths, low walls, painted gates, houses, pots, trees
on both sides. Seeded so every build is identical."""
import json
import os
import random

import bpy

from sets import geo

HERE = os.path.dirname(os.path.abspath(__file__))


def load_spec():
    with open(os.path.join(HERE, "street.json")) as fh:
        return json.load(fh)


def build_street(coll, material_fn, seed):
    """material_fn(name, hex) -> material. Returns {"objects": [...], "spec": spec}."""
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
    return {"objects": obs, "spec": sp}
