"""Pets from the character factory (loop 13: Coco the dog). Functions only.
The body, armature and weights come from chars/factory.build_character (same skeleton-JSON
pipeline as Harika); this module adds the pet face (eyes, nose, muzzle, ears, chest patch,
collar) from the skeleton's `pet_face` block, a planted-foot flying trot keyed in armature
space, and a 4-view pet turnaround.
Usage: xvfb-run -a python3 chars/pets.py coco --turnaround   (luna --poses: pose-clip sheet)
Dog rest space: forward = -Y, up = +Z, left = +X (the factory's convention)."""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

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
    e = pf["eye"]
    eye_mat, white = mat_fn(e.get("material", f"{name}_eye"), None), mat_fn("eye_white", "#FFFFFF")
    for sg, side in ((1, "L"), (-1, "R")):
        d = Vector((sg * e["dir"][0], e["dir"][1], e["dir"][2]))
        p = on_head(c, R, s, d, -0.35 * e["radius_R"] * R)
        er_ = e["radius_R"] * R
        eye = geo.sphere(f"{name}_eye_{side}", er_, p, eye_mat, coll, scale=tuple(e.get("scale", (1, 1, 1))),
                         seg=16, rings=10)
        obs = [eye]
        if e.get("pupil_slit"):
            # loop 14 (cat): vertical slit pupil just proud of the iris
            ps = e["pupil_slit"]
            obs.append(geo.sphere(f"{name}_pupil_{side}", er_ * ps["radius"], p + d.normalized() * er_ * 0.78,
                                  mat_fn("pupil", None), coll, scale=tuple(ps["scale"]), seg=12, rings=8))
        obs.append(geo.sphere(f"{name}_eye_hl_{side}", e["highlight_R"] * R,
                              p + d.normalized() * er_ * 0.9 + Vector((sg * 0.004, 0, 0.012)),
                              white, coll, seg=8, rings=6))
        for ob in obs:
            no_ink(ob)
            attach(ob, head)
        parts[f"eye_{side}"] = eye.name
    m = pf["muzzle"]
    patch = mat_fn(m.get("material", f"{name}_patch"), None)
    snout = joint_final(arm, m["joint"])
    muz = geo.sphere(f"{name}_muzzle", m["radius"] * k, snout + Vector(m["offset"]) * k, patch, coll,
                     scale=m["scale"], seg=20, rings=12)
    muz.lineart.use_crease_override = True
    muz.lineart.crease_threshold = 0.0
    attach(muz, m["joint"])
    n = pf["nose"]
    tip_y = snout.y - m["radius"] * k * m["scale"][1] * 0.92
    nose = geo.sphere(f"{name}_nose", n["radius"] * k, (0.0, tip_y, snout.z + 0.012),
                      mat_fn(n.get("material", f"{name}_nose"), None),
                      coll, scale=n["scale"], seg=12, rings=8)
    no_ink(nose)
    attach(nose, m["joint"])
    er = pf["ear"]
    ear_mat = mat_fn(er.get("material", f"{name}_ear"), None)
    for sg, side in ((1, "L"), (-1, "R")):
        if er.get("style") == "cone":
            # loop 14 (cat): upright pointed ear = cone on the head ball, tilted out, inner pink cone
            root = on_head(c, R, s, (sg * er["dir"][0], er["dir"][1], er["dir"][2]), -0.15 * er["radius"] * k)
            L, tilt = er["length"] * k, math.radians(er["tilt_deg"])
            up = Vector((sg * math.sin(tilt), 0.0, math.cos(tilt)))
            rot = (0.0, sg * tilt, 0.0)
            ear = geo.cylinder(f"{name}_ear_{side}", er["radius"] * k, L, root + up * L * 0.5, ear_mat, coll,
                               rot=rot, segments=12, radius2=0.0)
            ear.scale = (1.0, er.get("flat", 0.55), 1.0)
            inner = geo.cylinder(f"{name}_ear_in_{side}", er["radius"] * k * 0.6, L * 0.7,
                                 root + up * L * 0.42 + Vector((0, -er["radius"] * k * 0.3, 0)),
                                 mat_fn(er["inner_material"], None), coll, rot=rot, segments=10, radius2=0.0)
            inner.scale = (1.0, er.get("flat", 0.55) * 0.6, 1.0)
            no_ink(inner)
            ear.lineart.use_crease_override = True
            ear.lineart.crease_threshold = 0.0
            attach(ear, head)
            attach(inner, head)
            parts[f"ear_{side}"] = ear.name
            continue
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
    cl = pf.get("collar")
    if not cl:
        return parts
    nk, hd = joint_final(arm, cl["joint"]), joint_final(arm, head)
    ctr = nk.lerp(hd, cl.get("lerp", 0.3))
    axis = (hd - nk).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(axis).to_euler()
    col = geo.torus(f"{name}_collar", cl["major"] * k, cl["minor"] * k, ctr, mat_fn(f"{name}_collar", None), coll,
                    rot=tuple(rot), segments=24, ring=8)
    tag = geo.sphere(f"{name}_tag", 0.014 * k, ctr + Vector((0, -cl["major"] * k, -0.012)),
                     mat_fn(f"{name}_tag", "#E8B840"), coll, seg=8, rings=6)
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
    tails = [pose[n] for n in tail_names(pose)]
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


def tail_names(pose):
    """tail1..tailN pose-bone names present on the rig, in chain order."""
    out, i = [], 1
    while f"tail{i}" in pose:
        out.append(f"tail{i}")
        i += 1
    return out


def foot_slide_cm(ch, f0, f1, scene, samples=48, sub=4):
    """Max horizontal world drift (cm) of a stance paw within one stance (the gait's own phase),
    measured on the rendered (integer) frames from touch-down to lift-off inclusive.
    Loop 14: the old 10-90 % window saw one frame of a 2-frame stance and read 0 by construction.
    Also measured on 1/sub subframes (between per-frame keys, never rendered) and logged with
    samples per stance and the paw's vertical drift in ch["report"]["foot_slide_detail"]."""
    arm, tr = ch["rig"], ch["sk"]["trot"]
    pose = arm.pose.bones
    hz = ch["report"].get("trot", {}).get("hz")
    fps, duty = scene.render.fps, tr["duty"]
    res = {}
    for mode, step in (("frames", 1), ("subframes", sub)):
        worst, worst_z, starts, counts = 0.0, 0.0, {}, {}
        for i in range((min(f1, f0 + samples) - f0) * step + 1):
            f, s_ = f0 + i // step, (i % step) / step
            scene.frame_set(f, subframe=s_)
            x = hz * (f + s_ - f0) / fps
            for lg, fb, sd, off in LEGS:
                ph = (x + off) % 1.0
                if ph <= duty + 1e-6 or ph >= 1.0 - 1e-6:
                    p = arm.matrix_world @ leg_bones(pose, fb, sd)[1].tail
                    key = (lg, math.floor(x + off + 1e-6))
                    if key not in starts:
                        starts[key], counts[key] = p.copy(), 0
                    counts[key] += 1
                    worst = max(worst, Vector((p.x - starts[key].x, p.y - starts[key].y)).length)
                    worst_z = max(worst_z, abs(p.z - starts[key].z))
        inner = sorted(counts.values())[2:-2] or sorted(counts.values())
        res[mode] = {"slide_cm": round(worst * 100.0, 2), "stance_z_drift_cm": round(worst_z * 100.0, 2),
                     "stances": len(counts), "samples_per_stance_min": min(inner) if inner else 0}
    scene.frame_set(f0)
    ch["report"]["foot_slide_detail"] = dict(res, window="touch-down..lift-off inclusive",
                                             note="slide_cm on rendered frames is the gated metric; subframes "
                                                  "show interpolation between per-frame keys (not rendered)")
    return res["frames"]["slide_cm"]


def load_clip(name):
    with open(os.path.join(ROOT, "motion", "clips", f"{name}.json")) as fh:
        return json.load(fh)


def sample_clip(clip, t):
    """Pose dict of a pet-pose clip at time t (s): linear blend of numeric fields between keys."""
    keys = clip["keys"]
    if t <= keys[0]["t"] or len(keys) == 1:
        return dict(keys[0])
    for a, b in zip(keys, keys[1:]):
        if t <= b["t"]:
            u = _smooth((t - a["t"]) / (b["t"] - a["t"]))
            out = {}
            for k_, va in a.items():
                vb = b[k_]
                if isinstance(va, list):
                    out[k_] = [x + (y - x) * u for x, y in zip(va, vb)]
                elif isinstance(va, (int, float)):
                    out[k_] = va + (vb - va) * u
            return out
    return dict(keys[-1])


def _rot_x(deg):
    return Matrix.Rotation(math.radians(deg), 4, "X")


def _set_rot(pb, head, rot3):
    """Pose bone with absolute armature-space orientation rot3 @ rest, head at `head`."""
    pb.matrix = Matrix.Translation(head) @ (rot3 @ pb.bone.matrix_local.to_3x3()).to_4x4()
    bpy.context.view_layer.update()


def pose_pet(ch, pose, t=0.0, sway=None, base=None):
    """Apply one pet-pose (see motion/clips/*.json 'format') to the rig. The body pitches about the
    hips joint on the armature object (relative to `base`, its parent-space rest basis); paws go to
    ground targets with the analytic two-bone IK in armature space; feet stay level; neck + head
    counter-pitch; tail chain aimed by elevation/side angles plus an optional time sway.
    Returns (keyed pose bones, metrics)."""
    arm, sk = ch["rig"], ch["sk"]
    pose_b = arm.pose.bones
    if base is None:
        base = ch.setdefault("_base", arm.matrix_basis.copy())
    # the Skin root bone "hips" runs from a dummy head to the hips joint: pivot on its tail
    piv = arm.data.bones["hips"].tail_local.copy() if "hips" in arm.data.bones else Vector((0, 0, 0))
    pitch = pose["pitch_deg"]
    off = Matrix.Translation(Vector((0.0, pose["root_dy"], pose["root_dz"])))
    body = off @ Matrix.Translation(piv) @ _rot_x(pitch) @ Matrix.Translation(-piv)
    arm.matrix_basis = base @ body
    bpy.context.view_layer.update()
    inv = body.inverted()
    unlevel = _rot_x(-pitch).to_3x3()
    for pb in pose_b:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    keyed, unreach, miss = [], 0, 0.0
    tr = sk["trot"]
    for lg, fb, sd, _o in LEGS:
        up, lo, ft = leg_bones(pose_b, fb, sd)
        dy, dz = pose["front_paw"] if fb == "f" else pose["back_paw"]
        rest = lo.bone.tail_local
        tgt = inv @ Vector((rest.x, rest.y + dy, rest.z + dz))     # parent-space ground -> armature
        pole = inv.to_3x3() @ Vector(tr["front_pole"] if fb == "f" else tr["back_pole"])
        root = up.head.copy()
        mid, ok = _two_bone(root, tgt, up.bone.length, lo.bone.length, pole)
        unreach += 0 if ok else 1
        _aim(up, root, mid - root)
        _aim(lo, lo.head.copy(), tgt - lo.head)
        miss = max(miss, (lo.tail - tgt).length)
        _set_rot(ft, lo.tail.copy(), unlevel)
        keyed += [up, lo, ft]
    lvl = pose.get("head_level", 1.0)
    if "neck" in pose_b and "head" in pose_b:
        nk, hd = pose_b["neck"], pose_b["head"]
        _set_rot(nk, nk.head.copy(), _rot_x(-pitch * lvl * 0.5).to_3x3())
        _set_rot(hd, nk.tail.copy(), _rot_x(-pitch * lvl).to_3x3())
        keyed += [nk, hd]
    tails = [pose_b[n] for n in tail_names(pose_b)]
    head = tails[0].head.copy() if tails else None
    for i, pb in enumerate(tails):
        el = math.radians(pose["tail_elev_deg"][min(i, len(pose["tail_elev_deg"]) - 1)])
        sd_ = pose["tail_side_deg"][min(i, len(pose["tail_side_deg"]) - 1)]
        if sway:
            sd_ += sway["deg"] * (1.0 + sway.get("grow", 0.0) * i) * \
                math.sin(2 * math.pi * sway["hz"] * t - sway["lag_rad"] * i)
        sr = math.radians(sd_)
        d = Vector((math.sin(sr) * math.cos(el), math.cos(sr) * math.cos(el), math.sin(el)))
        _aim(pb, head, inv.to_3x3() @ d)
        head = pb.tail.copy()
        keyed.append(pb)
    paws = [(arm.matrix_basis @ leg_bones(pose_b, fb, sd)[1].tail) for _l, fb, sd, _o in LEGS]
    ground = (base @ Vector(tuple(pose_b[leg_bones(pose_b, "f", "L")[1].name].bone.tail_local))).z
    tip = arm.matrix_basis @ tails[-1].tail if tails else None
    hips_z = (arm.matrix_basis @ piv).z
    chest_z = (arm.matrix_basis @ arm.data.bones["chest"].tail_local).z if "chest" in arm.data.bones else None
    return keyed, {"unreachable": unreach, "paw_miss_cm": round(miss * 100, 2),
                   "paw_ground_err_cm": round(max(abs(p.z - ground) for p in paws) * 100, 2),
                   "hips_z": round(hips_z, 3), "chest_z": round(chest_z, 3) if chest_z is not None else None,
                   "tail_tip": [round(v, 3) for v in tip] if tip is not None else None}


def key_step_turn(ch, root_ob, f0, yaw0, yaw1, stand_pose, scene, steps=4, stage_f=4, lift=0.04):
    """Loop 28: turn the pet on the spot in small steps instead of pivoting the root with all paws sliding.
    The root yaws in `steps` equal stages (plus one closing stage with no yaw); in each stage one diagonal
    pair swings on a low arc to where its stand paw lands at the stage's end yaw, while the other pair stays
    planted in world space (two-bone IK re-aims the planted legs as the body turns). The closing stage brings
    the last planted pair home, so the turn ends exactly in the stand pose. Keys the root yaw and the legs
    every frame. Returns (last frame, metrics) with the measured planted-paw slide on rendered frames."""
    arm, tr = ch["rig"], ch["sk"]["trot"]
    pose = arm.pose.bones
    stand_keys, _m = pose_pet(ch, stand_pose, 0.0, None)
    basis = arm.matrix_basis.copy()
    rest_arm = {lg: leg_bones(pose, fb, sd)[1].tail.copy() for lg, fb, sd, _o in LEGS}
    offs = sorted({o for _l, _f, _s, o in LEGS})
    pairs = [[lg for lg, _f, _s, o in LEGS if o == off] for off in offs]
    yaws = [yaw0 + (yaw1 - yaw0) * min(k, steps) / steps for k in range(steps + 2)]
    root_ob.rotation_mode = "XYZ"
    rx, ry = root_ob.rotation_euler[0], root_ob.rotation_euler[1]

    def set_yaw(y):
        root_ob.rotation_euler = (rx, ry, y)
        arm.matrix_basis = basis
        bpy.context.view_layer.update()

    def world_rest(lg, y):
        set_yaw(y)
        return arm.matrix_world @ rest_arm[lg]
    world = {lg: world_rest(lg, yaw0) for lg, _f, _s, _o in LEGS}
    plan = {}                                     # frame -> set of planted legs
    unreach, miss, f = 0, 0.0, f0
    for k in range(steps + 1):
        swing = pairs[k % 2]
        ends = {lg: world_rest(lg, yaws[k + 1]) for lg in swing}
        starts = {lg: world[lg].copy() for lg in swing}
        for i in range(0 if k == 0 else 1, stage_f + 1):
            f = f0 + k * stage_f + i
            u = i / float(stage_f)
            sm = _smooth(u)
            set_yaw(yaws[k] + (yaws[k + 1] - yaws[k]) * sm)
            root_ob.keyframe_insert("rotation_euler", frame=f)
            inv_w = arm.matrix_world.inverted()
            keyed = []
            for lg, fb, sd, _o in LEGS:
                up, lo, ft = leg_bones(pose, fb, sd)
                if lg in swing:
                    p = starts[lg].lerp(ends[lg], sm) + Vector((0.0, 0.0, lift * math.sin(math.pi * u)))
                else:
                    p = world[lg]
                tgt = inv_w @ p
                pole = Vector(tr["front_pole"] if fb == "f" else tr["back_pole"])
                root = up.head.copy()
                mid, ok = _two_bone(root, tgt, up.bone.length, lo.bone.length, pole)
                unreach += 0 if ok else 1
                _aim(up, root, mid - root)
                _aim(lo, lo.head.copy(), tgt - lo.head)
                if lg not in swing:
                    miss = max(miss, (lo.tail - tgt).length)
                _set_rot(ft, lo.tail.copy(), Matrix.Identity(3))
                keyed += [up, lo, ft]
            _key(keyed, f)
            plan[f] = {lg for lg, _f, _s, _o in LEGS if lg not in swing or i in (0, stage_f)}
        for lg in swing:
            world[lg] = ends[lg]
    _key(stand_keys, f)
    arm.matrix_basis = basis
    for fk in (f0, f):
        arm.keyframe_insert("location", frame=fk)
        arm.keyframe_insert("rotation_euler", frame=fk)
    # measured: world drift of each planted paw within its planted run, on rendered frames
    slide, anchor = 0.0, {}
    for fr in sorted(plan):
        scene.frame_set(fr)
        for lg, fb, sd, _o in LEGS:
            if lg in plan[fr]:
                w = arm.matrix_world @ leg_bones(pose, fb, sd)[1].tail
                a = anchor.setdefault(lg, w.copy())
                slide = max(slide, Vector((w.x - a.x, w.y - a.y)).length)
            else:
                anchor.pop(lg, None)
    scene.frame_set(f0)
    return f, {"turn": "stepping", "steps": steps + 1, "stage_frames": stage_f, "yaw_deg": round(math.degrees(yaw1 - yaw0), 1),
               "frames": [f0, f], "lift_m": lift, "unreachable_keys": unreach,
               "planted_ik_miss_cm": round(miss * 100, 2), "planted_paw_slide_cm": round(slide * 100, 2)}


def paw_drift_cm(ch, f0, f1, scene, step=2):
    """Loop 28: max horizontal world drift (cm) of any paw between f0 and f1 (a hold, such as a sit)."""
    arm = ch["rig"]
    pose = arm.pose.bones
    first, worst = {}, 0.0
    for f in range(f0, f1 + 1, step):
        scene.frame_set(f)
        for lg, fb, sd, _o in LEGS:
            w = arm.matrix_world @ leg_bones(pose, fb, sd)[1].tail
            a = first.setdefault(lg, w.copy())
            worst = max(worst, Vector((w.x - a.x, w.y - a.y)).length)
    scene.frame_set(f0)
    return round(worst * 100, 2)


def key_clip(ch, clip, f0, fps, step=2, dur=None):
    """Key a pet-pose clip on the rig from frame f0 (pose bones + armature object basis)."""
    arm = ch["rig"]
    dur = dur or clip.get("loop_s") or clip["keys"][-1]["t"]
    frames = list(range(f0, f0 + int(round(dur * fps)) + 1, step))
    worst = {"unreachable": 0, "paw_miss_cm": 0.0}
    for f in frames:
        t = (f - f0) / fps
        keyed, m = pose_pet(ch, sample_clip(clip, t), t, clip.get("sway"))
        worst["unreachable"] += m["unreachable"]
        worst["paw_miss_cm"] = max(worst["paw_miss_cm"], m["paw_miss_cm"])
        _key(keyed, f)
        arm.keyframe_insert("location", frame=f)
        arm.rotation_mode = "XYZ"
        arm.keyframe_insert("rotation_euler", frame=f)
    return dict(worst, clip=clip["name"], keys=len(frames))


def _studio(name, res_x=360):
    """Empty studio scene (bright-morning sky + studio key) with the pet built; returns a dict."""
    from render import toon
    from story import story_io
    style = story_io.load("style.json")
    seg = style["color_script"]["segments"]["bright_morning"]
    scene = bpy.context.scene
    scene.render.engine = toon.eevee_engine_id() or "CYCLES"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = style["render"]["samples_preview"]
    scene.render.resolution_x, scene.render.resolution_y = res_x, 300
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
    h = ch["report"]["height_m"]
    dist = 1.9 * h / 0.6 if h < 0.5 else 1.9
    la = toon.line_art(scene, coll, cam, style, 1.0, dist)
    if la is not None:
        la.modifiers["line_art"].radius, _ = toon.line_radius(style, cam, res_x, 1.0, dist)
    return {"scene": scene, "ch": ch, "cam": cam, "la": la, "h": h, "dist": dist, "toon": toon}


def _strip(frames, out_png):
    from PIL import Image
    ims = [Image.open(p).convert("RGB") for p in frames]
    strip = Image.new("RGB", (sum(im.width for im in ims), ims[0].height))
    x = 0
    for im in ims:
        strip.paste(im, (x, 0))
        x += im.width
    strip.save(out_png)
    for p in frames:
        os.remove(p)


def turnaround(name, out_png):
    """Front / three-quarter / side / back toon renders of the pet (landscape panels)."""
    st = _studio(name)
    scene, ch, cam, h, dist = st["scene"], st["ch"], st["cam"], st["h"], st["dist"]
    frames = []
    for i, ang in enumerate((0, 45, 90, 180)):
        a = math.radians(ang)
        factory.aim(cam, (dist * math.sin(a), -dist * math.cos(a), h * 0.62), (0.0, 0.03 * h / 0.6, h * 0.45))
        scene.render.filepath = os.path.join(OUT, f"_pet_{name}_{i}.png")
        bpy.ops.render.render(write_still=True)
        frames.append(scene.render.filepath)
    _strip(frames, out_png)
    ch["report"]["turnaround"] = os.path.relpath(out_png, ROOT)
    if st["la"] is not None:
        ch["report"]["turnaround_line_art_strokes"] = st["toon"].stroke_count(st["la"], scene.frame_current)
    return ch


POSE_PANELS = (("stand", "cat_sit", 0.0), ("sit", "cat_sit", 1.0), ("stretch", "cat_stretch", 1.2),
               ("tail_wave_a", "cat_tail_wave", 0.5), ("tail_wave_b", "cat_tail_wave", 1.5))


def pose_sheet(name, out_png):
    """Loop 14: side-view (3/4 from the left) panels of the pet's pose clips: stand, sit, stretch,
    tail wave at two opposite sway phases. Pose metrics go in report['poses']."""
    st = _studio(name)
    scene, ch, cam, h, dist = st["scene"], st["ch"], st["cam"], st["h"], st["dist"]
    a = math.radians(70)
    factory.aim(cam, (dist * 1.15 * math.sin(a), -dist * 1.15 * math.cos(a), h * 0.7), (0.0, 0.0, h * 0.4))
    frames, poses = [], {}
    for i, (label, cname, t) in enumerate(POSE_PANELS):
        clip = load_clip(cname)
        _k, m = pose_pet(ch, sample_clip(clip, t), t, clip.get("sway"))
        poses[label] = dict(m, clip=cname, t=t)
        scene.render.filepath = os.path.join(OUT, f"_pose_{name}_{i}.png")
        bpy.ops.render.render(write_still=True)
        frames.append(scene.render.filepath)
    _strip(frames, out_png)
    ch["report"]["poses"] = poses
    ch["report"]["pose_sheet"] = os.path.relpath(out_png, ROOT)
    return ch


def main(argv):
    name = argv[0]
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if "--poses" in argv:
        ch = pose_sheet(name, os.path.join(OUT, f"{name}_poses.png"))
        tag = "_poses"
    elif "--turnaround" in argv:
        ch = turnaround(name, os.path.join(OUT, f"{name}_turnaround.png"))
        tag = ""
    else:
        coll = bpy.data.collections.new("CAST")
        bpy.context.scene.collection.children.link(coll)
        ch = build_pet(name, coll, None)
        tag = ""
    rep = {key: v for key, v in ch["report"].items()}
    print("PET", json.dumps(rep))
    with open(os.path.join(OUT, f"{name}_report{tag}.json"), "w") as fh:
        json.dump(rep, fh, indent=2)
        fh.write("\n")
    return rep


if __name__ == "__main__":
    main(sys.argv[1:])
