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


def pedal_legs(ch, to_arm, bike, f0, f1, fps, speed, wheel_r, gear, step=2, ankle_up=0.065, ankle_back=0.035,
               dist_fn=None):
    """Key the crank and both legs from f0 to f1. dist_fn(frame) -> metres ridden (loop 27: braking);
    default constant speed. Returns metrics."""
    arm = ch["rig"]
    pose = arm.pose.bones
    crank = bike["crank"]
    crank.rotation_mode = "XYZ"
    worst_ik, unreachable = 0.0, 0
    frames = list(range(f0, f1 + 1, step))
    if frames[-1] != f1:
        frames.append(f1)
    for f in frames:
        wheel = (dist_fn(f) if dist_fn else speed * (f - f0) / fps) / wheel_r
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


def bike_sync_error(bike, wheels, f0, f1, speed, fps, wheel_r, gear, samples=9, dist_fn=None):
    """Sample the evaluated wheel and crank angles and compare crank with wheel / gear (deg).
    dist_fn(frame) -> metres ridden (loop 27), default constant speed."""
    scene = bpy.context.scene
    worst = 0.0
    for i in range(samples):
        f = f0 + (f1 - f0) * i // (samples - 1)
        scene.frame_set(f)
        w = wheels[0].rotation_euler[1]
        c = bike["crank"].rotation_euler[1]
        expect = (dist_fn(f) if dist_fn else speed * (f - f0) / fps) / wheel_r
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


# ---------------------------------------------------------------- loop 27: stop, foot down, wave

def braking_dist_fn(v, fps, f0, f_brake, f_halt):
    """Metres ridden at frame f: constant v until f_brake, then a linear speed ramp to 0 at f_halt."""
    T = (f_halt - f_brake) / fps
    d_b = v * (f_brake - f0) / fps

    def dist(f):
        if f <= f_brake:
            return v * (f - f0) / fps
        tau = min((f - f_brake) / fps, T)
        return d_b + v * tau - v * tau * tau / (2.0 * T)
    return dist


def _tilt_rot(deg):
    """Bike root rotation for a lean of `deg` toward the rider's left (bike +Y), about the ground line."""
    return Matrix.Rotation(-math.radians(deg), 4, "X")


def foot_down_fit(ch, lay, ankle_up=0.065):
    """Loop 27: a child's legs do not reach the road from the saddle, so for the stop she slides forward
    off the saddle and drops onto the top tube (straddle) while the bike leans a little toward the kerb.
    Searches the smallest pelvis drop (cm) at the layout's lean that lets the left leg reach the road with a
    slight knee bend. Returns (drop_m, forward_m, tilt_deg, reach_ratio, arm_location)."""
    arm = ch["rig"]
    pose = arm.pose.bones
    th, sh = pose["knee_L"], pose["ankle_L"]
    reach = th.bone.length + sh.bone.length
    gx, gy = lay.get("foot_down_xy", (-0.02, 0.30))
    tilt = lay.get("stop_tilt_deg", 8)
    loc0 = arm.location.copy()
    best = None
    for cm in range(0, int(lay.get("straddle_drop_max_cm", 35)) + 1):
        drop = cm / 100.0
        fwd = min(drop * lay.get("straddle_fwd_per_drop", 0.8), lay.get("straddle_fwd_max_m", 0.18))
        loc = loc0 + Vector((fwd, 0.0, -drop))
        to_arm = _to_arm_at(arm, loc)
        tgt = to_arm @ (_tilt_rot(tilt).inverted() @ Vector((gx, gy, ankle_up)))
        hip = th.bone.head_local     # hips are not posed: the thigh head stays at its rest place
        ratio = (tgt - hip).length / reach
        best = (drop, fwd, tilt, round(ratio, 3), loc)
        if ratio <= lay.get("knee_reach_ratio", 0.97):
            break
    arm.location = loc0
    bpy.context.view_layer.update()
    return best


def _to_arm_at(arm, loc):
    """Bike-space -> armature-space matrix with the armature object at `loc` (bike root space)."""
    arm.location = loc
    bpy.context.view_layer.update()
    return arm.matrix_basis.inverted()


def _level_foot(ft, head, to_arm, tilt_deg):
    """Foot flat on the road (world level) although the armature leans with the bike."""
    r = to_arm.to_3x3() @ _tilt_rot(tilt_deg).inverted().to_3x3() @ to_arm.inverted().to_3x3()
    ft.matrix = Matrix.Translation(head) @ (r @ ft.bone.matrix_local.to_3x3()).to_4x4()
    bpy.context.view_layer.update()


def _turn_head(pose, yaw_neck, yaw_head):
    for bn, yaw in (("neck", yaw_neck), ("head", yaw_head), ("head_top", yaw_head)):
        if bn in pose:
            pb = pose[bn]
            rz = Matrix.Rotation(math.radians(yaw), 3, "Z")
            pb.matrix = Matrix.Translation(pb.head.copy()) @ (rz @ pb.bone.matrix_local.to_3x3()).to_4x4()
            bpy.context.view_layer.update()


def _wave_arm(pose, t, hz, swing_deg):
    """Left arm up and out, forearm swinging side to side about the vertical (character rest space)."""
    sh, fa, hd = pose["elbow_L"], pose["wrist_L"], pose["hand_L"]
    root = sh.head.copy()
    u = Vector((0.75, -0.3, 0.45)).normalized()
    elbow = root + u * sh.bone.length
    _aim(sh, root, elbow - root)
    a = math.radians(12.0 + swing_deg * math.sin(2.0 * math.pi * hz * t))
    d = Vector((math.sin(a), -0.2, math.cos(a))).normalized()
    _aim(fa, fa.head.copy(), d)
    _aim(hd, hd.head.copy(), d)
    return [sh, fa, hd], math.degrees(a)


def stop_and_wave(ch, to_arm, bike, lay, f_halt, f1, fps, crank_angle, scene):
    """After the bike halts at f_halt: she slides forward off the saddle onto the top tube, the bike leans
    toward the kerb, the left foot leaves its pedal and plants on the road (the right stays on its pedal),
    she sits up, turns her head to the left (to Coco) and waves with her left hand for wave_s seconds, then
    puts it back on the grip. Returns metrics for the shot report."""
    arm = ch["rig"]
    pose = arm.pose.bones
    root_ob = bike["root"]
    ankle_up, ankle_back = 0.065, 0.035
    scene.frame_set(f_halt)
    loc0 = arm.location.copy()
    drop, fwd, tilt, ratio, loc1 = foot_down_fit(ch, lay, ankle_up)
    tm0, tm1 = f_halt - 4, f_halt + 6
    root_ob.rotation_mode = "XYZ"
    for f, deg, loc in ((tm0, 0.0, loc0), (tm1, tilt, loc1), (f1, tilt, loc1)):
        root_ob.rotation_euler = (-math.radians(deg), 0.0, 0.0)
        root_ob.keyframe_insert("rotation_euler", frame=f)
        arm.location = loc
        arm.keyframe_insert("location", frame=f)

    def frac(f):
        return min(max((f - tm0) / float(tm1 - tm0), 0.0), 1.0)
    pedals = pedal_points(bike, crank_angle)
    gx, gy = lay.get("foot_down_xy", (-0.02, 0.30))
    ground = Vector((gx, gy, ankle_up))                      # bike root parent space (world-aligned)
    unreach = 0
    start_l = pedals["L"] + Vector((-ankle_back, 0.0, ankle_up))   # bike space, before any lean
    for f in list(range(tm0, tm1 + 1)) + [f1]:
        u = frac(f)
        R = _tilt_rot(tilt * u)
        ta = _to_arm_at(arm, loc0.lerp(loc1, u))
        keyed = []
        for s, _sg in SIDES:
            th, sh, ft = pose[f"knee_{s}"], pose[f"ankle_{s}"], pose[f"toe_{s}"]
            if s == "R":
                tgt = ta @ (pedals["R"] + Vector((-ankle_back, 0.0, ankle_up)))
            else:
                p = (_tilt_rot(0.0) @ start_l).lerp(ground, u) + Vector((0.0, 0.0, 0.06 * math.sin(math.pi * u)))
                tgt = ta @ (R.inverted() @ p)
            root = th.head.copy()
            # loop 28: the pedal knee's pole turns in toward the top tube during the straddle, so the
            # right knee points forward instead of splaying out under the pinafore
            pole = Vector((0.0, -1.0, 0.35))
            if s == "R":
                pole = pole.lerp(Vector(lay.get("stop_knee_pole_R", (0.0, -1.0, 0.35))), u)
            knee, ok = _two_bone(root, tgt, th.bone.length, sh.bone.length, pole)
            unreach += 0 if ok else 1
            _aim(th, root, knee - root)
            _aim(sh, sh.head.copy(), tgt - sh.head)
            if s == "L":
                _level_foot(ft, sh.tail.copy(), ta, tilt * u)
            else:
                _rest_at(ft, sh.tail.copy())
            keyed += [th, sh, ft]
        _key(keyed, f)
    # upper body: lean held until just before the halt, then sit up and look at Coco
    _to_arm_at(arm, loc0)
    up0, _m0, lean0 = pose_upper(ch, to_arm, bike, lay)
    _key(up0, f_halt - 6)
    ta1 = _to_arm_at(arm, loc1)
    lay_up = dict(lay, rider_lean_deg=lay.get("stop_lean_deg", 6.0))
    up1, grip_miss, lean1 = pose_upper(ch, ta1, bike, lay_up)
    yaw_n, yaw_h = lay.get("look_yaw_deg", (20.0, 50.0))
    _turn_head(pose, yaw_n, yaw_h)
    f_up = tm1
    _key(up1, f_up)
    # wave: raise over 6 frames, swing, lower back to the grip over 8 frames
    hz, swing = lay.get("wave_hz", 2.0), lay.get("wave_swing_deg", 26.0)
    fw0 = f_up + 6
    fw1 = min(fw0 + int(round(lay.get("wave_s", 2.0) * fps)), f1 - 10)
    angles = []
    for f in range(fw0, fw1 + 1, 2):
        keyed, a = _wave_arm(pose, (f - fw0) / fps, hz, swing)
        angles.append(a)
        _key(keyed, f)
    _up2, grip_miss2, _l2 = pose_upper(ch, ta1, bike, lay_up)
    _turn_head(pose, yaw_n, yaw_h)
    _key([pose[b] for b in ("elbow_L", "wrist_L", "hand_L")], fw1 + 8)
    _key([pose[b] for b in ("elbow_L", "wrist_L", "hand_L")], f1)
    # planted foot: world drift and height over the hold
    drift, worst_z = 0.0, 0.0
    first = None
    for f in range(tm1, f1 + 1, 4):
        scene.frame_set(f)
        w = arm.matrix_world @ pose["ankle_L"].tail
        first = first or w.copy()
        drift = max(drift, (w - first).length * 100.0)
        worst_z = max(worst_z, abs(w.z - (root_ob.matrix_world.translation.z + ankle_up)) * 100.0)
    scene.frame_set(f_halt)
    swings = sum(1 for i in range(1, len(angles) - 1) if angles[i] > angles[i - 1] and angles[i] >= angles[i + 1])
    return {"halt_frame": f_halt, "straddle_drop_cm": round(drop * 100, 1), "straddle_forward_cm": round(fwd * 100, 1),
            "bike_tilt_deg": tilt, "leg_reach_ratio": ratio, "foot_down_unreachable": unreach,
            "foot_to_ground_cm": round(worst_z, 2), "planted_foot_slide_cm": round(drift, 2),
            "stop_lean_deg": lean1, "lean_before_deg": lean0, "grip_miss_cm_stopped": max(grip_miss, grip_miss2),
            "look_yaw_deg": [yaw_n, yaw_h], "wave_frames": [fw0, fw1], "wave_hz": hz,
            "wave_forearm_deg": [round(min(angles), 1), round(max(angles), 1)] if angles else None,
            "wave_swings": swings}
