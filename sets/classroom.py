"""Classroom (P2, loop 19): Harika's classroom at the invented school for s10-s14. Desks in rows
facing the board wall (+y), a wordless shape chart (circle, square, triangle, rectangle), a board
with chalk shapes, windows in the left wall, an art corner with an easel, sketchbooks and pencil
cups. Data in sets/classroom.json. No words, numbers or logos. Functions only, seeded."""
import json
import math
import os
import random

from sets import geo
from sets.bedroom import no_shadow

HERE = os.path.dirname(os.path.abspath(__file__))


def load_spec():
    with open(os.path.join(HERE, "classroom.json")) as fh:
        return json.load(fh)


def face_y(name, shape, r, loc, mat, coll, segments):
    """A flat disc / polygon facing -y (towards the class). The cone's first vertex is local +y, so
    rot x = 90 deg puts it at +z: segments=3 gives a triangle pointing up."""
    return geo.cylinder(name, r, 0.008, loc, mat, coll, rot=(math.pi / 2, 0, 0), segments=segments)


def build_room(sp, coll, m):
    rm, wn, dr = sp["room"], sp["windows"], sp["door"]
    w, d, h, t = rm["w"], rm["d"], rm["h"], rm["wall_t"]
    obs = [geo.box("floor", (w, d, 0.04), (0, 0, -0.02), m["floor"], coll)]
    x = -w / 2 + 0.6
    while x < w / 2:
        obs.append(geo.box("floor_seam", (0.012, d, 0.004), (x, 0, 0.002), m["floor_seam"], coll))
        x += 0.6
    walls = [geo.box("ceiling", (w + 0.3, d + 0.3, 0.08), (0, 0, h + 0.04), m["ceiling"], coll),
             geo.box("wall_front", (w, t, h), (0, d / 2 + t / 2, h / 2), m["wall"], coll),
             geo.box("wall_back", (w, t, h), (0, -d / 2 - t / 2, h / 2), m["wall"], coll)]
    # left wall (-x) with three window openings
    xl = -w / 2 - t / 2
    z0, z1, hw = wn["z0"], wn["z1"], wn["w"] / 2
    walls.append(geo.box("wall_left_low", (t, d, z0), (xl, 0, z0 / 2), m["wall"], coll))
    walls.append(geo.box("wall_left_high", (t, d, h - z1), (xl, 0, (z1 + h) / 2), m["wall"], coll))
    edges = [-d / 2] + [v for y in wn["ys"] for v in (y - hw, y + hw)] + [d / 2]
    for a, b in zip(edges[0::2], edges[1::2]):
        walls.append(geo.box("wall_left_pier", (t, b - a, z1 - z0), (xl, (a + b) / 2, (z0 + z1) / 2), m["wall"], coll))
    # right wall (+x) with the door opening
    xr = w / 2 + t / 2
    for name, (a, b, za, zb) in {"front": (dr["y1"], d / 2, 0, h), "back": (-d / 2, dr["y0"], 0, h),
                                 "above": (dr["y0"], dr["y1"], dr["h"], h)}.items():
        walls.append(geo.box(f"wall_right_{name}", (t, b - a, zb - za), (xr, (a + b) / 2, (za + zb) / 2),
                             m["wall"], coll))
    for ob in walls:
        no_shadow(ob)
    obs += walls
    obs.append(geo.box("door", (0.05, dr["y1"] - dr["y0"], dr["h"]), (w / 2 + 0.02, (dr["y0"] + dr["y1"]) / 2,
                                                                        dr["h"] / 2), m["door"], coll))
    # wainscot band + skirting on the three solid walls
    wh = rm["wainscot_h"]
    obs.append(geo.box("wainscot_front", (w, 0.01, wh), (0, d / 2 - 0.006, wh / 2), m["wall_low"], coll))
    obs.append(geo.box("wainscot_back", (w, 0.01, wh), (0, -d / 2 + 0.006, wh / 2), m["wall_low"], coll))
    obs.append(geo.box("wainscot_left", (0.01, d, min(wh, z0)), (-w / 2 + 0.006, 0, min(wh, z0) / 2),
                       m["wall_low"], coll))
    for name, size, loc in (("skirting_front", (w, 0.02, 0.09), (0, d / 2 - 0.012, 0.045)),
                            ("skirting_back", (w, 0.02, 0.09), (0, -d / 2 + 0.012, 0.045)),
                            ("skirting_left", (0.02, d, 0.09), (-w / 2 + 0.012, 0, 0.045))):
        obs.append(geo.box(name, size, loc, m["skirting"], coll))
    # window frames + cross bars + sills, a sky card and grass outside
    f, xf = wn["frame"], -w / 2 + 0.01
    for y in wn["ys"]:
        for name, size, loc in (("win_frame", (0.08, f, z1 - z0), (xf, y - hw + f / 2, (z0 + z1) / 2)),
                                ("win_frame", (0.08, f, z1 - z0), (xf, y + hw - f / 2, (z0 + z1) / 2)),
                                ("win_frame", (0.08, 2 * hw, f), (xf, y, z0 + f / 2)),
                                ("win_frame", (0.08, 2 * hw, f), (xf, y, z1 - f / 2)),
                                ("win_bar", (0.05, 0.035, z1 - z0), (xf - 0.03, y, (z0 + z1) / 2)),
                                ("win_bar", (0.05, 2 * hw, 0.035), (xf - 0.03, y, z0 + (z1 - z0) * 0.6)),
                                ("win_sill", (0.2, 2 * hw + 0.16, 0.04), (-w / 2 + 0.06, y, z0 - 0.02))):
            obs.append(geo.box(name, size, loc, m["window_frame"], coll))
    obs.append(no_shadow(geo.box("outside_grass", (8.0, d + 12, 0.05), (-w / 2 - 4.2, 0, 0.3), m["outside_grass"],
                                 coll)))
    obs.append(no_shadow(geo.box("outside_sky", (0.05, d + 14, 6.0), (-w / 2 - 8.0, 0, 3.0), m["glass_sky"], coll)))
    # ceiling light panels (plain light tiles, not emitters, so no grade surprises)
    for x in (-2.4, 0.0, 2.4):
        for y in (-2.0, 1.5):
            obs.append(no_shadow(geo.box("ceiling_panel", (1.2, 0.5, 0.03), (x, y, h - 0.015), m["ceiling_panel"],
                                         coll)))
    return obs


def build_front(sp, coll, props_coll, m):
    """Board with chalk shapes, the shape chart, the teacher's desk, a plant and a clock with no numbers."""
    d, bd, ch = sp["room"]["d"], sp["board"], sp["chart"]
    yw = d / 2 - 0.01
    obs = [geo.box("board_frame", (bd["w"] + 2 * bd["frame"], 0.04, bd["h"] + 2 * bd["frame"]),
                   (bd["x"], yw - 0.02, bd["z"]), m["board_frame"], props_coll),
           geo.box("board", (bd["w"], 0.05, bd["h"]), (bd["x"], yw - 0.03, bd["z"]), m["board"], coll),
           geo.box("chalk_ledge", (bd["w"], 0.1, 0.03), (bd["x"], yw - 0.07, bd["z"] - bd["h"] / 2 - 0.05),
                   m["board_frame"], coll)]
    yb = yw - 0.06
    # chalk outlines of a circle and a triangle, echoing the chart (shapes only)
    obs.append(geo.torus("chalk_circle", 0.22, 0.012, (bd["x"] - 0.7, yb, bd["z"] + 0.05), m["chalk"], coll,
                         rot=(math.pi / 2, 0, 0), segments=28, ring=4))
    obs.append(geo.torus("chalk_triangle", 0.26, 0.012, (bd["x"] + 0.5, yb, bd["z"] + 0.0), m["chalk"], coll,
                         rot=(math.pi / 2, -math.pi / 2, 0), segments=3, ring=4))
    obs.append(geo.box("chalk_stick", (0.08, 0.02, 0.02), (bd["x"] + 1.0, yw - 0.1, bd["z"] - bd["h"] / 2 - 0.025),
                       m["chalk"], coll))
    # shape chart: paper with a teal rim, four flat colour shapes in a 2 x 2 grid
    obs.append(geo.box("chart_rim", (ch["w"] + 0.06, 0.02, ch["h"] + 0.06), (ch["x"], yw - 0.01, ch["z"]),
                       m["chart_rim"], props_coll))
    obs.append(geo.box("chart_paper", (ch["w"], 0.02, ch["h"]), (ch["x"], yw - 0.02, ch["z"]), m["chart_paper"],
                       props_coll))
    yc, dx, dz = yw - 0.035, ch["w"] / 4, ch["h"] / 4
    obs.append(face_y("chart_circle", "disc", 0.15, (ch["x"] - dx, yc, ch["z"] + dz), m["shape_circle"], props_coll,
                      24))
    obs.append(geo.box("chart_square", (0.28, 0.008, 0.28), (ch["x"] + dx, yc, ch["z"] + dz), m["shape_square"],
                       props_coll))
    obs.append(face_y("chart_triangle", "tri", 0.18, (ch["x"] - dx, yc, ch["z"] - dz - 0.03), m["shape_triangle"],
                      props_coll, 3))
    obs.append(geo.box("chart_rect", (0.34, 0.008, 0.2), (ch["x"] + dx, yc, ch["z"] - dz), m["shape_rect"],
                       props_coll))
    # wall clock with hands only
    obs.append(geo.torus("clock_rim", 0.2, 0.02, (-3.4, yw - 0.03, 2.55), m["clock_rim"], coll,
                         rot=(math.pi / 2, 0, 0), segments=24, ring=6))
    obs.append(face_y("clock_face", "disc", 0.2, (-3.4, yw - 0.02, 2.55), m["chart_paper"], coll, 24))
    obs.append(geo.box("clock_hand", (0.02, 0.01, 0.15), (-3.4, yw - 0.035, 2.61), m["clock_hand"], coll))
    obs.append(geo.box("clock_hand", (0.11, 0.01, 0.02), (-3.35, yw - 0.035, 2.55), m["clock_hand"], coll))
    td = sp["teacher_desk"]
    obs += desk("teacher_desk", td["x"], td["y"], td["w"], td["d"], td["top_z"], m["teacher_desk"], m["teacher_desk"],
                coll)
    obs.append(geo.cylinder("plant_pot", 0.12, 0.2, (td["x"] + 0.45, td["y"], td["top_z"] + 0.1), m["plant_pot"],
                            coll, segments=12, radius2=0.09))
    obs.append(geo.sphere("plant", 0.2, (td["x"] + 0.45, td["y"], td["top_z"] + 0.34), m["leaf"], coll,
                          scale=(1, 1, 0.9), seg=12, rings=8))
    obs.append(geo.box("teacher_book", (0.3, 0.22, 0.04), (td["x"] - 0.3, td["y"], td["top_z"] + 0.02),
                       m["sketch_cover"], coll))
    return obs


def desk(name, x, y, w, dpt, top_z, top_mat, leg_mat, coll):
    obs = [geo.box(f"{name}_top", (w, dpt, 0.04), (x, y, top_z - 0.02), top_mat, coll)]
    for sx in (1, -1):
        for sy in (1, -1):
            obs.append(geo.box(f"{name}_leg", (0.04, 0.04, top_z - 0.04),
                               (x + sx * (w / 2 - 0.05), y + sy * (dpt / 2 - 0.05), (top_z - 0.04) / 2), leg_mat, coll))
    return obs


def chair(x, y, seat_z, m, coll):
    obs = [geo.box("chair_seat", (0.4, 0.38, 0.04), (x, y, seat_z), m["chair"], coll),
           geo.box("chair_back", (0.4, 0.03, 0.3), (x, y - 0.18, seat_z + 0.22), m["chair"], coll)]
    for sx in (1, -1):
        for sy in (1, -1):
            obs.append(geo.box("chair_leg", (0.03, 0.03, seat_z), (x + sx * 0.17, y + sy * 0.16, seat_z / 2),
                               m["desk_leg"], coll))
    return obs


def sketchbook(name, x, y, z, m, coll, open_=True, turn=0.0, plain_coll=None):
    """Closed: a cover block. Open: two cream pages on a cover, with a few doodle shapes.
    Loop 20: only the cover is inked (coll); pages + doodles go to plain_coll (no Line Art), so a
    distant sketchbook no longer turns into a black tray."""
    plain_coll = plain_coll or coll
    if not open_:
        return [geo.box(name, (0.3, 0.22, 0.025), (x, y, z + 0.012), m["sketch_cover"], coll, rot=(0, 0, turn))]
    obs = [geo.box(name + "_cover", (0.48, 0.32, 0.012), (x, y, z + 0.006), m["sketch_cover"], coll),
           geo.box(name + "_page", (0.22, 0.29, 0.01), (x - 0.115, y, z + 0.016), m["paper"], plain_coll),
           geo.box(name + "_page", (0.22, 0.29, 0.01), (x + 0.115, y, z + 0.016), m["paper"], plain_coll)]
    obs.append(geo.torus(name + "_doodle", 0.05, 0.005, (x - 0.12, y + 0.04, z + 0.023), m["doodle"], plain_coll,
                         segments=16, ring=3))
    obs.append(geo.torus(name + "_doodle", 0.035, 0.005, (x + 0.1, y - 0.03, z + 0.023), m["doodle"], plain_coll,
                         segments=16, ring=3))
    return obs


def pencil_cup(x, y, z, m, coll, rng, plain_coll=None):
    """Loop 20: the cup is inked (coll); the thin pencils go to plain_coll (no Line Art)."""
    plain_coll = plain_coll or coll
    obs = [geo.cylinder("pencil_cup", 0.045, 0.1, (x, y, z + 0.05), m["pencil_cup"], coll, segments=12)]
    for k, key in enumerate(("pencil_a", "pencil_b", "pencil_c", "pencil_d")):
        a = 2 * math.pi * k / 4 + rng.uniform(-0.3, 0.3)
        tilt = rng.uniform(0.08, 0.2)
        obs.append(geo.cylinder("pencil", 0.008, 0.17, (x + 0.02 * math.cos(a), y + 0.02 * math.sin(a), z + 0.14),
                                m[key], plain_coll, rot=(tilt * math.sin(a), -tilt * math.cos(a), 0), segments=6))
    return obs


def build_desks(sp, coll, props_coll, m, rng):
    dk = sp["desks"]
    obs = []
    hc, hr = dk["harika_desk"]
    for ci, x in enumerate(dk["cols"]):
        for ri, y in enumerate(dk["rows"]):
            obs += desk("desk", x, y, dk["w"], dk["d"], dk["top_z"], m["desk_top"], m["desk_leg"], coll)
            for sx in (-0.27, 0.27):   # two chairs per desk, tucked in on the class side
                obs += chair(x + sx, y - dk["d"] / 2 - 0.12, dk["chair_seat_z"], m, coll)
            if (ci, ri) == (hc, hr):
                obs += sketchbook("harika_sketchbook", x + 0.15, y - 0.05, dk["top_z"], m, props_coll, open_=True,
                                  plain_coll=coll)
                obs += pencil_cup(x - 0.38, y + 0.12, dk["top_z"], m, props_coll, rng, plain_coll=coll)
            elif rng.random() < 0.55:
                obs += sketchbook("sketchbook", x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.05, 0.08),
                                  dk["top_z"], m, coll, open_=False, turn=rng.uniform(-0.4, 0.4))
    return obs


def build_art_corner(sp, coll, props_coll, m, rng):
    ac, d = sp["art_corner"], sp["room"]["d"]
    x, y, w, dpt, top = ac["table"]
    obs = desk("art_table", x, y, w, dpt, top, m["desk_top"], m["desk_leg"], coll)
    obs += pencil_cup(x - 0.5, y + 0.15, top, m, props_coll, rng, plain_coll=coll)
    obs += pencil_cup(x - 0.3, y - 0.2, top, m, props_coll, rng, plain_coll=coll)
    obs += sketchbook("art_sketchbook", x + 0.3, y, top, m, props_coll, open_=True, plain_coll=coll)
    for k in range(3):   # paint pots
        key = ("bin_a", "bin_c", "bin_d")[k]
        obs.append(geo.cylinder("paint_pot", 0.05, 0.08, (x - 0.05 + k * 0.13, y + 0.25, top + 0.04), m[key], coll,
                                segments=10))
    # easel with a pinned sheet showing a sun, built facing -y, then turned by its yaw about its foot
    ex, ey, yaw = ac["easel"]
    easel = []
    for sx in (-0.28, 0.28):
        easel.append(geo.box("easel_leg", (0.04, 0.04, 1.55), (ex + sx, ey, 0.78), m["easel"], props_coll,
                             rot=(math.radians(-8), 0, math.radians(-sx * 20))))
    easel.append(geo.box("easel_leg", (0.04, 0.04, 1.45), (ex, ey + 0.25, 0.72), m["easel"], props_coll,
                         rot=(math.radians(-18), 0, 0)))
    easel.append(geo.box("easel_ledge", (0.7, 0.08, 0.03), (ex, ey - 0.06, 0.78), m["easel"], props_coll))
    easel.append(geo.box("easel_paper", (0.62, 0.015, 0.75), (ex, ey - 0.08, 1.18), m["paper"], props_coll,
                         rot=(math.radians(8), 0, 0)))
    easel.append(geo.cylinder("easel_sun", 0.12, 0.008, (ex, ey - 0.095, 1.25), m["shape_triangle"], props_coll,
                              rot=(math.pi / 2 + math.radians(8), 0, 0), segments=20))
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for ob in easel:
        dx, dy = ob.location.x - ex, ob.location.y - ey
        ob.location.x, ob.location.y = ex + dx * c - dy * s_, ey + dx * s_ + dy * c
        ob.rotation_euler.z += math.radians(yaw)
    obs += easel
    # low cubby shelf against the back wall with colour bins
    x0, x1, sh = ac["shelf"]
    ys = -d / 2 + 0.22
    obs.append(geo.box("cubby", (x1 - x0, 0.4, sh), ((x0 + x1) / 2, ys, sh / 2), m["easel"], coll))
    step = (x1 - x0) / ac["bins"]
    for k in range(ac["bins"]):
        key = ("bin_a", "bin_b", "bin_c", "bin_d")[k % 4]
        obs.append(geo.box("cubby_bin", (step * 0.8, 0.36, sh * 0.38), (x0 + step * (k + 0.5), ys + 0.05, sh * 0.25),
                           m[key], coll))
    return obs


def build_pinned(sp, coll, m):
    """Children's drawings pinned on the back wall: shapes only (sun, house, flower), no words."""
    d = sp["room"]["d"]
    yw = -d / 2 + 0.02
    obs = []
    for pd in sp["pinned"]:
        x, z = pd["x"], pd["z"]
        obs.append(geo.box("pinned_paper", (0.5, 0.01, 0.38), (x, yw, z), m["paper"], coll))
        y = yw + 0.012
        flip = (math.pi / 2, 0, 0)
        if pd["d"] == "sun":
            obs.append(geo.cylinder("doodle_sun", 0.08, 0.006, (x, y, z + 0.03), m["shape_triangle"], coll, rot=flip,
                                    segments=16))
            obs.append(geo.torus("doodle_ring", 0.12, 0.006, (x, y, z + 0.03), m["shape_circle"], coll, rot=flip,
                                 segments=16, ring=3))
        elif pd["d"] == "house":
            obs.append(geo.box("doodle_wall", (0.18, 0.006, 0.13), (x, y, z - 0.06), m["shape_square"], coll))
            obs.append(geo.cylinder("doodle_roof", 0.13, 0.006, (x, y, z + 0.06), m["shape_circle"], coll,
                                    rot=flip, segments=3))
        else:
            obs.append(geo.box("doodle_stem", (0.012, 0.006, 0.18), (x, y, z - 0.07), m["shape_rect"], coll))
            obs.append(geo.cylinder("doodle_petals", 0.07, 0.006, (x, y, z + 0.05), m["shape_circle"], coll, rot=flip,
                                    segments=5))
    return obs


def build_classroom(coll, material_fn, seed, props_coll=None, tod="classroom", seg=None):
    """material_fn(name, hex) -> material. Returns {"objects", "spec", "key_props", "text_objects", ...}."""
    sp = load_spec()
    rng = random.Random(seed + 19)
    props_coll = props_coll or coll
    m = {k: material_fn("cl_" + k, v) for k, v in sp["colors"].items()}
    obs = build_room(sp, coll, m)
    obs += build_front(sp, coll, props_coll, m)
    obs += build_desks(sp, coll, props_coll, m, rng)
    obs += build_art_corner(sp, coll, props_coll, m, rng)
    obs += build_pinned(sp, coll, m)
    return {"objects": obs, "spec": sp, "text_objects": [o.name for o in obs if o.type == "FONT"],
            "key_props": sorted({o.name.split(".")[0] for o in obs if props_coll in o.users_collection}),
            "exposure_offset": 0.0,
            "note": "invented classroom; shapes only on the chart, board and pinned drawings; no words or numbers"}
