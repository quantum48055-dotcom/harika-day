"""Set sheet render (P2, loop 16): build a set with Harika (home outfit), Coco and Luna placed for
scale, one view per shot time of day, toon-shaded with Line Art on cast + key props only.

Usage (headless):
  xvfb-run -a python3 sets/render_set.py bedroom            # sets/out/bedroom_sheet.png + bedroom_report.json
  xvfb-run -a python3 sets/render_set.py bedroom --check    # build twice, compare object count + tris (no render)
Views come from sets/<set>.json "views" (falls back to VIEWS below). Functions only, seeded."""
import json
import math
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy  # noqa: E402

from chars import factory, pets  # noqa: E402
from render import toon  # noqa: E402
from sets import bedroom, geo  # noqa: E402
from story import story_io  # noqa: E402

OUT = os.path.join(ROOT, "sets", "out")
BUILDERS = {"bedroom": bedroom.build_bedroom}

# label, time of day, camera location, look-at target, lens (mm). One per bedroom shot beat.
VIEWS = {
    "bedroom": [
        ["s01 dawn wide", "dawn", [1.3, -1.7, 1.6], [-1.2, 1.1, 0.75], 20],
        ["s02 dawn bed", "dawn", [0.1, -0.55, 1.05], [-1.35, 1.25, 0.6], 24],
        ["s03 bright morning", "bright_morning", [1.25, -1.6, 1.35], [-1.0, 0.9, 0.8], 20],
        ["reverse: door, wardrobe, desk", "bright_morning", [-1.7, 1.2, 1.5], [1.2, -0.4, 0.8], 20],
        ["s31 night, lamp on", "blue_night", [0.25, -0.75, 1.15], [-1.4, 1.0, 0.65], 24],
        ["s32 night wide", "blue_night", [1.3, -1.7, 1.6], [-1.2, 1.1, 0.75], 20],
    ]
}

# where the cast stands for scale: name -> (x, y, z, turn_deg, pose)
PLACES = {
    "bedroom": {"harika": (0.55, 0.35, 0.0, 30, None), "coco": (-0.05, 0.85, 0.0, -70, None),
                "luna": (-0.95, 1.38, 0.505, 80, "cat_sit")},
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def mat_factory(style, seg):
    cache, pal = {}, style["palette"]

    def mat_fn(name, hexv):
        key = (name, hexv)
        if key not in cache:
            cache[key] = toon.toon_material(name, hexv or pal[name], style, seg)
        return cache[key]
    return mat_fn


def place(new_objects, loc, turn_deg, name):
    """Parent every root-level object a build made to one empty, then move/turn the empty (body and
    outfit shells move with their armature, face/hair/props are bone-parented)."""
    root = bpy.data.objects.new(f"{name}_place", None)
    bpy.context.scene.collection.objects.link(root)
    for ob in new_objects:
        if ob.parent is None and ob is not root:
            ob.parent = root
    root.location = loc
    root.rotation_euler.z = math.radians(turn_deg)
    return root


def add_cast(set_name, cast_coll, mat_fn, outfit_by_cast):
    reports = {}
    for name, (x, y, z, turn, pose) in PLACES[set_name].items():
        before = set(bpy.data.objects)
        if name in ("coco", "luna"):
            ch = pets.build_pet(name, cast_coll, mat_fn)
            if pose:
                clip = pets.load_clip(pose)
                pets.pose_pet(ch, pets.sample_clip(clip, clip["keys"][-1]["t"]))
        else:
            ch = factory.build_character(name, cast_coll, mat_fn, outfit=outfit_by_cast.get(name))
        new = [o for o in bpy.data.objects if o not in before]
        place(new, (x, y, z), turn, name)
        reports[name] = {"tris": ch["report"].get("tris"), "height_m": ch["report"].get("height_m"),
                         "pose": pose, "at": [x, y, z]}
    return reports


def build(set_name, tod, with_cast=True):
    style = story_io.load("style.json")
    cfg = story_io.config()
    seg = style["color_script"]["segments"][tod]
    scene = reset()
    scene.render.engine = toon.eevee_engine_id() or "CYCLES"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = style["render"]["samples_preview"]
    scene.render.resolution_x, scene.render.resolution_y = style["render"]["preview_res"]
    scene.view_settings.view_transform = style["render"]["view_transform"]
    scene.view_settings.exposure = seg.get("exposure", 0.0)
    set_coll = bpy.data.collections.new("SET")
    cast_coll = bpy.data.collections.new("CAST")
    scene.collection.children.link(set_coll)
    scene.collection.children.link(cast_coll)
    mat_fn = mat_factory(style, seg)
    info = BUILDERS[set_name](set_coll, mat_fn, cfg["seed"], props_coll=cast_coll, tod=tod, seg=seg)
    scene.view_settings.exposure += info.get("exposure_offset", 0.0)
    cast = add_cast(set_name, cast_coll, mat_fn, {"harika": "home"}) if with_cast else {}
    toon.sky_world(scene, seg)
    toon.key_light(scene, scene.collection, seg)
    return scene, set_coll, cast_coll, info, cast


def aim_camera(scene, loc, target, lens):
    cam = bpy.data.objects.new("set_cam", bpy.data.cameras.new("set_cam"))
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    scene.collection.objects.link(cam)
    factory.aim(cam, tuple(loc), tuple(target))
    scene.camera = cam
    return cam


def check(set_name):
    """Seeded build twice (set only): identical object count and tris."""
    out = []
    for _ in range(2):
        scene, set_coll, _cc, info, _c = build(set_name, "dawn", with_cast=False)
        dg = bpy.context.evaluated_depsgraph_get()
        out.append((len(info["objects"]), geo.tri_count(list(scene.objects), dg)))
    return {"runs": out, "identical": out[0] == out[1]}


def sheet(set_name):
    from PIL import Image, ImageDraw
    os.makedirs(OUT, exist_ok=True)
    style = story_io.load("style.json")
    views = VIEWS[set_name]
    by_tod = {}
    for v in views:
        by_tod.setdefault(v[1], []).append(v)
    frames, rep_views, tris_max, info_last, cast_last = {}, [], 0, None, None
    t_render = 0.0
    for tod, vs in by_tod.items():
        scene, set_coll, cast_coll, info, cast = build(set_name, tod)
        dg = bpy.context.evaluated_depsgraph_get()
        tris = geo.tri_count(list(scene.objects), dg)
        tris_max = max(tris_max, tris)
        info_last, cast_last = info, cast
        for label, _tod, loc, target, lens in vs:
            cam = aim_camera(scene, loc, target, lens)
            dist = math.dist(loc, PLACES[set_name]["harika"][:3])
            la = toon.line_art(scene, cast_coll, cam, style, style["render"]["preview_res"][1] / 1080, dist)
            path = os.path.join(OUT, f"_{set_name}_{len(frames)}.png")
            scene.render.filepath = path
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            secs = time.time() - t0
            t_render += secs
            strokes = toon.stroke_count(la, scene.frame_current) if la else 0
            frames[label] = path
            rep_views.append({"label": label, "tod": tod, "cam": loc, "target": target, "lens_mm": lens,
                              "tris": tris, "line_art_strokes": strokes, "render_s": round(secs, 1),
                              "lamp_on": info["lamp_light"] is not None, "sun_patch": info["sun_patch"]})
            bpy.data.objects.remove(la)
            bpy.data.objects.remove(cam)
    w, h = style["render"]["preview_res"]
    cols, lab = 2, 18
    rows = (len(frames) + cols - 1) // cols
    img = Image.new("RGB", (cols * w, rows * (h + lab)), (250, 246, 238))
    dr = ImageDraw.Draw(img)
    for i, (label, path) in enumerate(frames.items()):
        x, y = (i % cols) * w, (i // cols) * (h + lab)
        img.paste(Image.open(path).convert("RGB"), (x, y + lab))
        dr.text((x + 6, y + 3), label, fill=(59, 47, 42))
        os.remove(path)
    png = os.path.join(OUT, f"{set_name}_sheet.png")
    img.save(png)
    rep = {"set": set_name, "sheet": os.path.relpath(png, ROOT), "views": rep_views,
           "tris_max_with_cast": tris_max, "tris_budget": 1500000, "set_objects": len(info_last["objects"]),
           "key_props_line_art": info_last["key_props"], "text_objects": info_last["text_objects"],
           "cast": cast_last, "render_s_total": round(t_render, 1),
           "note": "walls cast no shadows (even toon set); window light painted as a flat sun patch from the key direction"}
    return rep


def main(argv):
    name = argv[0]
    os.makedirs(OUT, exist_ok=True)
    if "--check" in argv:
        rep = check(name)
        print("SETCHECK", json.dumps(rep))
        return rep
    rep = sheet(name)
    rep["determinism"] = check(name) if "--with-check" in argv else None
    with open(os.path.join(OUT, f"{name}_report.json"), "w") as fh:
        json.dump(rep, fh, indent=2)
        fh.write("\n")
    print("SET", json.dumps(rep))
    return rep


if __name__ == "__main__":
    main(sys.argv[1:])
