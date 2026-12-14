"""Music room (P2, loop 22): the living room of Harika's invented house with its music corner, for
s04 (breakfast by the window, bright morning) and s20-s24 (tanpura practice, warm afternoon). Tiled
floor, a window with a deep sill in the left wall (Luna's perch), the breakfast table with idli and a
glass of milk, a striped floor mat with a cushion, the tanpura upright on a ring stand, a sruti box,
a low shelf, a sofa, a rug and framed shape drawings. Data in sets/music_room.json. No words,
numbers, logos or religious objects. Functions only, seeded."""
import json
import math
import os
import random

from sets import geo
from sets.bedroom import no_shadow

HERE = os.path.dirname(os.path.abspath(__file__))


def load_spec():
    with open(os.path.join(HERE, "music_room.json")) as fh:
        return json.load(fh)


def build_room(sp, coll, m):
    rm, wn = sp["room"], sp["window"]
    w, d, h, t = rm["w"], rm["d"], rm["h"], rm["wall_t"]
    obs = [geo.box("floor", (w, d, 0.04), (0, 0, -0.02), m["floor"], coll)]
    x = -w / 2 + rm["tile"]
    while x < w / 2 - 1e-3:   # square floor tiles: hairline seams both ways
        obs.append(geo.box("floor_seam", (0.01, d, 0.003), (x, 0, 0.0015), m["floor_seam"], coll))
        x += rm["tile"]
    y = -d / 2 + rm["tile"]
    while y < d / 2 - 1e-3:
        obs.append(geo.box("floor_seam", (w, 0.01, 0.003), (0, y, 0.0015), m["floor_seam"], coll))
        y += rm["tile"]
    walls = [geo.box("ceiling", (w + 0.3, d + 0.3, 0.08), (0, 0, h + 0.04), m["ceiling"], coll),
             geo.box("wall_front", (w, t, h), (0, d / 2 + t / 2, h / 2), m["wall"], coll),
             geo.box("wall_back", (w, t, h), (0, -d / 2 - t / 2, h / 2), m["wall"], coll),
             geo.box("wall_right", (t, d, h), (w / 2 + t / 2, 0, h / 2), m["wall"], coll)]
    xl, z0, z1, hw, wy = -w / 2 - t / 2, wn["z0"], wn["z1"], wn["w"] / 2, wn["y"]
    walls.append(geo.box("wall_left_low", (t, d, z0), (xl, 0, z0 / 2), m["wall"], coll))
    walls.append(geo.box("wall_left_high", (t, d, h - z1), (xl, 0, (z1 + h) / 2), m["wall"], coll))
    for a, b in ((-d / 2, wy - hw), (wy + hw, d / 2)):
        walls.append(geo.box("wall_left_pier", (t, b - a, z1 - z0), (xl, (a + b) / 2, (z0 + z1) / 2), m["wall"], coll))
    for ob in walls:
        no_shadow(ob)
    obs += walls
    for name, size, loc in (("skirting", (w, 0.02, 0.09), (0, d / 2 - 0.012, 0.045)),
                            ("skirting", (w, 0.02, 0.09), (0, -d / 2 + 0.012, 0.045)),
                            ("skirting", (0.02, d, 0.09), (w / 2 - 0.012, 0, 0.045)),
                            ("skirting", (0.02, d, 0.09), (-w / 2 + 0.012, 0, 0.045))):
        obs.append(geo.box(name, size, loc, m["skirting"], coll))
    f, xf = wn["frame"], -w / 2 + 0.01
    for name, size, loc in (("win_frame", (0.08, f, z1 - z0), (xf, wy - hw + f / 2, (z0 + z1) / 2)),
                            ("win_frame", (0.08, f, z1 - z0), (xf, wy + hw - f / 2, (z0 + z1) / 2)),
                            ("win_frame", (0.08, 2 * hw, f), (xf, wy, z1 - f / 2)),
                            ("win_bar", (0.05, 0.035, z1 - z0), (xf - 0.03, wy, (z0 + z1) / 2)),
                            ("win_bar", (0.05, 2 * hw, 0.035), (xf - 0.03, wy, z0 + (z1 - z0) * 0.6))):
        obs.append(geo.box(name, size, loc, m["window_frame"], coll))
    # deep wooden sill: Luna's perch in s22 (top at z0 + sill_t / 2)
    obs.append(geo.box("win_sill", (wn["sill_d"], 2 * hw + 0.2, wn["sill_t"]),
                       (-w / 2 + wn["sill_d"] / 2 - 0.06, wy, z0 + wn["sill_t"] / 2 - 0.03), m["sill"], coll))
    obs.append(no_shadow(geo.box("outside_green", (6.0, d + 10, 0.05), (-w / 2 - 3.2, 0, 0.3), m["outside_green"],
                                 coll)))
    obs.append(no_shadow(geo.box("outside_sky", (0.05, d + 12, 7.0), (-w / 2 - 6.0, 0, 3.5), m["glass_sky"], coll)))
    return obs


def build_breakfast(sp, coll, props_coll, m):
    tb = sp["table"]
    (x, y), (tw, td), th = tb["at"], tb["size"], tb["h"]
    obs = [geo.box("table_top", (tw, td, 0.04), (x, y, th - 0.02), m["table"], coll)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            obs.append(geo.box("table_leg", (0.05, 0.05, th - 0.04), (x + sx * (tw / 2 - 0.06), y + sy * (td / 2 - 0.06),
                                                                      (th - 0.04) / 2), m["table"], coll))
    for cx, cy, turn in sp["chairs"]:
        r = math.radians(turn)
        obs.append(geo.box("chair_seat", (0.4, 0.4, 0.04), (cx, cy, 0.42), m["chair"], coll, rot=(0, 0, r)))
        bx, by = cx - 0.18 * math.sin(r), cy - 0.18 * math.cos(r)
        obs.append(geo.box("chair_back", (0.4, 0.04, 0.42), (bx, by, 0.63), m["chair"], coll, rot=(0, 0, r)))
        for sx in (-1, 1):
            for sy in (-1, 1):
                obs.append(geo.box("chair_leg", (0.04, 0.04, 0.42), (cx + sx * 0.17, cy + sy * 0.17, 0.21),
                                   m["chair"], coll))
    # breakfast: a plate with two idli and a glass of milk (key props, inked)
    px, py = x, y - 0.12
    obs.append(geo.cylinder("plate", 0.12, 0.015, (px, py, th + 0.008), m["plate"], props_coll, segments=24))
    for k in (-1, 1):
        obs.append(geo.sphere("idli", 0.045, (px + k * 0.05, py, th + 0.022), m["idli"], props_coll,
                              scale=(1, 1, 0.45), seg=14, rings=8))
    obs.append(geo.cylinder("milk_glass", 0.035, 0.12, (px + 0.22, py + 0.08, th + 0.06), m["glass"], props_coll,
                            segments=16))
    obs.append(geo.cylinder("milk", 0.032, 0.002, (px + 0.22, py + 0.08, th + 0.105), m["milk"], coll, segments=16))
    return obs


def tanpura(tp, coll, m):
    """Upright tanpura on a ring stand: gourd body with a pale top plate, a long neck, four strings,
    tuning pegs near the head and a bridge. Leans back by lean_deg about x."""
    x, y = tp["at"]
    gr, nl, nr = tp["gourd_r"], tp["neck_l"], tp["neck_r"]
    lean = math.radians(tp["lean_deg"])

    def up(z, off_y=0.0, off_x=0.0):   # point at height z along the leaning axis
        return (x + off_x, y + z * math.sin(lean) + off_y * math.cos(lean), z * math.cos(lean) - off_y * math.sin(lean))
    obs = [geo.torus("tanpura_stand", 0.13, 0.025, (x, y, 0.025), m["tanpura_stand"], coll, segments=20, ring=6)]
    gz = 0.04 + gr * 0.85
    obs.append(geo.sphere("tanpura_gourd", gr, up(gz), m["tanpura_gourd"], coll, scale=(1, 0.9, 0.85),
                          rot=(-lean, 0, 0), seg=20, rings=12))
    obs.append(geo.cylinder("tanpura_top", gr * 0.8, 0.01, up(gz, -gr * 0.88), m["tanpura_top"], coll,
                            rot=(math.pi / 2 - lean, 0, 0), segments=24))
    nz = gz + gr * 0.6 + nl / 2
    obs.append(geo.cylinder("tanpura_neck", nr, nl, up(nz, -0.01), m["tanpura_neck"], coll, rot=(-lean, 0, 0),
                            segments=12, radius2=nr * 1.15))
    hz = gz + gr * 0.6 + nl
    obs.append(geo.box("tanpura_head", (nr * 2.4, nr * 2.2, 0.08), up(hz + 0.03, -0.01), m["tanpura_neck"], coll,
                       rot=(-lean, 0, 0)))
    for k in range(4):   # tuning pegs, two each side
        side = -1 if k % 2 == 0 else 1
        obs.append(geo.cylinder("tanpura_peg", 0.008, 0.09, up(hz - 0.12 - 0.07 * (k // 2), -0.01, side * 0.06),
                                m["tanpura_peg"], coll, rot=(0, math.pi / 2, 0), segments=8))
    obs.append(geo.box("tanpura_bridge", (0.07, 0.02, 0.012), up(gz - gr * 0.25, -gr * 0.9), m["tanpura_top"], coll,
                       rot=(-lean, 0, 0)))
    z_a, z_b = gz - gr * 0.25, hz - 0.02
    for k in range(tp["strings"]):   # bridge on the gourd up to the head, just in front of the neck
        sx = (k - (tp["strings"] - 1) / 2) * 0.012
        obs.append(geo.limb("tanpura_string", up(z_a, -gr * 0.92, sx * 2.0), up(z_b, -nr - 0.004, sx), 0.0018,
                            m["tanpura_string"], coll, segments=4))
    return obs


def build_music_corner(sp, coll, props_coll, m):
    mt = sp["mat"]
    (x, y), (mw, md) = mt["at"], mt["size"]
    obs = [geo.box("mat", (mw, md, 0.012), (x, y, 0.006), m["mat"], coll)]
    n = mt["stripes"]
    for k in range(n):
        obs.append(geo.box("mat_stripe", (0.04, md, 0.002), (x - mw / 2 + mw * (k + 0.5) / n, y, 0.013),
                           m["mat_stripe"], coll))
    cu = sp["cushion"]
    obs.append(geo.sphere("cushion", cu["r"], (cu["at"][0], cu["at"][1], 0.06), m["cushion"], coll,
                          scale=(1, 1, 0.3), seg=18, rings=8))
    obs += tanpura(sp["tanpura"], props_coll, m)
    sb = sp["sruti_box"]
    (sx, sy), (bw, bd, bh) = sb["at"], sb["size"]
    obs.append(geo.box("sruti_box", (bw, bd, bh), (sx, sy, bh / 2 + 0.012), m["sruti"], props_coll))
    obs.append(geo.box("sruti_grille", (bw * 0.7, 0.004, bh * 0.55), (sx, sy - bd / 2 - 0.002, bh / 2 + 0.012),
                       m["sruti_grille"], coll))
    return obs


def build_living(sp, coll, m, rng):
    rm = sp["room"]
    d = rm["d"]
    obs = []
    sh = sp["shelf"]
    (x, y), (w, dd, h) = sh["at"], sh["size"]
    obs.append(geo.box("shelf", (w, dd, 0.04), (x, y, h), m["shelf"], coll))
    obs.append(geo.box("shelf_mid", (w, dd, 0.03), (x, y, h * 0.48), m["shelf"], coll))
    for sx in (-1, 1):
        obs.append(geo.box("shelf_side", (0.04, dd, h), (x + sx * (w / 2 - 0.02), y, h / 2), m["shelf"], coll))
    bx = x - w / 2 + 0.1
    while bx < x + w / 2 - 0.12:
        bw, bh = rng.uniform(0.04, 0.07), rng.uniform(0.2, 0.28)
        obs.append(geo.box("book", (bw, dd * 0.8, bh), (bx, y, h * 0.48 + 0.015 + bh / 2),
                           m[rng.choice(["book_a", "book_b", "book_c"])], coll))
        bx += bw + 0.008
    sf = sp["sofa"]
    (x, y), (w, dd, h) = sf["at"], sf["size"]
    obs.append(geo.box("sofa_base", (w, dd, h), (x, y, h / 2), m["sofa"], coll))
    obs.append(geo.box("sofa_back", (0.2, dd, 0.45), (x + w / 2 - 0.1, y, h + 0.22), m["sofa"], coll))
    for k in (-1, 1):
        obs.append(geo.box("sofa_arm", (w, 0.16, 0.25), (x, y + k * (dd / 2 - 0.08), h + 0.12), m["sofa"], coll))
        obs.append(geo.box("sofa_cushion", (w - 0.24, dd / 2 - 0.2, 0.1), (x - 0.08, y + k * (dd / 4 - 0.04), h + 0.05),
                           m["sofa_cushion"], coll))
    rg = sp["rug"]
    obs.append(geo.box("rug_edge", (rg["size"][0] + 0.08, rg["size"][1] + 0.08, 0.006), (*rg["at"], 0.003),
                       m["rug_edge"], coll))
    obs.append(geo.box("rug", (*rg["size"], 0.008), (*rg["at"], 0.005), m["rug"], coll))
    yw = d / 2 - 0.02
    for k, (fx, fz, shape) in enumerate(sp["frames"]):   # framed shape drawings, no words
        obs.append(geo.box("frame", (0.46, 0.03, 0.36), (fx, yw, fz), m["frame"], coll))
        if shape == "sun_hill":   # loop 23: small sun over rolling hills on sky-tinted paper (not a lone disc)
            obs.append(geo.box("frame_paper", (0.38, 0.01, 0.28), (fx, yw - 0.02, fz), m["frame_paper_sky"], coll))
            obs.append(geo.cylinder("frame_sun", 0.042, 0.006, (fx + 0.095, yw - 0.028, fz + 0.06), m["frame_sun"],
                                    coll, rot=(math.pi / 2, 0, 0), segments=16))
            for hx, hw, hh, hm in ((-0.06, 0.13, 0.05, "frame_hill_a"), (0.08, 0.11, 0.04, "frame_hill_b")):
                obs.append(geo.sphere("frame_hill", 1.0, (fx + hx, yw - 0.027, fz - 0.135 + hh), m[hm], coll,
                                      scale=(hw, 0.004, hh), seg=16, rings=8))
            obs.append(geo.box("frame_ground", (0.38, 0.006, 0.05), (fx, yw - 0.029, fz - 0.115), m["frame_hill_a"],
                               coll))
            continue
        obs.append(geo.box("frame_paper", (0.38, 0.01, 0.28), (fx, yw - 0.02, fz), m["frame_paper"], coll))
        seg = {"circle": 20, "triangle": 3, "square": 4}[shape]
        rot = (math.pi / 2, 0, 0) if shape != "square" else (math.pi / 2, math.pi / 4, 0)
        obs.append(geo.cylinder("frame_shape", 0.09, 0.006, (fx, yw - 0.028, fz), m[["shape_a", "shape_b", "shape_c"][k % 3]],
                                coll, rot=rot, segments=seg))
    px, py = sp["plant"]["at"]
    obs.append(geo.cylinder("pot", 0.16, 0.3, (px, py, 0.15), m["pot"], coll, segments=16, radius2=0.12))
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-0.2, 0.2)
        obs.append(geo.sphere("leaf", 0.16, (px + 0.12 * math.cos(a), py + 0.12 * math.sin(a), 0.45 + rng.uniform(0, 0.25)),
                              m["leaf"], coll, scale=(1, 0.45, 0.25), rot=(0.5, 0, a), seg=10, rings=6))
    return obs


def build_music_room(coll, material_fn, seed, props_coll=None, tod="warm_afternoon", seg=None):
    """material_fn(name, hex) -> material. Returns {"objects", "spec", "key_props", "text_objects", ...}."""
    sp = load_spec()
    rng = random.Random(seed + 22)
    props_coll = props_coll or coll
    m = {k: material_fn("mr_" + k, v) for k, v in sp["colors"].items()}
    obs = build_room(sp, coll, m)
    obs += build_breakfast(sp, coll, props_coll, m)
    obs += build_music_corner(sp, coll, props_coll, m)
    obs += build_living(sp, coll, m, rng)
    return {"objects": obs, "spec": sp, "text_objects": [o.name for o in obs if o.type == "FONT"],
            "key_props": sorted({o.name.split(".")[0] for o in obs if props_coll in o.users_collection}),
            "exposure_offset": 0.0,
            "note": "invented living room with a music corner; tanpura, sruti box, breakfast table; no words or numbers"}
