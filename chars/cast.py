"""Supporting cast from the same character factory (P1, loop 15).

Every cast skeleton is derived from chars/skeletons/harika.json by plain functions:
  - vertical stretch of the body below the neck (fz) and a width scale (wx) on joint x and radii,
    the head ball moved up with the neck (face, hair and helmet are head-relative, so they follow);
  - the same z/x mapping applied to outfit cut planes, necklines and hem heights;
  - own palette (skin, hair, lids), hair shape and outfit pieces/colours.
Classmates are seeded (random.Random(SEED)): height, build, skin tone, hair colour + style, uniform.
Writes chars/skeletons/{teacher,guard,classmate_1..4}.json (deterministic: same seed -> same JSON).

Usage:
  python3 chars/cast.py --write                       # (re)write the skeleton JSONs (no bpy needed)
  xvfb-run -a python3 chars/cast.py --lineup          # build all + Harika, render chars/out/cast_lineup.png
                                                       # and chars/out/cast_report.json
Functions only; content is plain JSON; fixed seed."""
import copy
import json
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

SKEL_DIR = os.path.join(ROOT, "chars", "skeletons")
OUT = os.path.join(ROOT, "chars", "out")
SEED = 15
Z_NECK = 0.97  # raw skeleton z: below it the body stretches by fz, above it things move up

SKIN_TONES = ["#A86F4C", "#E0B08A", "#8D5A3B", "#D49A6A", "#B97F58", "#C9946B"]
HAIR_COLORS = ["#1F1714", "#2A1E1B", "#3B2A22", "#4A3426"]
CLASSMATE_COLORS_TIE = ["#E07A5F", "#81B29A", "#F2CC8F", "#7F95D1", "#B784A7"]  # style palette.classmates


def load_base():
    with open(os.path.join(SKEL_DIR, "harika.json")) as fh:
        return json.load(fh)


def map_z(z, fz):
    return z * fz if z <= Z_NECK else z + Z_NECK * (fz - 1.0)


def map_point(p, fz, wx):
    return [round(p[0] * wx, 4), p[1], round(map_z(p[2], fz), 4)]


def stretch_joints(joints, fz, wx, wr):
    out = {}
    for n, j in joints.items():
        out[n] = {"pos": map_point(j["pos"], fz, wx), "radius": [round(r * wr, 4) for r in j["radius"]],
                  "parent": j["parent"]}
    return out


def stretch_piece(piece, fz, wx):
    """Outfit z/x values live in raw skeleton metres: map them with the body."""
    pc = copy.deepcopy(piece)
    for c in pc.get("cuts", []):
        c["co"] = map_point(c["co"], fz, wx)
    if pc.get("neckline"):
        nk = pc["neckline"]
        nk["center"] = map_point(nk["center"], fz, wx)
        if "radii" in nk:
            nk["radii"] = [round(nk["radii"][0] * wx, 4), nk["radii"][1], nk["radii"][2]]
    for key in ("z_top", "z_bot"):
        if key in pc:
            pc[key] = round(map_z(pc[key], fz), 4)
    if pc.get("hide_body_under"):
        pc["hide_body_under"] = {"z_max": round(map_z(pc["hide_body_under"]["z_max"], fz), 4)}
    if pc.get("zrange"):
        pc["zrange"] = [round(map_z(z, fz), 4) for z in pc["zrange"]]
    for note in [k for k in pc if k.startswith("note")]:
        del pc[note]
    return pc


def set_bottom(pc, z):
    """Move a shell's waist cut (the plane facing down). Loop 15: at z 0.60 the cut runs through
    the pelvis/hip bone border, where the dominant-bone test leaves a ragged edge; 0.63+ is clean."""
    for b in ("hip_L", "hip_R"):  # the side verts at the waist belong to the hip bones
        if b not in pc["bones"]:
            pc["bones"] = pc["bones"] + [b]
    for c in pc["cuts"]:
        if not c["bones"] and c["no"] == [0, 0, -1]:
            c["co"] = [c["co"][0], c["co"][1], z]
    return pc


def set_top(pc, z):
    for c in pc["cuts"]:
        if not c["bones"] and c["no"] == [0, 0, 1]:
            c["co"] = [c["co"][0], c["co"][1], z]
    return pc


def school_pieces(base):
    return {p["id"]: p for p in base["outfits"]["school"]["pieces"]}


def trousers_piece(base, color="trousers"):
    """Long trousers: the school tights shell (pelvis + legs, inverted-hull outline, body masked
    under it) in a trouser colour, top cut at the waist."""
    pc = copy.deepcopy(school_pieces(base)["socks"])
    pc["id"], pc["color"] = "trousers", color
    pc["bones"] = pc["bones"] + ["spine"]  # the waist (z 0.58-0.69) is the spine bone's
    pc["offset_m"] = 0.006  # under the shirt (0.01), which overlaps the trouser top
    return set_top(pc, 0.67)


def long_sleeve_shirt(base, color="shirt"):
    pc = copy.deepcopy(school_pieces(base)["shirt"])
    pc["color"] = color
    pc["bones"] = pc["bones"] + ["wrist_L", "wrist_R"]
    pc["cuts"] = [c for c in pc["cuts"] if not c["bones"]]  # drop the short-sleeve planes
    return set_bottom(pc, 0.635)


def teacher_outfit(base):
    sp = school_pieces(base)
    blouse = copy.deepcopy(sp["shirt"])
    blouse["id"], blouse["color"] = "blouse", "blouse"
    drape = {"id": "sari", "kind": "hem", "color": "sari", "bone": "pelvis", "z_top": 0.66, "z_bot": 0.075,
             "margin_m": 0.03, "flare": 1.22, "thickness_m": 0.008,
             "extent_bones": ["pelvis", "spine", "hip_L", "hip_R"],
             "trim": {"height_m": 0.05, "color": "border"}}
    return {"note": "Loop 15 (cast.py): dance/class teacher in a practice sari: terracotta blouse, teal drape "
                    "with a gold border to the ankle; barefoot for the dance hall.",
            "colors": {"blouse": "#B5524A", "sari": "#4E8C84", "border": "#D9A441"},
            "pieces": [blouse, drape]}


def guard_outfit(base):
    sp = school_pieces(base)
    vest = copy.deepcopy(sp["pinafore_bib"])
    vest["id"], vest["color"], vest["offset_m"] = "vest", "vest", 0.03
    vest["bones"] = ["pelvis", "spine", "chest", "neck", "shoulder_L", "shoulder_R"]
    vest["cuts"] = [{"co": [0, 0, 0.85], "no": [0, 0, 1], "bones": []},
                    {"co": [0, 0, 0.64], "no": [0, 0, -1], "bones": []},
                    {"co": [0.14, 0, 0], "no": [1, 0, 0], "bones": []},
                    {"co": [-0.14, 0, 0], "no": [-1, 0, 0], "bones": []}]
    stripe = copy.deepcopy(vest)
    stripe["id"], stripe["color"], stripe["offset_m"] = "vest_stripe", "stripe", 0.034
    stripe["cuts"] = [{"co": [0, 0, 0.735], "no": [0, 0, 1], "bones": []},
                      {"co": [0, 0, 0.705], "no": [0, 0, -1], "bones": []},
                      {"co": [0.14, 0, 0], "no": [1, 0, 0], "bones": []},
                      {"co": [-0.14, 0, 0], "no": [-1, 0, 0], "bones": []}]
    return {"note": "Loop 15 (cast.py): crossing guard: blue long-sleeved shirt, navy trousers, marigold "
                    "hi-vis vest with a light reflective band, dark shoes; holds a STOP sign (no logo).",
            "colors": {"shirt": "#4F6D8F", "trousers": "#2B3A55", "vest": "#F2B33D", "stripe": "#EDEBE2",
                       "shoes": "#3B2F2A"},
            "pieces": [long_sleeve_shirt(base), trousers_piece(base), vest, stripe, sp["shoes"]]}


def boy_uniform(base):
    sp = school_pieces(base)
    return {"note": "Loop 15 (cast.py): school uniform with trousers: white short-sleeved shirt, navy "
                    "trousers, dark shoes.",
            "colors": {"shirt": "#FFFFFF", "trousers": "#2B3A55", "shoes": "#3B2F2A"},
            "pieces": [set_bottom(copy.deepcopy(sp["shirt"]), 0.635), trousers_piece(base), sp["shoes"]]}


def hair_style(base, style, material, rng=None, tie="marigold"):
    hs = copy.deepcopy(base["hair"])
    hs["material"] = material
    for note in [k for k in hs if k.startswith("note")]:
        del hs[note]
    if style == "ponytail":
        hs["ponytail"]["tie_material"] = tie
        if rng:
            hs["fringe_el"] = round(rng.uniform(32, 38), 1)
            hs["fringe_clumps"] = rng.choice([5, 6, 7, 8])
    elif style == "bun":
        hs["ponytail"] = {"anchor_el": -20, "points_R": [[0, 0, 0], [0, 0.16, -0.02], [0, 0.27, -0.1],
                                                         [0, 0.27, -0.22], [0, 0.17, -0.3]],
                          "radii_R": [0.14, 0.25, 0.29, 0.24, 0.07], "flatten": 0.95, "tie_radius_R": 0.09,
                          "tie_material": tie}
        hs["fringe_el"], hs["fringe_scallop_deg"], hs["fringe_clumps"] = 40, 2, 3
        hs["back_el"], hs["side_el"] = -40, -20
    elif style == "bob":
        del hs["ponytail"]
        hs["side_el"], hs["back_el"], hs["back_volume_R"] = -34, -48, 0.09
        if rng:
            hs["fringe_el"] = round(rng.uniform(30, 36), 1)
    elif style == "short":
        del hs["ponytail"]
        hs["fringe_el"], hs["fringe_scallop_deg"], hs["fringe_clumps"] = 46, 3, 9
        hs["sideburn_deg"], hs["side_el"], hs["back_el"] = 14, -6, -28
        hs["top_volume_R"], hs["back_volume_R"], hs["thickness_R"] = 0.09, 0.03, 0.04
        if rng:
            hs["fringe_el"] = round(rng.uniform(42, 50), 1)
    return hs


def derive(base, name, height_m, heads, fz, wx, wr, skin, hair_hex, hair, outfit_name, outfit,
           eye_scale=1.0, extra=None):
    sk = copy.deepcopy(base)
    for key in [k for k in sk if k.startswith("note")]:
        del sk[key]
    sk["name"] = name
    sk["note"] = (f"Generated by chars/cast.py from harika.json (loop 15): fz={fz} (body below z {Z_NECK} "
                  f"stretched), wx={wx} (joint x), wr={wr} (radii). Edit cast.py, not this file.")
    sk["height_m"], sk["heads_tall_target"] = height_m, heads
    sk["material"] = f"skin_{name}"
    sk["joints"] = stretch_joints(base["joints"], fz, wx, wr)
    hb = sk["head_ball"]
    hb["center"] = [hb["center"][0], hb["center"][1], round(map_z(hb["center"][2], fz), 4)]
    hb.pop("note", None)
    fc = sk["face"]
    for key in [k for k in fc if k.startswith("note")]:
        del fc[key]
    fc["eye"] = {k: v for k, v in fc["eye"].items() if not k.startswith("note")}
    fc["eye"]["radius_R"] = round(fc["eye"]["radius_R"] * eye_scale, 4)
    fc["materials"] = dict(fc["materials"], brow=f"hair_{name}", lid=f"lid_{name}", nose=f"skin_{name}")
    sk["palette"] = {f"skin_{name}": skin, f"lid_{name}": skin, f"hair_{name}": hair_hex}
    tie = (hair.get("ponytail") or {}).get("tie_material", "")
    if tie.startswith("#"):
        sk["palette"][f"tie_{name}"] = tie
        hair["ponytail"]["tie_material"] = f"tie_{name}"
    sk["hair"] = hair
    sk["outfits"] = {outfit_name: dict(outfit, pieces=[stretch_piece(p, fz, wx) for p in outfit["pieces"]])}
    sk["default_outfit"] = outfit_name
    sk.pop("helmet", None)
    if extra:
        sk.update(extra)
    return sk


def cast_specs(base):
    """All cast skeletons, in a fixed order. Adults ~6 heads (head ball kept, body stretched)."""
    specs = [
        derive(base, "teacher", 1.62, 6.0, 1.42, 1.12, 1.08, "#B97F58", "#1F1714",
               hair_style(base, "bun", "hair_teacher", tie="teacher_border"), "teacher", teacher_outfit(base),
               eye_scale=0.82),
        derive(base, "guard", 1.70, 6.1, 1.47, 1.2, 1.16, "#8D5A3B", "#2A1E1B",
               hair_style(base, "short", "hair_guard"), "guard", guard_outfit(base), eye_scale=0.8,
               extra={"props": {"stop_sign": {"hand": "hand_R", "pole_m": 1.25, "disc_R_m": 0.21,
                                              "hold_lean_deg": 13, "hold_fwd_m": 0.05, "hold_tilt_deg": 22,
                                              "color": "#C8463D", "rim": "#FFFFFF", "word": "STOP"}}}),
    ]
    rng = random.Random(SEED)
    styles = ["ponytail", "short", "bob", "short"]
    skins = rng.sample(SKIN_TONES, 4)
    for i in range(4):
        h = round(rng.uniform(1.21, 1.34), 3)
        fz = round(0.92 + (h - 1.21) * 0.9, 3)
        wx = round(rng.uniform(0.96, 1.05), 3)
        skin = skins[i]
        hair_hex = HAIR_COLORS[rng.randrange(len(HAIR_COLORS))]
        style = styles[i]
        tie = CLASSMATE_COLORS_TIE[i]
        boy = style == "short"
        name = f"classmate_{i + 1}"
        specs.append(derive(base, name, h, round(4.5 * h / 1.28, 2), fz, wx, wx, skin, hair_hex,
                            hair_style(base, style, f"hair_{name}", rng, tie=tie),
                            "school_trousers" if boy else "school",
                            boy_uniform(base) if boy else {"pieces": base["outfits"]["school"]["pieces"]},
                            extra={"seed": SEED, "seed_index": i}))
    return specs


def write_all():
    base = load_base()
    names = []
    for sk in cast_specs(base):
        with open(os.path.join(SKEL_DIR, f"{sk['name']}.json"), "w") as fh:
            json.dump(sk, fh, indent=1, sort_keys=True)
            fh.write("\n")
        names.append(sk["name"])
    return names


CAST_NAMES = ["teacher", "guard", "classmate_1", "classmate_2", "classmate_3", "classmate_4"]


# ---------------------------------------------------------------- Blender part (lineup sheet)

def build_stop_sign(ch, spec, mat_fn, coll):
    """Hand-held crossing sign: pole through the right hand, red octagon with a white rim and the
    word STOP (the only text on the cast). Parented to the hand bone."""
    import bpy
    from mathutils import Matrix, Vector
    from chars.faces import parent_to_bone
    arm = ch["rig"]
    hb = arm.data.bones[spec["hand"]]
    hand = arm.matrix_world @ ((hb.head_local + hb.tail_local) * 0.5)
    r = spec["disc_R_m"]
    pole_len = spec["pole_m"]
    z0 = max(0.04, hand.z - 0.55 * pole_len)
    parts = []
    pole_me = bpy.data.meshes.new("stop_pole")
    bpy_ok = pole_me
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.014, radius2=0.014, depth=pole_len)
    bm.to_mesh(bpy_ok)
    bm.free()
    pole = bpy.data.objects.new("stop_pole", pole_me)
    pole_me.materials.append(mat_fn("stop_pole", "#D8D2C4"))
    coll.objects.link(pole)
    # loop 16: the pole stays in the hand but leans outward (hold_lean_deg) and a little forward, so
    # the plate and pole clear the head and shoulder in every view
    side = 1.0 if hand.x >= arm.matrix_world.translation.x else -1.0
    fwd = spec.get("hold_fwd_m", 0.0)
    lean = math.radians(spec.get("hold_lean_deg", 0.0)) * side
    # loop 17: tilt the pole forward about the grip (hold_tilt_deg) so the plate sits in front of the
    # face in profile; the grip stays in the hand. rot = lean (outward, Y) after tilt (forward, X).
    tilt = math.radians(spec.get("hold_tilt_deg", 0.0))
    rot = Matrix.Rotation(lean, 4, "Y") @ Matrix.Rotation(tilt, 4, "X")
    d = (rot @ Vector((0.0, 0.0, 1.0, 0.0))).xyz.normalized()
    grip = Vector((hand.x + side * 0.02, hand.y - 0.03 - fwd, hand.z))
    above = z0 + pole_len - hand.z          # pole length above the grip (same split as before)
    base = grip + d * (above - pole_len * 0.5)
    parent_to_bone(pole, arm, spec["hand"], Matrix.Translation(base) @ rot)
    parts.append(pole)
    top = grip + d * (above + r * 0.85) + (rot @ Vector((0, -0.02, 0, 0))).xyz
    for nm, rad, col, dy in (("stop_rim", r, spec["rim"], 0.0), ("stop_disc", r * 0.86, spec["color"], -0.006),
                             ("stop_disc_back", r * 0.86, spec["color"], 0.018)):  # red on both sides, word front only
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=8, radius=rad)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(math.radians(90), 3, "X") @ Matrix.Rotation(math.radians(22.5), 3, "Z"))
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nm, me)
        me.materials.append(mat_fn(nm, col))
        sol = ob.modifiers.new("Thickness", "SOLIDIFY")
        sol.thickness = 0.012
        coll.objects.link(ob)
        parent_to_bone(ob, arm, spec["hand"], Matrix.Translation(top + (rot @ Vector((0, dy, 0, 0))).xyz) @ rot)
        parts.append(ob)
    cu = bpy.data.curves.new("stop_word", "FONT")
    cu.body = spec["word"]
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.size = r * 0.62
    cu.extrude = 0.002
    word = bpy.data.objects.new("stop_word", cu)
    cu.materials.append(mat_fn("stop_word", spec["rim"]))
    coll.objects.link(word)
    word.lineart.usage = "EXCLUDE"
    parent_to_bone(word, arm, spec["hand"],
                   Matrix.Translation(top + (rot @ Vector((0, -0.014, 0, 0))).xyz) @ rot
                   @ Matrix.Rotation(math.radians(90), 4, "X"))
    parts.append(word)
    return {"objects": [o.name for o in parts], "word": spec["word"], "top_z_m": round(top.z + r, 3),
            "profile_clear_m": sign_profile_clearance(ch, parts)}


def sign_profile_clearance(ch, parts):
    """Loop 17 lineup check: gap (m) between the sign plate and the head in the side (profile) view,
    measured along the forward axis (-y) in rest pose, where the head is its head ball plus a 3 cm
    nose/hair margin. Positive = clear; the plate only counts where it overlaps the head in height."""
    from mathutils import Vector
    from chars import factory
    name = ch["report"].get("character")
    hb = factory.load_skeleton(name).get("head_ball") if name else None
    if not hb:
        return None
    rig = ch["rig"].matrix_world
    c = rig @ Vector(hb["center"])
    rad = hb["radius"] * max(hb.get("scale", [1, 1, 1])) + 0.03
    head_front, z0, z1 = c.y - rad, c.z - rad, c.z + rad
    best = None
    for ob in parts:
        if not ob.name.startswith(("stop_rim", "stop_disc")):
            continue
        pts = [ob.matrix_world @ Vector(v) for v in ob.bound_box]
        if max(p.z for p in pts) < z0 or min(p.z for p in pts) > z1:
            continue
        gap = head_front - max(p.y for p in pts)
        best = gap if best is None else min(best, gap)
    return round(best, 3) if best is not None else 1.0


def move_character(ch, dx):
    """Shift a built character by moving its rig: body, outfit shells and hems follow through
    their Armature modifiers, face/hair/props through bone parenting."""
    import bpy
    ch["rig"].location.x += dx
    for ob in bpy.data.objects:
        if ob.parent is None and ob is not ch["rig"] and ob.type == "MESH" \
                and not any(m.type == "ARMATURE" for m in ob.modifiers) and ob.name.startswith(ch["report"]["character"]):
            ob.location.x += dx


def lineup(names, out_png):
    import bpy
    from chars import factory
    from render import toon
    from story import story_io
    from PIL import Image
    style = story_io.load("style.json")
    seg = style["color_script"]["segments"]["bright_morning"]
    scene = bpy.context.scene
    scene.render.engine = toon.eevee_engine_id() or "CYCLES"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = style["render"]["samples_preview"]
    res = (1440, 520)
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.view_settings.view_transform = style["render"]["view_transform"]
    coll = bpy.data.collections.new("CAST")
    scene.collection.children.link(coll)
    pal = style["palette"]
    cache = {}

    def mat_fn(mname, _hex):
        if mname not in cache:
            cache[mname] = toon.toon_material(mname, _hex or pal[mname], style, seg)
        return cache[mname]
    # loop 16: slots 1.0 m for kids, 1.2 m for adults so hands and the sign never join silhouettes
    slots = [(1.2 if factory.load_skeleton(n)["height_m"] >= 1.4 else 1.0)
             + (0.35 if factory.load_skeleton(n).get("props", {}).get("stop_sign") else 0.0) for n in names]
    total_w = sum(slots)
    reports = {}
    rigs = []
    xs, acc = [], -total_w / 2.0
    for w in slots:
        xs.append(acc + w / 2.0)
        acc += w
    tallest = 0.0
    for name, x in zip(names, xs):
        ch = factory.build_character(name, coll, mat_fn)
        sk = factory.load_skeleton(name)
        if sk.get("props", {}).get("stop_sign"):
            ch["report"]["stop_sign"] = build_stop_sign(ch, sk["props"]["stop_sign"], mat_fn, coll)
            tallest = max(tallest, ch["report"]["stop_sign"]["top_z_m"])
        move_character(ch, x)
        rigs.append(ch["rig"])
        tallest = max(tallest, ch["report"]["height_m"])
        reports[name] = ch["report"]
    toon.sky_world(scene, seg)
    seg_key = dict(seg, key_angle_deg=style["render"].get("studio_key_angle_deg", seg["key_angle_deg"]))
    toon.key_light(scene, scene.collection, seg_key)
    cam_data = bpy.data.cameras.new("lineup_cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max(total_w + 0.4, tallest * res[0] / res[1] + 0.3)
    cam = bpy.data.objects.new("lineup_cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    dist = 8.0
    la = toon.line_art(scene, coll, cam, style, res[1] / 1080 * 2, dist)
    frames = []
    cz = tallest * 0.5 + 0.04
    # rows: front, 3/4 (camera 35 deg), then side and back by turning every rig in place
    views = [(0, 0), (35, 0), (0, 90), (0, 180)]
    for i, (ang, turn) in enumerate(views):
        a = math.radians(ang)
        for rig in rigs:
            rig.rotation_euler.z = math.radians(turn)
        factory.aim(cam, (dist * math.sin(a), -dist * math.cos(a), cz), (0, 0, cz))
        scene.render.filepath = os.path.join(OUT, f"_lineup_{i}.png")
        bpy.ops.render.render(write_still=True)
        frames.append(scene.render.filepath)
    for rig in rigs:
        rig.rotation_euler.z = 0.0
    ims = [Image.open(p).convert("RGB") for p in frames]
    sheet = Image.new("RGB", (res[0], res[1] * len(ims)))
    for i, im in enumerate(ims):
        sheet.paste(im, (0, i * res[1]))
    sheet.save(out_png)
    for p in frames:
        os.remove(p)
    strokes = toon.stroke_count(la, scene.frame_current) if la else 0
    return reports, strokes, xs


def main(argv):
    if "--write" in argv or "--lineup" in argv:
        names = write_all()
        print("CAST written:", names)
    if "--lineup" in argv:
        import bpy
        os.makedirs(OUT, exist_ok=True)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        order = ["guard", "classmate_1", "classmate_2", "harika", "classmate_3", "classmate_4", "teacher"]  # loop 16: guard at the left end, sign hand outward
        png = os.path.join(OUT, "cast_lineup.png")
        reports, strokes, xs = lineup(order, png)
        keep = ("character", "height_m", "height_target_m", "heads_tall", "heads_tall_target", "bones", "tris",
                "zero_weight_verts", "deform_check_m", "stop_sign")
        rep = {"lineup": os.path.relpath(png, ROOT), "order": order, "x_m": [round(x, 3) for x in xs],
               "line_art_strokes": strokes, "characters": {}}
        for n, r in reports.items():
            row = {k: r[k] for k in keep if k in r}
            if r.get("outfit"):
                row["outfit"] = r["outfit"]["outfit"]
                row["outfit_tris"] = r["outfit"]["tris"]
                row["necklines"] = r["outfit"]["necklines"]
                row["deformed_by_rig"] = r["outfit"]["deformed_by_rig"]
            row["face_tris"] = r.get("face", {}).get("tris")
            row["hair_tris"] = (r.get("hair") or {}).get("tris")
            rep["characters"][n] = row
        for n, r in reports.items():
            if n == "harika":
                continue
            # per-character factory report (eval: G4 neckline check + character points)
            r = dict(r, turnaround=os.path.relpath(png, ROOT), turnaround_note="cast lineup rows: front, 3/4, side, back")
            with open(os.path.join(OUT, f"{n}_report.json"), "w") as fh:
                json.dump(r, fh, indent=2, default=str)
                fh.write("\n")
        with open(os.path.join(OUT, "cast_report.json"), "w") as fh:
            json.dump(rep, fh, indent=2)
            fh.write("\n")
        print("CAST", json.dumps(rep))


if __name__ == "__main__":
    main(sys.argv[1:])
