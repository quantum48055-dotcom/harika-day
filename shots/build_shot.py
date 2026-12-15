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


def wheel_parts(b):
    """Wheel build facts for the report (run_eval checks spokes/hub exist and are not inked)."""
    return {"tyre": "torus ring", "hub": True, "spokes": len(b["spokes"]),
            "spokes_line_art_usage": sorted({getattr(getattr(s, "lineart", None), "usage", "n/a")
                                             for s in b["spokes"]})}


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
            "wheel_parts": wheel_parts(b)}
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


def find_gate(near_x, side=1):
    """Loop 27: the street set's painted gate (wall line, `side` of the road) nearest near_x."""
    gates = [o for o in bpy.context.scene.objects if o.name.startswith("gate") and o.location.y * side > 0]
    if not gates:
        raise RuntimeError("street set built no gates")
    return min(gates, key=lambda o: abs(o.location.x - near_x))


def open_gate(gate, deg, coll, side=1, pickets=7):
    """Loop 28: the shot's garden gate as a slatted picket gate (two rails + pickets, same paint) swung open
    into the garden about the hinge at its -X end (Coco came out through it): the gap and the garden show
    through and beside it, so it reads as an open gate rather than a door. The street set's flat panel is
    hidden from the render. `coll` is CAST, so the gate gets Line Art as the shot's key prop.
    Returns the hinge and open angle for the report."""
    gw, gh = gate.dimensions.x, gate.dimensions.z
    cx, cy = gate.location.x, gate.location.y
    hx = cx - gw / 2
    mat = gate.active_material
    gate.hide_render = True
    gate.hide_viewport = True
    hinge = bpy.data.objects.new("garden_gate_hinge", None)
    coll.objects.link(hinge)
    hinge.location = (hx, cy, 0.0)
    parts = [geo.box("garden_gate_rail", (gw, 0.045, 0.07), (gw / 2, 0.0, z), mat, coll)
             for z in (0.18, gh - 0.12)]
    pw = 0.075
    for i in range(pickets):
        x = pw / 2 + 0.02 + i * (gw - pw - 0.04) / (pickets - 1)
        parts.append(geo.box("garden_gate_picket", (pw, 0.035, gh - 0.04), (x, 0.0, (gh - 0.04) / 2 + 0.02),
                             mat, coll))
    for ob in parts:
        ob.parent = hinge
    a = math.radians(deg) * side
    hinge.rotation_mode = "XYZ"
    hinge.rotation_euler = (0.0, 0.0, a)
    gate.rotation_euler = (0.0, 0.0, a)        # kept in step for gate_face_deg
    gate.location = (hx + gw / 2 * math.cos(a), cy + gw / 2 * math.sin(a), gate.location.z)
    return {"hinge_x": round(hx, 3), "open_deg": deg, "width_m": round(gw, 3), "style": "picket",
            "pickets": pickets, "parts": len(parts)}


def gate_face_deg(gate, cam_eye):
    """Angle (deg) between the gate panel's face normal and the line to the camera: 0 = face-on,
    90 = edge-on."""
    a = gate.rotation_euler[2]
    nx, ny = -math.sin(a), math.cos(a)
    dx, dy = cam_eye[0] - gate.location.x, cam_eye[1] - gate.location.y
    d = math.hypot(dx, dy) or 1.0
    return round(math.degrees(math.acos(min(1.0, abs(nx * dx + ny * dy) / d))), 1)


def key_mouth(ch, f0, fps, line_t0, line_dur, smile_from):
    """Loop 27 temp mouth: open/close syllables over the line (about 4 per second), then a smile.
    Proper lip sync from the narration audio comes in P5."""
    face = ch.get("face") or {}
    mouth = face.get("_handles", {}).get("mouth")
    if mouth is None:
        return None
    kbs = mouth.data.shape_keys.key_blocks
    seq = ("E", "U", "A", "E", "O", "A", "U", "O")
    fa, fb = f0 + int(round(line_t0 * fps)), f0 + int(round((line_t0 + line_dur) * fps))
    keys = 0
    for i, f in enumerate(range(fa, fb + 1, 3)):
        for kb in kbs[1:]:
            on = kb.name == seq[(i // 2) % len(seq)] and i % 2 == 0
            kb.value = 0.8 if on else (0.35 if kb.name == "smile" else 0.0)
            kb.keyframe_insert("value", frame=f)
        keys += 1
    fs = f0 + int(round(smile_from * fps))
    for f in (max(fs, fb + 2),):
        for kb in kbs[1:]:
            kb.value = 0.9 if kb.name == "smile" else 0.0
            kb.keyframe_insert("value", frame=f)
    return {"mouth_keys": keys, "line_frames": [fa, fb], "smile_from": max(fs, fb + 2)}


def stage_goodbye(shot, lay, cast_coll, mat_fn, palette, fps):
    """Loop 27 (s07): Harika rides on, brakes and stops beside their garden gate, puts her left foot down
    (the bike leans a little toward the kerb), sits up, looks at Coco and waves during h090, then puts the
    hand back on the grip. Coco trots beside her, stops in front of the gate, turns side-on to face her,
    sits as practiced (dog_sit) and wags. Wheel = distance / r and crank = wheel / 2 through the braking.
    Returns (subject_path, info)."""
    from chars import pets
    f0, f1 = shot["start_f"], shot["start_f"] + shot["dur_f"] - 1
    v = lay["speed_mps"]
    f_brake, f_halt = f0 + int(round(lay["brake_s"] * fps)), f0 + int(round(lay["halt_s"] * fps))
    dist = rider.braking_dist_fn(v, fps, f0, f_brake, f_halt)
    gate = find_gate(lay["stop_near_x"])
    gate_x = gate.location.x
    x_halt = gate_x - lay.get("harika_behind_gate_m", 0.3)
    hx0 = x_halt - dist(f_halt)
    _hx, hy, hz = lay["harika_start"]

    def path(f):
        return (hx0 + dist(min(f, f_halt)), hy, hz)
    b = proxies.bike(cast_coll, mat_fn, palette, seat=tuple(lay["bike_seat"]), bar=tuple(lay["bike_bar"]),
                     crank_len=lay.get("crank_len", 0.12))

    def rmat(name, hex_color):
        return mat_fn(name, hex_color or palette[name])
    from chars import factory
    ch = factory.build_character("harika", cast_coll, rmat, lay.get("rider_outfit", "school"),
                                 lay.get("rider_helmet", True))
    pack = rider.add_backpack(ch, rmat("backpack", None), cast_coll)
    to_arm = rider.seat_rider(ch, b, lay)
    upper, hand_miss, lean_used = rider.pose_upper(ch, to_arm, b, lay)
    rider._key(upper, f0)
    gear = lay.get("gear_ratio", 2.0)
    for f in range(f0, f1 + 1):
        b["root"].location = path(f)
        b["root"].keyframe_insert("location", frame=f)
        for w in b["wheels"]:
            w.rotation_euler = (math.pi / 2, dist(min(f, f_halt)) / proxies.WHEEL_R, 0)
            w.keyframe_insert("rotation_euler", frame=f)
    legs = rider.pedal_legs(ch, to_arm, b, f0, f_halt, fps, v, proxies.WHEEL_R, gear, step=1, dist_fn=dist)
    linear_keys(b["crank"])
    crank_halt = dist(f_halt) / proxies.WHEEL_R / gear
    scene = bpy.context.scene
    stop = rider.stop_and_wave(ch, to_arm, b, lay, f_halt, f1, fps, crank_halt, scene)
    linear_keys(b["root"])
    for w in b["wheels"]:
        linear_keys(w)
    sync = rider.bike_sync_error(b, b["wheels"], f0, f1, v, fps, proxies.WHEEL_R, gear, samples=15,
                                 dist_fn=lambda f: dist(min(f, f_halt)))
    mouth = key_mouth(ch, f0, fps, lay.get("line_t0", 2.0), lay.get("line_dur", 2.1), lay.get("smile_from", 4.2))
    rep = ch["report"]
    rider_info = {"rider": "factory", "outfit": rep.get("outfit", {}).get("outfit"),
                  "helmet_on": bool(rep.get("helmet")), "backpack": pack.name, "hand_to_grip_cm": hand_miss,
                  "rider_lean_deg": lean_used, **legs, "bike_sync_err_deg": sync,
                  "sync_model": "wheel = braking distance / r; crank = wheel / 2", "stop": stop, "mouth": mouth,
                  "necklines": rep.get("outfit", {}).get("necklines")}
    info = {"cast": ["harika", "bike", "helmet", "backpack"], "wheel_r": proxies.WHEEL_R, "rider": rider_info,
            "gate": {"name": gate.name, "x": round(gate_x, 3), "y": round(gate.location.y, 3)},
            "harika_halt_x": round(x_halt, 3)}
    # Coco: trot beside her to the gate, stand, turn side-on to face her, sit, wag
    cc = pets.build_pet("coco", cast_coll, rmat)
    croot = bpy.data.objects.new("coco_root", None)
    cast_coll.objects.link(croot)
    ox, oy, oz = lay["coco_offset"]
    cx0 = hx0 + ox
    gate_info = open_gate(gate, lay.get("gate_open_deg", 0.0), cast_coll) if lay.get("gate_open_deg") else None
    cstop_x = gate_x + lay.get("coco_stop_past_gate_m", 0.0)
    f_cstop = f0 + int(round((cstop_x - cx0) / v * fps))
    croot.rotation_mode = "XYZ"
    for f, x in ((f0, cx0), (f_cstop, cstop_x), (f1, cstop_x)):
        croot.location = (x, hy + oy, hz + oz)
        croot.keyframe_insert("location", frame=f)
    croot.rotation_euler = (0.0, 0.0, 0.0)
    croot.keyframe_insert("rotation_euler", frame=f0)
    linear_keys(croot)          # linear before the trot is keyed and its paw slide measured
    cc["rig"].parent = croot
    cc["rig"].rotation_euler = (0.0, 0.0, math.pi / 2)
    bpy.context.view_layer.update()
    cc["_base"] = cc["rig"].matrix_basis.copy()
    trot = pets.key_trot(cc, f0, f_cstop, fps, (cstop_x - cx0) / ((f_cstop - f0) / fps), lay["coco_trot_hz"], step=1)
    cc["report"]["trot"] = trot
    slide = pets.foot_slide_cm(cc, f0, f_cstop, scene)
    clip = dict(pets.load_clip("dog_sit"))
    stand = pets.sample_clip(clip, 0.0)
    stand_keys, _m = pets.pose_pet(cc, stand, 0.0, None)
    f_t0 = f_cstop + 2
    rider._key(stand_keys, f_t0)
    cc["rig"].keyframe_insert("location", frame=f_t0)
    cc["rig"].rotation_mode = "XYZ"
    cc["rig"].keyframe_insert("rotation_euler", frame=f_t0)
    croot.keyframe_insert("rotation_euler", frame=f_t0)
    f_t1, turn = pets.key_step_turn(cc, croot, f_t0, 0.0, -math.pi / 2, stand, scene,
                                    steps=lay.get("coco_turn_steps", 4), stage_f=lay.get("coco_turn_stage_f", 4))
    croot.rotation_euler = (0.0, 0.0, -math.pi / 2)    # (frame_set inside the turn moved it back to f0)
    croot.keyframe_insert("rotation_euler", frame=f1)
    linear_keys(croot)
    if lay.get("coco_wag"):
        clip["sway"] = lay["coco_wag"]
    if lay.get("coco_tail_lift_deg"):      # loop 28: tail raised off the ground so the wag reads
        lift = lay["coco_tail_lift_deg"]
        clip["keys"] = [dict(k, tail_elev_deg=[e + lift * (k["t"] > 0) for e in k["tail_elev_deg"]])
                        for k in clip["keys"]]
    f_sit = f_t1 + lay.get("coco_settle_f", 3)
    sit = pets.key_clip(cc, clip, f_sit, fps, step=2, dur=(f1 - f_sit) / fps)
    f_settled = f_sit + int(round(clip["keys"][-1]["t"] * fps))
    sit_drift = pets.paw_drift_cm(cc, f_settled, f1, scene)
    scene.frame_set(f_cstop)
    gap = round(croot.matrix_world.translation.x - gate_x, 3)
    scene.frame_set(f0)
    info["cast"].append("coco")
    info["coco"] = {"source": "factory", "trot": trot, "foot_slide_cm": slide, "stop_frame": f_cstop,
                    "stop_gap_to_gate_x_m": gap, "stop_gap_note": "measured: Coco root x at stop - gate centre x "
                    "(she stops just past the open gate so the opening shows)", "turn": turn,
                    "sit_from_frame": f_sit, "sit": sit, "sit_settled_frame": f_settled,
                    "sit_hold_paw_drift_cm": sit_drift, "wag": clip.get("sway"),
                    "tail_lift_deg": lay.get("coco_tail_lift_deg", 0), "tris": cc["report"]["tris"]}
    info["wheel_parts"] = wheel_parts(b)
    if gate_info:
        info["gate"].update(gate_info)
    info["foot_slide_cm"] = max(slide or 0.0, stop["planted_foot_slide_cm"], turn["planted_paw_slide_cm"],
                                sit_drift)
    info["staging"] = "goodbye: ride on, brake, foot down, wave; Coco trot, stop at gate, turn side-on, sit, wag"
    if "camera_rel" in lay:
        ce, ct = lay["camera_rel"]["eye"], lay["camera_rel"]["target"]
        lay["camera_eye"] = [x_halt + ce[0], ce[1], ce[2]]
        lay["camera_target"] = [x_halt + ct[0], ct[1], ct[2]]
    if "camera_eye" in lay:
        info["gate"]["face_to_camera_deg"] = gate_face_deg(gate, lay["camera_eye"])
    return path, info


def find_house(x, side=1):
    """Loop 29: the street set's house behind the wall at x (`side` of the road)."""
    hs = [o for o in bpy.context.scene.objects if o.name.startswith("house") and o.location.y * side > 0]
    return min(hs, key=lambda o: abs(o.location.x - x))


def clear_view(eye, targets, coll_names=("trunk", "canopy"), pad=0.3, spots=(), spot_names=("pot", "flowers"),
               spot_r=0.75):
    """Loop 29: hide set trees whose trunk or canopy blocks the camera's line to any target point, and pots
    standing on a cast spot (xy)."""
    from mathutils import Vector
    hidden = []
    e = Vector(eye)
    for ob in bpy.context.scene.objects:
        if ob.name.startswith(spot_names) and any((Vector(ob.location[:2]) - Vector(p)).length < spot_r
                                                   for p in spots):
            ob.hide_render = ob.hide_viewport = True
            hidden.append(ob.name)
            continue
        if not ob.name.startswith(coll_names):
            continue
        r = max(ob.dimensions.x, ob.dimensions.y) / 2 + pad
        c = ob.matrix_world.translation
        for t in targets:
            d = Vector(t) - e
            u = max(0.0, min(1.0, (c - e).dot(d) / d.length_squared))
            p = e + d * u
            if (Vector((p.x, p.y)) - Vector((c.x, c.y))).length < r and p.z < c.z + ob.dimensions.z / 2:
                ob.hide_render = ob.hide_viewport = True
                hidden.append(ob.name)
                break
    # a tree goes as a whole: hide the trunk under a hidden canopy and the canopy over a hidden trunk
    gone = [bpy.data.objects[n] for n in hidden if n.startswith(coll_names)]
    for ob in bpy.context.scene.objects:
        if ob.name.startswith(coll_names) and ob.name not in hidden and any(
                (Vector(ob.location[:2]) - Vector(g.location[:2])).length < 0.05 for g in gone):
            ob.hide_render = ob.hide_viewport = True
            hidden.append(ob.name)
    return hidden


def doorway_with_parent(house, door_x, mat_fn, coll, fps, f0, wave_t, wave_hz, swing_deg):
    """Loop 29: a lit doorway on the house front and a parent seen only as a dark silhouette in it, waving
    (one arm on a pivot swinging in the door plane). No face, no detail. Lives in SET (not inked)."""
    front_y = house.location.y - house.dimensions.y / 2
    dw, dh = 1.0, 2.05
    lit = mat_fn("door_light", "#F6DFAE")
    frame = mat_fn("door_frame", "#E9E2D2")
    dark = mat_fn("parent_silhouette", "#3B3446")
    parts = [geo.box("door_frame", (dw + 0.16, 0.05, dh + 0.08), (door_x, front_y - 0.02, (dh + 0.08) / 2), frame, coll),
             geo.box("door_light", (dw, 0.05, dh), (door_x, front_y - 0.045, dh / 2), lit, coll)]
    y = front_y - 0.16
    sil = [geo.cylinder("parent_body", 0.17, 0.95, (door_x, y, 0.95), dark, coll, radius2=0.2, segments=12),
           geo.cylinder("parent_legs", 0.15, 0.5, (door_x, y, 0.25), dark, coll, segments=12),
           geo.sphere("parent_head", 0.12, (door_x, y, 1.6), dark, coll, seg=12, rings=8),
           geo.limb("parent_arm_down", (door_x - 0.2, y, 1.38), (door_x - 0.24, y, 0.78), 0.05, dark, coll)]
    piv = bpy.data.objects.new("parent_wave_pivot", None)
    coll.objects.link(piv)
    piv.location = (door_x + 0.2, y, 1.38)
    arm = geo.limb("parent_arm_wave", (0.0, 0.0, 0.0), (0.0, 0.0, 0.55), 0.05, dark, coll)
    arm.parent = piv
    hand = geo.sphere("parent_hand", 0.07, (0.0, 0.0, 0.58), dark, coll, seg=10, rings=6)
    hand.parent = piv
    for ob in sil + [arm, hand]:
        if hasattr(ob, "visible_shadow"):
            ob.visible_shadow = False
    piv.rotation_mode = "XYZ"
    ta, tb = wave_t
    angles = []
    for f in range(f0, f0 + int(round(tb * fps)) + 12, 2):
        t = (f - f0) / fps
        if t < ta:
            a = 160.0                                     # arm down along the side (pointing down-out)
        elif t < ta + 0.3:
            a = 160.0 + (25.0 - 160.0) * (t - ta) / 0.3   # raise
        elif t <= tb:
            a = 25.0 + swing_deg * math.sin(2 * math.pi * wave_hz * (t - ta - 0.3))
            angles.append(a)
        else:
            a = 25.0 + (160.0 - 25.0) * min(1.0, (t - tb) / 0.4)
        piv.rotation_euler = (0.0, math.radians(a), 0.0)   # about Y: in the door (X-Z) plane
        piv.keyframe_insert("rotation_euler", frame=f)
    cycles = sum(1 for i in range(1, len(angles) - 1) if angles[i] > angles[i - 1] and angles[i] >= angles[i + 1])
    return {"door_x": round(door_x, 3), "door_front_y": round(front_y, 3), "silhouette_parts": len(sil) + 2,
            "detail": "silhouette only: no face, no features", "wave_s": list(wave_t), "wave_cycles": cycles,
            "wave_swing_deg": swing_deg}


def _head_pose(pose, yaw_n, yaw_h, pitch_h=0.0, yaw_c=0.0):
    """Chest twist, neck/head yaw (+ = her left) and head pitch (+ = look down), absolute from rest (loop 29).
    The yaws are cumulative angles from rest (chest <= neck <= head)."""
    from mathutils import Matrix
    for bn, yaw, pitch in (("chest", yaw_c, 0.0), ("neck", yaw_n, pitch_h * 0.4), ("head", yaw_h, pitch_h),
                           ("head_top", yaw_h, pitch_h)):
        if bn in pose:
            pb = pose[bn]
            r = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(pitch), 3, "X")
            pb.matrix = Matrix.Translation(pb.head.copy()) @ (r @ pb.bone.matrix_local.to_3x3()).to_4x4()
            bpy.context.view_layer.update()
    return [pose[b] for b in ("chest", "neck", "head", "head_top") if b in pose]


def _wave(pose, s, t, hz, swing_deg, yaw_deg=0.0):
    """Loop 29: rider._wave_arm for either side, turned by yaw_deg about the vertical (follows a chest twist):
    upper arm up and out, forearm swinging side to side. Returns (keyed bones, forearm angle)."""
    from mathutils import Matrix, Vector
    sg = 1.0 if s == "L" else -1.0
    rz = Matrix.Rotation(math.radians(yaw_deg), 3, "Z")
    sh, fa, hd = pose[f"elbow_{s}"], pose[f"wrist_{s}"], pose[f"hand_{s}"]
    root = sh.head.copy()
    u = rz @ Vector((0.75 * sg, -0.3, 0.45)).normalized()
    rider._aim(sh, root, u)
    a = math.radians(12.0 + swing_deg * math.sin(2.0 * math.pi * hz * t))
    d = rz @ Vector((math.sin(a) * sg, -0.2, math.cos(a))).normalized()
    rider._aim(fa, fa.head.copy(), d)
    rider._aim(hd, hd.head.copy(), d)
    return [sh, fa, hd], math.degrees(a)


def _reach(pose, s, target, pole, hand_dir=None):
    """Two-bone arm to an armature-space wrist target (loop 29). Returns (keyed bones, miss m)."""
    from mathutils import Vector
    up, fo, hd = pose[f"elbow_{s}"], pose[f"wrist_{s}"], pose[f"hand_{s}"]
    root = up.head.copy()
    elbow, _ok = rider._two_bone(root, target, up.bone.length, fo.bone.length, Vector(pole))
    rider._aim(up, root, elbow - root)
    rider._aim(fo, fo.head.copy(), target - fo.head)
    rider._aim(hd, fo.tail.copy(), Vector(hand_dir) if hand_dir else target - fo.head)
    return [up, fo, hd], (fo.tail - target).length


def _arms_down(arm):
    from chars import poses
    poses.pose_arms(arm, poses.load_poses()["arms_down"]["arms"])
    p = arm.pose.bones
    return [p[f"{b}_{s}"] for s in ("L", "R") for b in ("elbow", "wrist", "hand")]


def _settle(new_objects, root, cast_names, name, shadow_coll, seg, radius):
    """Settle a placed character onto the surface under it and lay a contact shadow (render_set, loop 26)."""
    from sets import render_set
    gap0, sz, cxy = render_set.surface_contact(new_objects, cast_names)
    if gap0 is not None and abs(gap0) > 0.2:
        root.location.z -= gap0 / 100.0
        bpy.context.view_layer.update()
    gap1, sz, cxy = render_set.surface_contact(new_objects, cast_names)
    if sz is not None:
        render_set.contact_shadow(name, cxy, sz, radius, shadow_coll, seg)
    return {"contact_before_settle_cm": gap0, "floor_contact_cm": gap1,
            "surface_z": None if sz is None else round(sz, 4), "contact_shadow_r": radius if sz is not None else None}


def _drift_cm(points_fn, f0, f1, scene, step=4):
    from mathutils import Vector
    first, worst = None, 0.0
    for f in range(f0, f1 + 1, step):
        scene.frame_set(f)
        pts = points_fn()
        first = first or [p.copy() for p in pts]
        worst = max([worst] + [Vector((p.x - a.x, p.y - a.y)).length * 100 for p, a in zip(pts, first)])
    return round(worst, 2)


def stage_helmet(shot, lay, cast_coll, mat_fn, palette, fps):
    """Loop 29 (s05): inside the open front gate of their garden (the gate s07 uses) Harika stands beside her
    bike, parked on its kickstand pointing out through the gate. She looks down and buckles her helmet with
    both hands at the chin (the buckle pops on the click, inside h060 "Helmet on!"), checks the strap with
    her right hand while the left drops, looks up and says the line, then turns her head to the house where a
    parent, seen only as a dark silhouette in the lit doorway, is already waving, and waves back with her
    left hand (the door side). She turns back and smiles. Coco stands beside the bike and wags, tail up.
    Returns (subject_path, info)."""
    from mathutils import Matrix, Vector
    from chars import factory, pets
    scene = bpy.context.scene
    f0, f1 = shot["start_f"], shot["start_f"] + shot["dur_f"] - 1

    def F(t):
        return f0 + int(round(t * fps))
    gate = find_gate(lay["stop_near_x"])
    gcx, gwy = gate.location.x, gate.location.y
    gate_info = open_gate(gate, lay.get("gate_open_deg", 70.0), cast_coll)
    house = find_house(gcx)
    hx0, hx1 = house.location.x - house.dimensions.x / 2, house.location.x + house.dimensions.x / 2
    door_x = min(max(gcx + lay["door_dx"], hx0 + 0.8), hx1 - 0.8)
    set_coll = bpy.data.collections.get("SET")
    seg = lay["_seg"]
    tl = lay["timing_s"]
    door = doorway_with_parent(house, door_x, mat_fn, set_coll, fps, f0, tl["parent_wave"],
                               lay.get("parent_wave_hz", 1.4), lay.get("parent_wave_deg", 30.0))
    from sets import render_set

    def ground_at(rel):
        gz = render_set.surface_z_below(gcx + rel[0], gwy + rel[1], 2.0, set())
        return gz if gz is not None else -0.055
    ground_z = ground_at(lay["harika_at"])
    ce, ct = lay["camera_rel"]["eye"], lay["camera_rel"]["target"]
    lay["camera_eye"] = [gcx + ce[0], gwy + ce[1], ce[2]]
    lay["camera_target"] = [gcx + ct[0], gwy + ct[1], ct[2]]
    cam_xy = Vector((lay["camera_eye"][0], lay["camera_eye"][1]))

    def rmat(name, hex_color):
        return mat_fn(name, hex_color or palette[name])
    # bike, parked on its kickstand (yaw from the layout: 0 = pointing +X, down the street like s06)
    b = proxies.bike(cast_coll, mat_fn, palette, seat=tuple(lay["bike_seat"]), bar=tuple(lay["bike_bar"]),
                     crank_len=lay.get("crank_len", 0.12))
    bx, by = gcx + lay["bike_at"][0], gwy + lay["bike_at"][1]
    lean = math.radians(lay.get("bike_lean_deg", 4.0))
    sy = 0.13
    stand = geo.limb("kickstand", (-0.06, 0.03, 0.27), (-0.1, sy, sy * math.tan(lean)), 0.012,
                     mat_fn("bike_metal", "#E6E4DE"), cast_coll)
    stand.parent = b["root"]
    b["root"].location = (bx, by, ground_at(lay["bike_at"]))
    b["root"].rotation_mode = "XYZ"
    b["root"].rotation_euler = (-lean, 0.0, math.radians(lay.get("bike_yaw_deg", -90.0)))
    # Harika, standing, facing the camera (turned a little toward the door)
    before = set(bpy.data.objects)
    ch = factory.build_character("harika", cast_coll, rmat, lay.get("outfit", "school"), True)
    pack = rider.add_backpack(ch, rmat("backpack", None), cast_coll)
    new = [o for o in bpy.data.objects if o not in before]
    hroot = bpy.data.objects.new("harika_place", None)
    cast_coll.objects.link(hroot)
    for ob in new:
        if ob.parent is None:
            ob.parent = hroot
    hpos = Vector((gcx + lay["harika_at"][0], gwy + lay["harika_at"][1]))
    to_cam = (cam_xy - hpos).normalized()
    face_yaw = math.atan2(to_cam.x, -to_cam.y) + math.radians(lay.get("harika_turn_to_door_deg", 0.0))
    hroot.location = (hpos.x, hpos.y, ground_z)
    hroot.rotation_euler = (0.0, 0.0, face_yaw)
    bpy.context.view_layer.update()
    arm = ch["rig"]
    pose = arm.pose.bones
    for p in pose:
        p.rotation_mode = "QUATERNION"
    cast_names = {o.name for o in cast_coll.all_objects}
    h_contact = _settle(new, hroot, cast_names, "harika", set_coll, seg, 0.3)
    # chin buckle (armature space, head at rest)
    inv = arm.matrix_world.inverted()
    bk = bpy.data.objects.get("harika_helmet_buckle")
    buckle = inv @ bk.matrix_world.translation if bk else pose["head"].head + Vector((0.0, -0.07, -0.02))
    # door direction in her rest space -> head yaw to look at it
    dvec = inv.to_3x3() @ Vector((door_x - hpos.x, house.location.y - house.dimensions.y / 2 - hpos.y, 0.0))
    look_yaw = math.degrees(math.atan2(dvec.x, -dvec.y))     # + = her left
    pitch_dn = lay.get("buckle_look_down_deg", 14.0)
    sp = lay.get("buckle_apart_m", 0.05)
    fwd, dn = lay.get("buckle_fwd_m", 0.05), lay.get("buckle_down_m", 0.035)
    misses = {}

    def hands_at_chin(apart):
        k, m = [], []
        for s, sg in (("L", 1.0), ("R", -1.0)):
            kb, mi = _reach(pose, s, buckle + Vector((sg * apart, -fwd, -dn)), (sg * 1.0, 0.3, -0.7),
                            (-sg * 0.35, -0.25, 1.0))
            k += kb
            m.append(mi)
        return k, max(m)
    head_keys = []
    # 0: arms down, looking down at the strap
    k = _arms_down(arm)
    rider._key(k, F(0.0)), rider._key(k, F(tl["raise"][0]))
    rider._key(_head_pose(pose, 0, 0, 0), F(0.0))
    rider._key(_head_pose(pose, 0, 0, pitch_dn), F(tl["raise"][0]))
    # raise to the strap ends, slide together, click
    k, _m = hands_at_chin(sp + 0.03)
    rider._key(k, F(tl["raise"][1]))
    k, m_click = hands_at_chin(0.012)
    f_click = F(tl["click"])
    rider._key(k, f_click)
    misses["buckle_wrist_miss_cm"] = round(m_click * 100, 2)
    rider._key(_head_pose(pose, 0, 0, pitch_dn), f_click)
    if bk:      # the buckle pops on the click
        for f, s in ((f_click - 2, 1.0), (f_click, 1.35), (f_click + 4, 1.0)):
            bk.scale = (s, s, s)
            bk.keyframe_insert("scale", frame=f)
    rider._key(k, F(tl["click"] + 0.15))
    # look up for the line; left hand drops, right hand checks the strap with two fingers (tug and release)
    rider._key(_head_pose(pose, 0, 0, 0), F(tl["look_up"]))
    _arms_down(arm)
    kl = [pose[f"{b_}_L"] for b_ in ("elbow", "wrist", "hand")]
    rider._key(kl, F(tl["check"][0]))
    rider._key(kl, F(tl["turn"][1]))
    chk = buckle + Vector((-0.03, -0.035, -0.02))
    kr, m_chk = _reach(pose, "R", chk, (-1.0, 0.4, -0.6), (0.25, -0.35, 1.0))
    rider._key(kr, F(tl["check"][0]))
    kr, _m = _reach(pose, "R", chk + Vector((0.0, -0.01, -0.018)), (-1.0, 0.4, -0.6), (0.25, -0.35, 1.0))
    rider._key(kr, F((tl["check"][0] + tl["check"][1]) / 2))
    kr, _m = _reach(pose, "R", chk, (-1.0, 0.4, -0.6), (0.25, -0.35, 1.0))
    rider._key(kr, F(tl["check"][1]))
    misses["check_wrist_miss_cm"] = round(m_chk * 100, 2)
    _arms_down(arm)
    kr = [pose[f"{b_}_R"] for b_ in ("elbow", "wrist", "hand")]
    rider._key(kr, F(tl["check"][1] + 0.4))
    # turn the head to the door and wave back with the left hand
    lim = lay.get("look_limits_deg", [35.0, 65.0, 120.0])     # chest, neck, head (cumulative)
    sgn = 1.0 if look_yaw >= 0 else -1.0
    yh = sgn * min(abs(look_yaw), lim[2])
    yc, yn = sgn * min(abs(yh) * 0.3, lim[0]), sgn * min(abs(yh) * 0.55, lim[1])
    wside = "L" if look_yaw >= 0 else "R"
    rider._key(_head_pose(pose, 0, 0, 0), F(tl["turn"][0]))
    rider._key(_head_pose(pose, yn, yh, -6.0, yc), F(tl["turn"][1]))
    wa, wb = tl["wave"]
    hz, swing = lay.get("wave_hz", 1.6), lay.get("wave_swing_deg", 26.0)
    angles = []
    wkeys = [pose[f"{b_}_{wside}"] for b_ in ("elbow", "wrist", "hand")]
    _arms_down(arm)
    rider._key(wkeys, F(tl["turn"][1]))
    for f in range(F(wa), F(wb) + 1, 2):
        kw, a = _wave(pose, wside, (f - F(wa)) / fps, hz, swing, yc + lay.get("wave_extra_yaw_deg", 0.0) * sgn)
        angles.append(a)
        rider._key(kw, f)
    rider._key(_head_pose(pose, yn, yh, -6.0, yc), F(wb))
    _arms_down(arm)
    rider._key(wkeys, F(wb) + 10)
    rider._key(_head_pose(pose, 0, 0, -2.0), F(tl["back"]))
    rider._key(_head_pose(pose, 0, 0, -2.0), f1)
    _arms_down(arm)
    rider._key([pose[f"{b_}_{s}"] for s in ("L", "R") for b_ in ("elbow", "wrist", "hand")], f1)
    mouth = key_mouth(ch, f0, fps, tl["line"][0], tl["line"][1] - tl["line"][0], tl["smile_from"])
    swings = sum(1 for i in range(1, len(angles) - 1) if angles[i] > angles[i - 1] and angles[i] >= angles[i + 1])
    # face-to-camera angle while she looks at the door
    head_fwd = Vector((math.sin(math.radians(yh)), -math.cos(math.radians(yh)), 0.0))
    world_fwd = arm.matrix_world.to_3x3() @ head_fwd
    face_cam = math.degrees(Vector((world_fwd.x, world_fwd.y)).angle(cam_xy - hpos))
    feet = _drift_cm(lambda: [arm.matrix_world @ pose[f"ankle_{s}"].tail for s in ("L", "R")], f0, f1, scene)
    # Coco: stands beside the bike, toward the gate, tail up, wagging the whole shot
    before = set(bpy.data.objects)
    cc = pets.build_pet("coco", cast_coll, rmat)
    cnew = [o for o in bpy.data.objects if o not in before]
    croot = bpy.data.objects.new("coco_place", None)
    cast_coll.objects.link(croot)
    for ob in cnew:
        if ob.parent is None:
            ob.parent = croot
    cpos = Vector((gcx + lay["coco_at"][0], gwy + lay["coco_at"][1]))
    croot.location = (cpos.x, cpos.y, ground_at(lay["coco_at"]))
    croot.rotation_euler = (0.0, 0.0, math.radians(lay.get("coco_yaw_deg", 0.0)))
    bpy.context.view_layer.update()
    clip = dict(pets.load_clip("dog_sit"))
    stand_key = dict(clip["keys"][0], tail_elev_deg=lay.get("coco_tail_elev_deg", [45, 60, 70]))
    clip["keys"] = [dict(stand_key, t=0.0), dict(stand_key, t=1.0)]
    clip["sway"] = lay["coco_wag"]
    _k, pm0 = pets.pose_pet(cc, stand_key, 0.0, clip["sway"])
    c_contact = _settle(cnew, croot, {o.name for o in cast_coll.all_objects}, "coco", set_coll, seg, 0.2)
    wag = pets.key_clip(cc, clip, f0, fps, step=2, dur=(f1 - f0) / fps)
    paw = pets.paw_drift_cm(cc, f0, f1, scene)
    hips_z = cc["rig"].matrix_world @ cc["rig"].data.bones["hips"].tail_local
    tip = pm0.get("tail_tip")
    tail_up = None
    if tip is not None:
        tip_w = croot.matrix_world @ Vector(tip)
        tail_up = round((tip_w.z - hips_z.z) * 100, 1)
    scene.frame_set(f0)
    hidden = clear_view(lay["camera_eye"], [(hpos.x, hpos.y, 0.9), (cpos.x, cpos.y, 0.3), (door_x, house.location.y
                        - house.dimensions.y / 2, 1.2)], spots=[(hpos.x, hpos.y), (cpos.x, cpos.y), (bx, by),
                                                                 (bx + 0.6, by), (bx - 0.6, by)])
    info = {"cast": ["harika", "bike", "helmet", "backpack", "coco", "parent_silhouette"],
            "helmet_on": bool(ch["report"].get("helmet")), "backpack": pack.name,
            "gate": dict({"name": gate.name, "x": round(gcx, 3), "y": round(gwy, 3)}, **gate_info),
            "doorway": door, "bike": {"at": [round(bx, 3), round(by, 3)], "parked": "kickstand",
                                      "lean_deg": math.degrees(lean), "yaw_deg": lay.get("bike_yaw_deg", -90.0)},
            "wheel_parts": wheel_parts(b),
            "harika": {"at": [round(hpos.x, 3), round(hpos.y, 3)], "contact": h_contact,
                       "click_frame": f_click, "click_s_in_film": round(f_click / fps, 3),
                       "h060_window_s": [shot["start"] + tl["line"][0], shot["start"] + tl["line"][1]],
                       **misses, "check_hand": "R (two fingers under the strap; mitten hands)",
                       "look_down_deg": pitch_dn, "door_look_yaw_deg": round(look_yaw, 1),
                       "look_twist_deg": {"chest": round(yc, 1), "neck": round(yn, 1), "head": round(yh, 1)},
                       "wave_side": wside,
                       "face_to_camera_deg_waving": round(face_cam, 1), "wave_frames": [F(wa), F(wb)],
                       "wave_swings": swings, "wave_hz": hz, "feet_drift_cm": feet, "mouth": mouth},
            "coco": {"at": [round(cpos.x, 3), round(cpos.y, 3)], "contact": c_contact, "pose": "stand + wag",
                     "wag": clip["sway"], "tail_elev_deg": stand_key["tail_elev_deg"],
                     "tail_tip_above_hips_cm": tail_up, "paw_drift_cm": paw, "wag_keys": wag,
                     "tris": cc["report"]["tris"]},
            "trees_hidden_for_view": hidden,
            "foot_slide_cm": max(feet, paw),
            "staging": "helmet: buckle at chin (click), two-finger check, 'Helmet on!', wave to the parent "
                       "silhouette in the doorway; Coco stands and wags beside the parked bike"}

    def path(f):
        return (hpos.x, hpos.y, 0.0)
    return path, info


STAGERS = {"riding": stage_riding, "corner": stage_corner, "goodbye": stage_goodbye, "helmet": stage_helmet}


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
    lay["_seg"] = seg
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
