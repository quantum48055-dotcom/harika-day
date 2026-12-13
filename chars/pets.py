"""Pets from the character factory (loop 13: Coco the dog). Functions only.
The body, armature and weights come from chars/factory.build_character (same skeleton-JSON
pipeline as Harika); this module adds the pet face (eyes, nose, muzzle, ears, chest patch,
collar) from the skeleton's `pet_face` block, a planted-foot flying trot keyed in armature
space, and a 4-view pet turnaround.
Usage: xvfb-run -a python3 chars/pets.py coco --turnaround
Dog rest space: forward = -Y, up = +Z, left = +X (the factory's convention)."""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

from chars import factory  # noqa: E402
from chars.faces import no_ink, parent_to_bone  # noqa: E402
from chars.rider import _aim, _key, _rest_at, _two_bone  # noqa: E402
from sets import geo  # noqa: E402

OUT = os.path.join(ROOT, "chars", "out")
LEGS = (("FL", "f", "L", 0.0), ("FR", "f", "R", 0.5), ("BL", "b", "L", 0.5), ("BR", "b", "R", 0.0))


def leg_bones(pose, front_back, side):
    """(upper, lower, foot) pose bones of one leg (bones are named after their tail joint)."""
    if front_back == "f":
        return pose[f"felbow_{side}"], pose[f"fpaw_{side}"], pose[f"ftoe_{side}"]
    return pose[f"bknee_{side}"], pose[f"bpaw_{side}"], pose[f"btoe_{side}"]


def joint_final(arm, joint):
    """Final (scaled) armature-space position of a joint = tail of the bone named after it."""
    return arm.data.bones[joint].tail_local.copy()


def head_ball_final(sk, arm, k):
    """Head-ball centre/radius/scale in final coordinates, recovered from the head bone."""
    hb = sk["head_ball"]
    hz_raw = sk["joints"][sk["head_joint"]]["pos"][2]
    lo_raw = hz_raw - joint_final(arm, sk["head_joint"]).z / k
    cx, cy, cz = hb["center"]
    return Vector((cx * k, cy * k, (cz - lo_raw) * k)), hb["radius"] * k, Vector(hb.get("scale", (1, 1, 1)))


def on_head(c, R, s, d, lift=0.0):
    d = Vector(d).normalized()
    return c + Vector((d.x * s.x, d.y * s.y, d.z * s.z)) * (R + lift)


def build_pet_face(ch, sk, mat_fn, coll):
    pf = sk.get("pet_face")
    if not pf:
        return None
    arm, k, name = ch["rig"], ch["report"]["scale_applied"], sk["name"]
    c, R, s = head_ball_final(sk, arm, k)
    head = sk["head_ball"]["joint"]
    parts = {}

    def attach(ob, bone):
        bpy.context.view_layer.update()
        parent_to_bone(ob, arm, bone, ob.matrix_world.copy())
        return ob
    eye_mat, white = mat_fn(f"{name}_eye", None), mat_fn("eye_white", "#FFFFFF")
    e = pf["eye"]
    for sg, side in ((1, "L"), (-1, "R")):
        d = Vector((sg * e["dir"][0], e["dir"][1], e["dir"][2]))
        p = on_head(c, R, s, d, -0.35 * e["radius_R"] * R)
        eye = geo.sphere(f"{name}_eye_{side}", e["radius_R"] * R, p, eye_mat, coll, seg=16, rings=10)
        hl = geo.sphere(f"{name}_eye_hl_{side}", e["highlight_R"] * R,
                        p + d.normalized() * e["radius_R"] * R * 0.75 + Vector((sg * 0.004, 0, 0.012)),
                        white, coll, seg=8, rings=6)
        for ob in (eye, hl):
            no_ink(ob)
            attach(ob, head)
        parts[f"eye_{side}"] = eye.name
    patch = mat_fn(f"{name}_patch", None)
    m = pf["muzzle"]
    snout = joint_final(arm, m["joint"])
    muz = geo.sphere(f"{name}_muzzle", m["radius"] * k, snout + Vector(m["offset"]) * k, patch, coll,
                     scale=m["scale"], seg=20, rings=12)
    muz.lineart.use_crease_override = True
    muz.lineart.crease_threshold = 0.0
    attach(muz, m["joint"])
    n = pf["nose"]
    tip_y = snout.y - m["radius"] * k * m["scale"][1] * 0.92
    nose = geo.sphere(f"{name}_nose", n["radius"] * k, (0.0, tip_y, snout.z + 0.012), mat_fn(f"{name}_nose", None),
                      coll, scale=n["scale"], seg=12, rings=8)
    no_ink(nose)
    attach(nose, m["joint"])
    ear_mat = mat_fn(f"{name}_ear", None)
    er = pf["ear"]
    for sg, side in ((1, "L"), (-1, "R")):
        root = on_head(c, R, s, (sg * er["dir"][0], er["dir"][1], er["dir"][2]))
        L, W = er["length"] * k, er["width"] * k
        tilt = math.radians(90 - er["droop_deg"])
        ctr = root + Vector((sg * math.sin(tilt) * L * 0.45, 0.0, -math.cos(tilt) * L * 0.45))
        ear = geo.sphere(f"{name}_ear_{side}", 1.0, ctr, ear_mat, coll, scale=(0.022, W / 2, L / 2),
                         rot=(0.0, -sg * tilt, 0.0), seg=16, rings=10)
        ear.lineart.use_crease_override = True
        ear.lineart.crease_threshold = 0.0
        attach(ear, head)
        parts[f"ear_{side}"] = ear.name
    cp = pf["chest_patch"]
    chest = joint_final(arm, cp["joint"])
    pat = geo.sphere(f"{name}_chest_patch", cp["radius"] * k, chest + Vector(cp["offset"]) * k, patch, coll,
                     scale=cp["scale"], seg=16, rings=10)
    no_ink(pat, "OCCLUSION_ONLY")
    attach(pat, cp["joint"])
    cl = pf["collar"]
    nk, hd = joint_final(arm, cl["joint"]), joint_final(arm, head)
    ctr = nk.lerp(hd, 0.3)
    axis = (hd - nk).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(axis).to_euler()
    col = geo.torus(f"{name}_collar", cl["major"] * k, cl["minor"] * k, ctr, mat_fn(f"{name}_collar", None), coll,
                    rot=tuple(rot), segments=24, ring=8)
    tag = geo.sphere(f"{name}_tag", 0.014 * k, ctr + Vector((0, -cl["major"] * k, -0.012)),
                     mat_fn("coco_tag", "#E8B840"), coll, seg=8, rings=6)
    no_ink(tag)
    attach(col, head)
    attach(tag, head)
    parts["collar"] = col.name
    return parts


def build_pet(name, coll, mat_fn):
    ch = factory.build_character(name, coll, mat_fn)
    sk = factory.load_skeleton(name)
    ch["sk"] = sk
    ch["report"]["pet_face"] = build_pet_face(ch, sk, mat_fn, coll) if mat_fn else None
    ch["report"]["legs"] = {lg: [b.name for b in leg_bones(ch["rig"].pose.bones, fb, sd)] for lg, fb, sd, _o in LEGS}
    return ch


def _smooth(u):
    return u * u * (3.0 - 2.0 * u)


def trot_targets(rest, phase, duty, stride, lift):
    """Paw target (armature space, before bob compensation) at gait phase in [0, 1): stance moves
    the paw back (+Y) at body speed, swing brings it forward on an arc."""
    if phase < duty:
        u = phase / duty
        return Vector((rest.x, rest.y + stride * (u - 0.5), rest.z)), True
    u = (phase - duty) / (1.0 - duty)
    return Vector((rest.x, rest.y + stride * (0.5 - _smooth(u)), rest.z + lift * math.sin(math.pi * u))), False


def key_trot(ch, f0, f1, fps, speed, hz, step=2):
    """Key a flying trot on the pet rig for frames f0..f1 (the rig's parent moves forward at
    `speed` along the rig's -Y). Bob goes on the armature object's local z; paws compensate,
    so stance paws stay planted on the ground. Returns gait metrics."""
    arm, tr = ch["rig"], ch["sk"]["trot"]
    pose = arm.pose.bones
    duty, lift, bob_a = tr["duty"], tr["lift_m"], tr["bob_m"]
    stride = speed * duty / hz            # paw travel during stance (armature space)
    rests = {lg: leg_bones(pose, fb, sd)[1].bone.tail_local.copy() for lg, fb, sd, _o in LEGS}
    tails = [pose[n] for n in ("tail1", "tail2", "tail3")]
    tail_rest = [(pb.bone.tail_local - pb.bone.head_local) for pb in tails]
    crouch = tr.get("crouch_m", 0.0)      # body lower than rest: legs bent, room to reach
    base_z = arm.location.z - crouch
    frames = list(range(f0, f1 + 1, step))
    if frames[-1] != f1:
        frames.append(f1)
    unreach = 0
    for f in frames:
        t = (f - f0) / fps
        cyc = (hz * t) % 1.0
        # lowest at mid-stance of each diagonal pair (phases duty/2 and 0.5 + duty/2)
        bob = -bob_a * math.cos(2 * math.pi * 2 * (cyc - duty / 2))
        arm.location.z = base_z + bob
        arm.keyframe_insert("location", index=2, frame=f)
        bpy.context.view_layer.update()
        keyed = []
        for lg, fb, sd, off in LEGS:
            up, lo, ft = leg_bones(pose, fb, sd)
            tgt, _st = trot_targets(rests[lg], (cyc + off) % 1.0, duty, stride, lift)
            tgt.z += crouch - bob
            pole = Vector(tr["front_pole"] if fb == "f" else tr["back_pole"])
            root = up.head.copy()
            mid, ok = _two_bone(root, tgt, up.bone.length, lo.bone.length, pole)
            unreach += 0 if ok else 1
            _aim(up, root, mid - root)
            _aim(lo, lo.head.copy(), tgt - lo.head)
            _rest_at(ft, lo.tail.copy())
            keyed += [up, lo, ft]
        wag = math.radians(tr["tail_wag_deg"])
        head = tails[0].head.copy()
        for i, (pb, rd) in enumerate(zip(tails, tail_rest)):
            ang = wag * (1.0 + 0.3 * i) * math.sin(2 * math.pi * tr["tail_wag_hz"] * t - 0.6 * i)
            _aim(pb, head, Quaternion((0.0, 0.0, 1.0), ang) @ rd)
            head = pb.tail.copy()
            keyed.append(pb)
        _key(keyed, f)
    return {"gait": "flying trot", "hz": hz, "duty": duty, "stance_stride_m": round(stride, 3),
            "world_stride_m": round(speed / hz, 3), "unreachable_keys": unreach, "keys": len(frames)}


def foot_slide_cm(ch, f0, f1, scene, samples=48):
    """Max horizontal world drift of a stance paw within one stance (the gait's own phase)."""
    arm, tr = ch["rig"], ch["sk"]["trot"]
    pose = arm.pose.bones
    hz = ch["report"].get("trot", {}).get("hz")
    fps = scene.render.fps
    worst = 0.0
    starts = {}
    for f in range(f0, min(f1, f0 + samples) + 1):
        scene.frame_set(f)
        cyc = (hz * (f - f0) / fps) % 1.0
        for lg, fb, sd, off in LEGS:
            ph = (cyc + off) % 1.0
            # skip the first and last 10% of stance (touch-down / lift-off frames between keys)
            if 0.1 * tr["duty"] < ph < 0.9 * tr["duty"]:
                p = arm.matrix_world @ leg_bones(pose, fb, sd)[1].tail
                key = (lg, int(hz * (f - f0) / fps + off))
                if key not in starts:
                    starts[key] = p.copy()
                d = Vector((p.x - starts[key].x, p.y - starts[key].y)).length
                worst = max(worst, d)
    scene.frame_set(f0)
    return round(worst * 100.0, 2)


def turnaround(name, out_png):
    """Front / three-quarter / side / back toon renders of the pet (landscape panels)."""
    from render import toon
    from story import story_io
    from PIL import Image
    style = story_io.load("style.json")
    seg = style["color_script"]["segments"]["bright_morning"]
    scene = bpy.context.scene
    scene.render.engine = toon.eevee_engine_id() or "CYCLES"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = style["render"]["samples_preview"]
    scene.render.resolution_x, scene.render.resolution_y = 360, 300
    scene.view_settings.view_transform = style["render"]["view_transform"]
    coll = bpy.data.collections.new("CAST")
    scene.collection.children.link(coll)
    pal, cache = style["palette"], {}

    def mat_fn(mname, hexv):
        if mname not in cache:
            cache[mname] = toon.toon_material(mname, hexv or pal[mname], style, seg)
        return cache[mname]
    ch = build_pet(name, coll, mat_fn)
    toon.sky_world(scene, seg)
    toon.key_light(scene, scene.collection, dict(seg, key_angle_deg=style["render"].get("studio_key_angle_deg",
                                                                                     seg["key_angle_deg"])))
    cam = bpy.data.objects.new("pet_cam", bpy.data.cameras.new("pet_cam"))
    cam.data.lens = 50
    scene.collection.objects.link(cam)
    scene.camera = cam
    h, dist = ch["report"]["height_m"], 1.9
    la = toon.line_art(scene, coll, cam, style, 1.0, dist)
    if la is not None:
        la.modifiers["line_art"].radius, _ = toon.line_radius(style, cam, 360, 1.0, dist)
    frames = []
    for i, ang in enumerate((0, 45, 90, 180)):
        a = math.radians(ang)
        factory.aim(cam, (dist * math.sin(a), -dist * math.cos(a), h * 0.62), (0.0, 0.03, h * 0.45))
        scene.render.filepath = os.path.join(OUT, f"_pet_{name}_{i}.png")
        bpy.ops.render.render(write_still=True)
        frames.append(scene.render.filepath)
    ims = [Image.open(p).convert("RGB") for p in frames]
    strip = Image.new("RGB", (sum(im.width for im in ims), ims[0].height))
    x = 0
    for im in ims:
        strip.paste(im, (x, 0))
        x += im.width
    strip.save(out_png)
    for p in frames:
        os.remove(p)
    ch["report"]["turnaround"] = os.path.relpath(out_png, ROOT)
    if la is not None:
        ch["report"]["turnaround_line_art_strokes"] = toon.stroke_count(la, scene.frame_current)
    return ch


def main(argv):
    name = argv[0]
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if "--turnaround" in argv:
        ch = turnaround(name, os.path.join(OUT, f"{name}_turnaround.png"))
    else:
        coll = bpy.data.collections.new("CAST")
        bpy.context.scene.collection.children.link(coll)
        ch = build_pet(name, coll, None)
    rep = {key: v for key, v in ch["report"].items()}
    print("PET", json.dumps(rep))
    with open(os.path.join(OUT, f"{name}_report.json"), "w") as fh:
        json.dump(rep, fh, indent=2)
        fh.write("\n")
    return rep


if __name__ == "__main__":
    main(sys.argv[1:])
