"""Assemble one shot from story/shots.json + story/style.json + shots/layout.json.
Usage (headless): xvfb-run -a python3 shots/build_shot.py s06 [--save /tmp/s06.blend]
Functions only. Loop 3 supports the street set with riding Harika + trotting Coco (gray proxies);
other sets/cast are added shot by shot in P2/P3."""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy  # noqa: E402

from chars import proxies, rider  # noqa: E402
from render import toon  # noqa: E402
from sets import bedroom, classroom, dance_hall, geo, music_room, school_exterior, street  # noqa: E402
from shots import cameras  # noqa: E402
from story import story_io  # noqa: E402

SET_BUILDERS = {"street": street.build_street, "bedroom": bedroom.build_bedroom,
               "school_exterior": school_exterior.build_school_exterior, "classroom": classroom.build_classroom,
               "dance_hall": dance_hall.build_dance_hall, "music_room": music_room.build_music_room}
# loop 16: sets that take key props (Line Art source), the time of day and its colour segment
SET_KWARGS = {"bedroom"}


def load_layout(shot_id):
    with open(os.path.join(ROOT, "shots", "layout.json")) as fh:
        return json.load(fh)[shot_id]


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def material_factory(style, seg):
    cache = {}

    def mat_fn(name, hex_color):
        key = (name, hex_color)
        if key not in cache:
            cache[key] = toon.toon_material(name, hex_color, style, seg)
        return cache[key]
    return mat_fn


def set_render(scene, style, shot):
    r = style["render"]
    scene.render.engine = toon.eevee_engine_id() or "CYCLES"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = r["samples_preview"]
    scene.render.resolution_x, scene.render.resolution_y = r["preview_res"]
    scene.render.resolution_percentage = 100
    scene.render.fps = r["fps"]
    scene.view_settings.view_transform = r["view_transform"]
    scene.render.film_transparent = False
    scene.frame_start = shot["start_f"]
    scene.frame_end = shot["start_f"] + shot["dur_f"] - 1


def linear_keys(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    # Blender 5.x layered actions: fcurves live in channelbags; older builds expose action.fcurves.
    curves = []
    if hasattr(ad.action, "fcurves") and bpy.app.version < (5, 0, 0):
        curves = list(ad.action.fcurves)
    else:
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves += list(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def stage_riding(shot, lay, cast_coll, mat_fn, palette, fps):
    """Harika rides along +X at constant speed; wheels spin at distance / r; Coco trots on the
    footpath side. Returns (subject_path(frame) -> xyz, info)."""
    f0, f1 = shot["start_f"], shot["start_f"] + shot["dur_f"] - 1
    v = lay["speed_mps"]
    hx, hy, hz = lay["harika_start"]

    def path(f):
        return (hx + v * (f - f0) / fps, hy, hz)

    rider_info = {}
    if lay.get("rider") == "factory":
        # loop 8: the factory Harika rides; the bike is fitted to her (seat, bar, crank)
        b = proxies.bike(cast_coll, mat_fn, palette, seat=tuple(lay["bike_seat"]), bar=tuple(lay["bike_bar"]),
                         crank_len=lay.get("crank_len", 0.12))

        def rmat(name, hex_color):
            return mat_fn(name, hex_color or palette[name])
        _ch, rider_info = rider.build_rider(cast_coll, rmat, b, lay, f0, f1, fps, v, proxies.WHEEL_R)
    else:
        b = proxies.bike(cast_coll, mat_fn, palette)
        h = proxies.harika_riding(cast_coll, mat_fn, palette)
        h["root"].parent = b["root"]
    for f in (f0, f1):
        b["root"].location = path(f)
        b["root"].keyframe_insert("location", frame=f)
        dist = v * (f - f0) / fps
        for w in b["wheels"]:
            w.rotation_euler = (math.pi / 2, dist / proxies.WHEEL_R, 0)
            w.keyframe_insert("rotation_euler", frame=f)
    linear_keys(b["root"])
    for w in b["wheels"]:
        linear_keys(w)
    if rider_info:
        linear_keys(b["crank"])
        rider_info["bike_sync_err_deg"] = rider.bike_sync_error(b, b["wheels"], f0, f1, v, fps, proxies.WHEEL_R,
                                                                lay.get("gear_ratio", 2.0))
    info = {"cast": ["harika", "bike", "helmet", "backpack"], "wheel_r": proxies.WHEEL_R,
            "wheel_parts": {"tyre": "torus ring", "hub": True, "spokes": len(b["spokes"]),
                            "spokes_line_art_usage": sorted({getattr(getattr(s, "lineart", None), "usage", "n/a")
                                                             for s in b["spokes"]})}}
    if rider_info:
        info["rider"] = rider_info
    if "coco" in shot["cast"] and lay.get("coco") == "factory":
        # loop 13: factory Coco (chars/pets.py) with a planted-foot flying trot
        from chars import pets

        def cmat(name, hex_color):
            return mat_fn(name, hex_color or palette[name])
        ch = pets.build_pet("coco", cast_coll, cmat)
        root = bpy.data.objects.new("coco_root", None)
        cast_coll.objects.link(root)
        ox, oy, oz = lay["coco_offset"]
        for f in (f0, f1):
            px, py, pz = path(f)
            root.location = (px + ox, py + oy, pz + oz)
            root.keyframe_insert("location", frame=f)
        linear_keys(root)
        ch["rig"].parent = root
        ch["rig"].rotation_euler = (0.0, 0.0, math.pi / 2)   # rig forward -Y -> shot +X
        ch["report"]["trot"] = pets.key_trot(ch, f0, f1, fps, v, lay["coco_trot_hz"], step=1)
        ch["report"]["foot_slide_cm"] = pets.foot_slide_cm(ch, f0, f1, bpy.context.scene)
        info["cast"].append("coco")
        info["coco"] = {"source": "factory", "trot": ch["report"]["trot"],
                        "foot_slide_cm": ch["report"]["foot_slide_cm"], "tris": ch["report"]["tris"],
                        "foot_slide_detail": ch["report"].get("foot_slide_detail")}
        info["foot_slide_cm"] = ch["report"]["foot_slide_cm"]
        info["coco_y_range"] = [path(f0)[1] + oy - 0.35, path(f0)[1] + oy + 0.35]
    elif "coco" in shot["cast"]:
        c = proxies.coco(cast_coll, mat_fn)
        ox, oy, oz = lay["coco_offset"]
        hz_trot = lay["coco_trot_hz"]
        for f in range(f0, f1 + 1, 2):
            t = (f - f0) / fps
            px, py, pz = path(f)
            phase = 2 * math.pi * hz_trot * t
            c["root"].location = (px + ox, py + oy, pz + oz + 0.025 * abs(math.sin(phase)))
            c["root"].keyframe_insert("location", frame=f)
            for i, leg in enumerate(c["legs"]):
                sign = 1 if i in (0, 3) else -1          # diagonal pairs move together (trot)
                leg.rotation_euler = (0, sign * 0.45 * math.sin(phase), 0)
                leg.keyframe_insert("rotation_euler", frame=f)
            c["tail"].rotation_euler = (0, 0, 0.5 * math.sin(phase * 1.5))
            c["tail"].keyframe_insert("rotation_euler", frame=f)
        info["cast"].append("coco")
        info["coco_y_range"] = [py + oy - 0.35, py + oy + 0.35]
    return path, info


def stage_corner(shot, lay, cast_coll, mat_fn, palette, fps):
    """Loop 26 (s07): Harika rides on, slower than in s06, past the corner of their garden fence; Coco
    trots beside her on the footpath, stops at the corner and sits as practiced (motion/clips/dog_sit.json),
    then holds the sit with the clip's tail sway. Static camera. Returns (subject_path, info)."""
    from chars import pets
    path, info = stage_riding(dict(shot, cast=[c for c in shot["cast"] if c != "coco"]), lay, cast_coll,
                              mat_fn, palette, fps)
    f0, f1 = shot["start_f"], shot["start_f"] + shot["dur_f"] - 1
    v, hz = lay["speed_mps"], lay["coco_trot_hz"]
    f_stop = f0 + int(round(lay["coco_stop_s"] * fps))

    def cmat(name, hex_color):
        return mat_fn(name, hex_color or palette[name])
    ch = pets.build_pet("coco", cast_coll, cmat)
    root = bpy.data.objects.new("coco_root", None)
    cast_coll.objects.link(root)
    ox, oy, oz = lay["coco_offset"]
    for f in (f0, f_stop, f1):
        px, py, pz = path(min(f, f_stop))
        root.location = (px + ox, py + oy, pz + oz)
        root.keyframe_insert("location", frame=f)
    linear_keys(root)
    ch["rig"].parent = root
    ch["rig"].rotation_euler = (0.0, 0.0, math.pi / 2)   # rig forward -Y -> shot +X
    bpy.context.view_layer.update()
    ch["_base"] = ch["rig"].matrix_basis.copy()          # the sit pitches about this stand basis
    trot = pets.key_trot(ch, f0, f_stop, fps, v, hz, step=1)
    ch["report"]["trot"] = trot
    slide = pets.foot_slide_cm(ch, f0, f_stop, bpy.context.scene)
    f_sit = f_stop + lay.get("coco_settle_f", 3)
    sit = pets.key_clip(ch, pets.load_clip("dog_sit"), f_sit, fps, step=2, dur=(f1 - f_sit) / fps)
    info["cast"].append("coco")
    info["coco"] = {"source": "factory", "trot": trot, "foot_slide_cm": slide, "stop_frame": f_stop,
                    "sit_from_frame": f_sit, "sit": sit, "tris": ch["report"]["tris"],
                    "foot_slide_detail": ch["report"].get("foot_slide_detail")}
    info["foot_slide_cm"] = slide
    info["staging"] = "corner: ride on + Coco trot, stop, sit"
    return path, info


STAGERS = {"riding": stage_riding, "corner": stage_corner}


def build(shot_id, save=None):
    shot = story_io.shot_by_id(shot_id)
    style = story_io.load("style.json")
    cfg = story_io.config()
    lay = load_layout(shot_id)
    seg = style["color_script"]["segments"][shot["tod"]]
    scene = reset_scene()
    set_render(scene, style, shot)
    set_coll = bpy.data.collections.new("SET")
    cast_coll = bpy.data.collections.new("CAST")  # characters + key props: Line Art source
    scene.collection.children.link(set_coll)
    scene.collection.children.link(cast_coll)
    mat_fn = material_factory(style, seg)
    if shot["set"] not in SET_BUILDERS:
        raise RuntimeError(f"set '{shot['set']}' has no builder yet")
    kw = {"props_coll": cast_coll, "tod": shot["tod"], "seg": seg} if shot["set"] in SET_KWARGS else {}
    set_info = SET_BUILDERS[shot["set"]](set_coll, mat_fn, cfg["seed"], **kw)
    if set_info.get("exposure_offset"):
        scene.view_settings.exposure += set_info["exposure_offset"]
    stager = STAGERS[lay.get("staging", "riding")]
    path, info = stager(shot, lay, cast_coll, mat_fn, style["palette"], style["render"]["fps"])
    cam = cameras.make_camera(scene.collection, shot["camera"])
    if shot["camera"]["move"].startswith("tracking"):
        cameras.key_track(cam, path, lay["camera_offset"], lay["camera_look"],
                          (scene.frame_start, scene.frame_end))
        linear_keys(cam)
    elif "camera_eye" in lay:   # loop 26: static camera placed by the layout
        cameras.aim(cam, tuple(lay["camera_eye"]), tuple(lay["camera_target"]))
    scene.camera = cam
    toon.sky_world(scene, seg)
    toon.key_light(scene, scene.collection, seg)
    subject_dist = math.sqrt(sum(c * c for c in lay.get("camera_offset", (0.0, -5.0, 0.0))))
    la = toon.line_art(scene, cast_coll, cam, style, style["render"]["preview_res"][1] / 1080,
                       subject_dist)
    la_strokes = 0
    if la is not None:
        mid = (scene.frame_start + scene.frame_end) // 2
        la_strokes = toon.stroke_count(la, mid)
        scene.frame_set(scene.frame_start)
        if la_strokes <= 0:
            raise RuntimeError("Line Art produced no strokes")
    dg = bpy.context.evaluated_depsgraph_get()
    tris = geo.tri_count(list(scene.objects), dg)
    report = {"shot": shot_id, "set": shot["set"], "cast_resolved": story_io.resolve_cast(shot["cast"]), "tod": shot["tod"], "frames": [scene.frame_start, scene.frame_end],
              "lens_mm": cam.data.lens, "tris": tris, "line_art": la is not None,
              "line_art_source": cast_coll.name if la else None,
              "line_art_strokes": la_strokes,
              "line_art_radius_m": round(la.modifiers["line_art"].radius, 4) if la else None,
              "cast_objects": len(cast_coll.all_objects), "set_objects": len(set_info["objects"]), **info}
    print("BUILD", json.dumps(report))
    out_dir = os.path.join(ROOT, "state", "previews", "latest")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, f"{shot_id}_build.json"), "w") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=save)
    return report


if __name__ == "__main__":
    args = sys.argv[1:]
    out = args[args.index("--save") + 1] if "--save" in args else None
    build(args[0], out)
