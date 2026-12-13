"""Factory Harika riding the bike (loop 8). Functions only.
The factory character (outfit + helmet) is parented to the bike root, seated on the saddle,
leaning forward a little, hands on the grips, feet on the pedals. Pedals turn with the crank
at crank = wheel / gear_ratio (spec: 2.0); the legs follow with an analytic two-bone IK keyed
every `step` frames. Bone names are the factory's (each bone is named after its tail joint):
  thigh = knee_X, shin = ankle_X, foot = toe_X, upper arm = elbow_X, forearm = wrist_X.
Character rest space: forward = -Y, up = +Z, left = +X. Bike space: forward = +X, left = +Y."""
import math

import bpy
from mathutils import Matrix, Vector

SIDES = (("L", 1.0), ("R", -1.0))


def _two_bone(root, target, l1, l2, pole):
    """Knee/elbow position for a two-bone chain from root to target bending toward pole.
    Returns (mid, reach_ok)."""
    d_vec = target - root
    d = d_vec.length
    ok = d <= l1 + l2 - 1e-4
    d = min(max(d, abs(l1 - l2) + 1e-4), l1 + l2 - 1e-4)
    u = d_vec.normalized()
    a = (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    w = pole - u * pole.dot(u)
    w = w.normalized() if w.length > 1e-6 else Vector((0.0, -1.0, 0.0))
    return root + u * a + w * h, ok


def _aim(pb, head, direction):
    """Pose bone pb so it starts at `head` (armature space) and points along `direction`,
    rotating from its rest orientation by the shortest arc."""
    rest = pb.bone.matrix_local.to_3x3()
    q = (rest @ Vector((0.0, 1.0, 0.0))).rotation_difference(direction.normalized())
    pb.matrix = Matrix.Translation(head) @ (q.to_matrix() @ rest).to_4x4()
    bpy.context.view_layer.update()


def _rest_at(pb, head):
    """Pose bone pb with its rest orientation (absolute) at `head`: keeps feet level and the head
    upright whatever the parents do."""
    pb.matrix = Matrix.Translation(head) @ pb.bone.matrix_local.to_3x3().to_4x4()
    bpy.context.view_layer.update()


def _key(pbs, frame):
    for pb in pbs:
        pb.rotation_mode = "QUATERNION"
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)


def seat_rider(ch, bike, lay):
    """Parent the rig to the bike root and place the pelvis above the saddle. Returns the
    bike-space -> armature-space matrix."""
    arm = ch["rig"]
    pelvis = arm.data.bones["spine"].head_local
    sx, sz = bike["seat_top"]
    arm.parent = bike["root"]
    arm.matrix_parent_inverse = Matrix.Identity(4)
    arm.rotation_euler = (0.0, 0.0, math.pi / 2)
    rot = Matrix.Rotation(math.pi / 2, 4, "Z")
    want = Vector((sx + lay.get("rider_pelvis_dx", 0.0), 0.0, sz + lay.get("rider_pelvis_dz", 0.07)))
    arm.location = want - (rot @ pelvis)
    bpy.context.view_layer.update()
    return arm.matrix_basis.inverted()


def pose_upper(ch, to_arm, bike, lay):
    """Lean the chest forward, keep the head upright, hands on the grips (static pose).
    Loop 9: if the grips are out of reach, lean 1 deg further at a time (up to
    rider_lean_max_extra_deg) until both arms reach. Returns (keyed bones, miss cm, lean deg)."""
    base = lay.get("rider_lean_deg", 14.0)
    best = None
    for extra in range(0, int(lay.get("rider_lean_max_extra_deg", 8)) + 1):
        keyed, miss = _pose_upper_at(ch, to_arm, bike, lay, base + extra)
        if best is None or miss < best[1]:
            best = (keyed, miss, base + extra)
        if miss <= lay.get("hand_tol_cm", 0.3):
            break
    if best[2] != base + extra:
        keyed, miss = _pose_upper_at(ch, to_arm, bike, lay, best[2])
    return best


def _pose_upper_at(ch, to_arm, bike, lay, lean_deg):
    arm = ch["rig"]
    pose = arm.pose.bones
    lean = math.radians(lean_deg)
    for bn in ("chest",):
        pb = pose[bn]
        head = pb.bone.head_local.copy()
        d = Matrix.Rotation(lean, 3, "X") @ (pb.bone.tail_local - pb.bone.head_local)
        _aim(pb, head, d)
    for bn in ("neck", "head", "head_top"):
        if bn in pose:
            pb = pose[bn]
            _rest_at(pb, pb.head.copy())
    gx, gz = bike["grips_x_z"]
    miss = 0.0
    keyed = [pose["chest"]] + [pose[b] for b in ("neck", "head", "head_top") if b in pose]
    for s, sg in SIDES:
        sh = pose[f"elbow_{s}"]
        root = sh.head.copy()
        grip = to_arm @ Vector((gx, sg * lay.get("grip_y", 0.2), gz))
        wrist_t = to_arm @ Vector((gx - 0.045, sg * lay.get("grip_y", 0.2), gz + 0.005))
        l1, l2 = sh.bone.length, pose[f"wrist_{s}"].bone.length
        pole = Vector((sg * 0.8, 0.35, -0.7))
        mid, _ok = _two_bone(root, wrist_t, l1, l2, pole)
        _aim(sh, root, mid - root)
        fa = pose[f"wrist_{s}"]
        _aim(fa, fa.head.copy(), wrist_t - fa.head)
        hd = pose[f"hand_{s}"]
        _aim(hd, hd.head.copy(), grip - hd.head)
        miss = max(miss, (pose[f"wrist_{s}"].tail - wrist_t).length * 100.0)
        keyed += [sh, fa, hd]
    return keyed, round(miss, 2)


def pedal_points(bike, angle):
    """Bike-space pedal centres for crank angle `angle` (rad, same sense as the wheels)."""
    cx, cz = 0.0, 0.30
    if bike.get("crank") is not None:
        cx, cz = bike["crank"].location.x, bike["crank"].location.z
    out = {}
    for s, sg, ph in (("L", 1.0, 0.0), ("R", -1.0, math.pi)):
        a = angle + ph
        out[s] = Vector((cx + bike["crank_len"] * math.cos(a), sg * bike["pedal_y"],
                         cz - bike["crank_len"] * math.sin(a)))
    return out


def pedal_legs(ch, to_arm, bike, f0, f1, fps, speed, wheel_r, gear, step=2, ankle_up=0.065, ankle_back=0.035):
    """Key the crank and both legs from f0 to f1. Returns metrics."""
    arm = ch["rig"]
    pose = arm.pose.bones
    crank = bike["crank"]
    crank.rotation_mode = "XYZ"
    worst_ik, unreachable = 0.0, 0
    frames = list(range(f0, f1 + 1, step))
    if frames[-1] != f1:
        frames.append(f1)
    for f in frames:
        wheel = speed * (f - f0) / fps / wheel_r
        ca = wheel / gear
        crank.rotation_euler = (0.0, ca, 0.0)
        crank.keyframe_insert("rotation_euler", frame=f)
        pts = pedal_points(bike, ca)
        keyed = []
        for s, _sg in SIDES:
            th, sh, ft = pose[f"knee_{s}"], pose[f"ankle_{s}"], pose[f"toe_{s}"]
            ankle_t = to_arm @ (pts[s] + Vector((-ankle_back, 0.0, ankle_up)))
            root = th.head.copy()
            pole = Vector((0.0, -1.0, 0.35))
            knee, ok = _two_bone(root, ankle_t, th.bone.length, sh.bone.length, pole)
            unreachable += 0 if ok else 1
            _aim(th, root, knee - root)
            _aim(sh, sh.head.copy(), ankle_t - sh.head)
            _rest_at(ft, sh.tail.copy())
            worst_ik = max(worst_ik, (sh.tail - ankle_t).length * 100.0)
            keyed += [th, sh, ft]
        _key(keyed, f)
    return {"foot_to_pedal_cm": round(worst_ik, 2), "unreachable_frames": unreachable,
            "pedal_keys": len(frames), "gear_ratio": gear}


def bike_sync_error(bike, wheels, f0, f1, speed, fps, wheel_r, gear, samples=9):
    """Sample the evaluated wheel and crank angles and compare crank with wheel / gear (deg)."""
    scene = bpy.context.scene
    worst = 0.0
    for i in range(samples):
        f = f0 + (f1 - f0) * i // (samples - 1)
        scene.frame_set(f)
        w = wheels[0].rotation_euler[1]
        c = bike["crank"].rotation_euler[1]
        expect = speed * (f - f0) / fps / wheel_r
        worst = max(worst, abs(math.degrees(c - w / gear)), abs(math.degrees(w - expect)) / gear)
    scene.frame_set(f0)
    return round(worst, 3)


def add_backpack(ch, mat, coll):
    """Backpack box on the chest bone, against the back (rest space +Y)."""
    from chars.faces import parent_to_bone
    from sets import geo
    arm = ch["rig"]
    b = arm.data.bones["chest"]
    loc = Vector((0.0, 0.135, b.tail_local.z - 0.03))
    pack = geo.box("harika_backpack", (0.2, 0.09, 0.24), (0, 0, 0), mat, coll)
    parent_to_bone(pack, arm, "chest", arm.matrix_world @ Matrix.Translation(loc))
    return pack


def build_rider(coll, mat_fn, bike, lay, f0, f1, fps, speed, wheel_r):
    """Factory Harika (outfit + helmet from the layout) riding `bike`. Returns info for the
    shot report."""
    from chars import factory
    ch = factory.build_character("harika", coll, mat_fn, lay.get("rider_outfit", "school"),
                                 lay.get("rider_helmet", True))
    pack = add_backpack(ch, mat_fn("backpack", None), coll)
    to_arm = seat_rider(ch, bike, lay)
    upper, hand_miss, lean_used = pose_upper(ch, to_arm, bike, lay)
    _key(upper, f0)
    gear = lay.get("gear_ratio", 2.0)
    legs = pedal_legs(ch, to_arm, bike, f0, f1, fps, speed, wheel_r, gear)
    rep = ch["report"]
    info = {"rider": "factory", "outfit": rep.get("outfit", {}).get("outfit"),
            "helmet_on": bool(rep.get("helmet")), "backpack": pack.name,
            "hand_to_grip_cm": hand_miss, "rider_lean_deg": lean_used, **legs,
            "necklines": rep.get("outfit", {}).get("necklines")}
    return ch, info
