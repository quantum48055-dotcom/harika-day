"""Standing poses for factory characters (loop 20). Functions only, data in chars/poses.json.

A set sheet names a pose in its places ("pose": "clap"); add_cast calls pose_character after the
build. Arms: each wrist goes to a target given in units of the arm's length (upper + forearm),
relative to the shoulder, and the elbow bends toward a pole; the hand follows the forearm.
Legs (half_sit): the rig drops by half_sit_m and each ankle keeps its floor spot (moved out by
feet_out_m), so the knees bend out toward the pole, as in an adavu half-sit stance.
Character rest space: forward = -Y, up = +Z, left = +X. x in the data is mirrored for R.
Loop 21: "mid": true measures the wrist target's x from the body midline (not the shoulder), so
the clap keeps each wrist on its own side; "hand_dir" aims the hand bone on its own; "mitten" adds a
flat pataka palm (fingers together, thumb tucked) bone-parented to each hand, its flat side facing
"normal"; the half-sit turns the knees out (knee_pole), draws the heels in and turns the toes out."""
import json
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

from chars.rider import _aim, _rest_at, _two_bone

SIDES = (("L", 1.0), ("R", -1.0))

POSES_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poses.json")


def load_poses():
    """Pose data lives in chars/poses.json (loop 22); keys starting with "_" are notes."""
    with open(POSES_JSON) as fh:
        return {k: v for k, v in json.load(fh).items() if not k.startswith("_")}


def mirror(v, sg):
    return Vector((v[0] * sg, v[1], v[2]))


def pose_arms(arm, arms):
    pb = arm.pose.bones
    worst, targets = 0.0, {}
    for s, sg in SIDES:
        if s not in arms:
            continue
        up, fo, hd = pb[f"elbow_{s}"], pb[f"wrist_{s}"], pb[f"hand_{s}"]
        l1, l2 = up.bone.length, fo.bone.length
        root = up.head.copy()
        target = root + mirror(arms[s]["target"], sg) * (l1 + l2)
        if arms[s].get("mid"):   # x measured from the body midline
            target.x = sg * arms[s]["target"][0] * (l1 + l2)
        elbow, _ok = _two_bone(root, target, l1, l2, mirror(arms[s]["pole"], sg))
        _aim(up, root, elbow - root)
        _aim(fo, fo.head.copy(), target - fo.head)
        hdir = mirror(arms[s]["hand_dir"], sg) if arms[s].get("hand_dir") else target - fo.head
        _aim(hd, fo.tail.copy(), hdir)
        worst = max(worst, (fo.tail - target).length * 100.0)
        targets[s] = (root.copy(), target.copy(), l1 + l2)
    return round(worst, 2), targets


def half_sit(arm, drop, out_m, knee_pole, heel_x=None, toe_out_deg=0.0):
    """Lower the rig by drop and bend the legs so each ankle stays on its floor spot (moved out, or
    drawn in to |x| = heel_x so the heels meet); the knees bend toward knee_pole, the feet turn out."""
    pb = arm.pose.bones
    rest_ankle = {s: pb[f"ankle_{s}"].tail.copy() for s, _ in SIDES}
    rest_toe_z = {s: (arm.matrix_world @ pb[f"toe_{s}"].tail).z for s, _ in SIDES}
    arm.location.z -= drop
    bpy.context.view_layer.update()
    worst, targets = 0.0, {}
    for s, sg in SIDES:
        th, sh, ft = pb[f"knee_{s}"], pb[f"ankle_{s}"], pb[f"toe_{s}"]
        target = rest_ankle[s] + Vector((sg * out_m, 0.0, drop))
        if heel_x is not None:
            target.x = sg * heel_x
        root = th.head.copy()
        knee, _ok = _two_bone(root, target, th.bone.length, sh.bone.length, mirror(knee_pole, sg))
        _aim(th, root, knee - root)
        _aim(sh, sh.head.copy(), target - sh.head)
        turn = Matrix.Rotation(math.radians(sg * toe_out_deg), 3, "Z")
        ft.matrix = Matrix.Translation(sh.tail.copy()) @ (turn @ ft.bone.matrix_local.to_3x3()).to_4x4()
        bpy.context.view_layer.update()
        worst = max(worst, (sh.tail - target).length * 100.0)
        targets[s] = (root.copy(), target.copy(), th.bone.length + sh.bone.length, rest_toe_z[s])
    return round(worst, 2), targets


def sit_legs(arm, sit):
    """Loop 32: seated legs. Each thigh (knee_*) and shin (ankle_*) bone is aimed along a direction
    in rest space (x toward the character's own side, mirrored for R); the foot keeps its rest
    orientation turned by foot_pitch_deg about x. The hips stay where they are; add_cast puts them
    on the seat (seat_z)."""
    pb = arm.pose.bones
    out = {}
    for s, sg in SIDES:
        th, sh, ft = pb[f"knee_{s}"], pb[f"ankle_{s}"], pb[f"toe_{s}"]
        _aim(th, th.head.copy(), mirror(sit["thigh"], sg))
        _aim(sh, th.tail.copy(), mirror(sit["shin"], sg))
        pitch = Matrix.Rotation(math.radians(sit.get("foot_pitch_deg", 0.0)), 3, "X")
        ft.matrix = Matrix.Translation(sh.tail.copy()) @ (pitch @ ft.bone.matrix_local.to_3x3()).to_4x4()
        bpy.context.view_layer.update()
        out[s] = [round(v, 3) for v in sh.tail]
    return out


def limb_residuals(arm, arm_targets, leg_targets):
    """Loop 23: IK error measured after the final depsgraph update from the posed bone tails, not
    from the solver's own numbers. Per limb: max of (end-bone tail to its target, gap between the
    upper bone's tail and the lower bone's head); bend angle at the elbow/knee (0 = straight); reach
    = target distance / chain length (> 1 means the solver had to clamp). Feet also report how far
    the toe tip left its rest floor height (world z, cm)."""
    bpy.context.view_layer.update()
    pb = arm.pose.bones
    out = {"hand_ik_cm": 0.0, "foot_ik_cm": 0.0, "elbow_bend_deg": {}, "knee_bend_deg": {}, "reach": {},
           "toe_floor_cm": {}}
    for kind, tgts, names in (("hand", arm_targets, ("elbow", "wrist")), ("foot", leg_targets, ("knee", "ankle"))):
        for s, tg in tgts.items():
            up, lo = pb[f"{names[0]}_{s}"], pb[f"{names[1]}_{s}"]
            root, target, length = tg[0], tg[1], tg[2]
            err = max((lo.tail - target).length, (up.tail - lo.head).length, (up.head - root).length) * 100.0
            out[f"{kind}_ik_cm"] = max(out[f"{kind}_ik_cm"], err)
            bend = math.degrees((up.tail - up.head).angle(lo.tail - lo.head))
            out["elbow_bend_deg" if kind == "hand" else "knee_bend_deg"][s] = round(bend, 1)
            out["reach"][f"{kind}_{s}"] = round((target - root).length / length, 3)
            if kind == "foot":
                out["toe_floor_cm"][s] = round(((arm.matrix_world @ pb[f"toe_{s}"].tail).z - tg[3]) * 100.0, 3)
    out["hand_ik_cm"] = round(out["hand_ik_cm"], 4)
    out["foot_ik_cm"] = round(out["foot_ik_cm"], 4)
    out["limits_ok"] = all(0.0 <= b <= 150.0 for b in out["elbow_bend_deg"].values()) and \
        all(0.0 <= b <= 150.0 for b in out["knee_bend_deg"].values()) and all(r <= 1.0 for r in out["reach"].values())
    return out


def pataka_mesh(bm, half, thumb_x):
    """Pataka hand in local space (loop 22): x across the hand, y along the fingers (centre at 0),
    z through the palm. A palm block, four straight fingers side by side with hairline splits and
    square, slightly rounded tips (middle finger longest), and a thumb laid along the palm edge on
    the thumb_x side (-1 / +1), so the hand reads as a hand, not a paddle."""
    hw, hl, ht = half
    palm_l = hl * 1.05
    y0 = -hl
    pieces = [((2 * hw, palm_l, 2 * ht), (0.0, y0 + palm_l / 2, 0.0), 0.0)]
    gap = hw * 0.05
    fw = (2 * hw - 3 * gap) / 4
    finger_l = 2 * hl - palm_l
    for i, frac in enumerate((0.84, 1.0, 0.95, 0.78)):   # index (thumb side) .. little finger
        x = thumb_x * (hw - fw / 2 - i * (fw + gap))
        fl = finger_l * frac + ht
        pieces.append(((fw, fl, 2 * ht * 0.86), (x, y0 + palm_l - ht + fl / 2, 0.0), 0.0))
    tl = palm_l * 0.62
    pieces.append(((hw * 0.5, tl, 2 * ht * 0.8), (thumb_x * hw * 1.02, y0 + palm_l * 0.42, ht * 0.25),
                   thumb_x * -0.22))
    for size, loc, rz in pieces:
        res = bmesh.ops.create_cube(bm, size=1.0)
        vs = res["verts"]
        bmesh.ops.scale(bm, vec=Vector(size), verts=vs)
        edges = list({e for v in vs for e in v.link_edges})
        try:
            bmesh.ops.bevel(bm, geom=vs + edges, offset=min(size) * 0.4, offset_type="OFFSET", segments=3,
                            profile=0.5, affect="EDGES")
        except (TypeError, ValueError):
            pass
        vs = [v for v in bm.verts if not v.tag]
        for v in vs:
            v.tag = True
        bmesh.ops.rotate(bm, cent=Vector((0, 0, 0)), matrix=Matrix.Rotation(rz, 3, "Z"), verts=vs)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=vs)
    for v in bm.verts:
        v.tag = False


def add_mittens(ch, spec):
    """Pataka hand on each hand bone (loop 21 flat palm, loop 22 fingers + thumb): long along the
    hand bone, thin along `normal` (character space, mirrored for R), in the body's skin material,
    bone-parented to hand_X. Returns centre (armature space), unit normal and half thickness."""
    from chars.faces import parent_to_bone
    arm, body = ch["rig"], ch["body"]
    pb = arm.pose.bones
    k = ch["report"].get("scale_applied", 1.0)
    half = spec.get("half_m", [0.038, 0.056, 0.014])   # width, length, thickness (loop 22: shorter)
    coll = body.users_collection[0]
    mat = body.data.materials[0] if body.data.materials else None
    out = {}
    for s, sg in SIDES:
        hd = pb[f"hand_{s}"]
        yax = (hd.tail - hd.head).normalized()
        n = mirror(spec["normal"], sg)
        zax = (n - yax * n.dot(yax)).normalized()
        xax = yax.cross(zax)
        rot = Matrix((xax, yax, zax)).transposed()
        centre = hd.tail + yax * spec.get("ahead_m", 0.035) * k
        me = bpy.data.meshes.new(f"mitten_{s}")
        bm = bmesh.new()
        pataka_mesh(bm, [h * k for h in half], -sg)   # thumb on the -x side for L, +x for R
        bm.to_mesh(me)
        bm.free()
        for poly in me.polygons:
            poly.use_smooth = True
        ob = bpy.data.objects.new(f"{body.name}_mitten_{s}", me)
        if hasattr(ob, "lineart"):   # outline only: no ink where fingers meet the palm
            ob.lineart.usage = "NO_INTERSECTION"
        coll.objects.link(ob)
        if mat:
            ob.data.materials.append(mat)
        world = arm.matrix_world @ Matrix.Translation(centre) @ rot.to_4x4()
        parent_to_bone(ob, arm, f"hand_{s}", world)
        out[s] = {"centre": [round(v, 3) for v in centre], "normal": [round(v, 3) for v in zax],
                  "half_t": round(half[2] * k, 4)}
    return out


def palm_gap_m(mittens):
    """Surface-to-surface gap between the two palms along the L palm normal (0 when touching)."""
    cl, cr = Vector(mittens["L"]["centre"]), Vector(mittens["R"]["centre"])
    n = Vector(mittens["L"]["normal"])
    along = abs((cr - cl).dot(n))
    return round(max(0.0, along - mittens["L"]["half_t"] - mittens["R"]["half_t"]), 3)


def pose_metrics(arm, spec):
    """Numbers the Evaluator checks (armature space, metres / degrees)."""
    pb = arm.pose.bones
    m = {}
    if spec.get("half_sit_m"):
        yaw = []
        for s, sg in SIDES:
            th = pb[f"knee_{s}"]
            d = th.tail - th.head
            yaw.append(round(math.degrees(math.atan2(abs(d.x), -d.y)), 1))
        m["thigh_yaw_out_deg"] = yaw
        m["heel_gap_m"] = round((pb["ankle_L"].tail - pb["ankle_R"].tail).length, 3)
        m["toe_out_deg"] = [round(math.degrees(math.atan2(abs((pb[f"toe_{s}"].tail - pb[f"toe_{s}"].head).x),
                                                         -(pb[f"toe_{s}"].tail - pb[f"toe_{s}"].head).y)), 1)
                            for s, _ in SIDES]
        sp = pb["chest"].tail - pb["spine"].head
        m["torso_tilt_deg"] = round(math.degrees(sp.angle(Vector((0, 0, 1)))), 1)
    wl, wr = pb["wrist_L"].tail, pb["wrist_R"].tail
    m["wrist_x_m"] = [round(wl.x, 3), round(wr.x, 3)]
    m["hand_tip_gap_m"] = round((pb["hand_L"].tail - pb["hand_R"].tail).length, 3)
    m["wrist_break_deg"] = [round(math.degrees((pb[f"wrist_{s}"].tail - pb[f"wrist_{s}"].head).angle(
        pb[f"hand_{s}"].tail - pb[f"hand_{s}"].head)), 1) for s, _ in SIDES]
    return m


def pose_character(ch, name):
    """Apply a named pose to a factory character dict (rig in ch["rig"]). Returns a small report."""
    spec = load_poses()[name]
    arm = ch["rig"]
    for p in arm.pose.bones:
        p.rotation_mode = "QUATERNION"
    rep = {"pose": name}
    legs = {}
    if spec.get("half_sit_m"):
        _solver, legs = half_sit(arm, spec["half_sit_m"], spec.get("feet_out_m", 0.0), spec["knee_pole"],
                                 spec.get("heel_x_m"), spec.get("toe_out_deg", 0.0))
        rep["drop_m"] = spec["half_sit_m"]
    if spec.get("sit"):
        rep["sit_ankles"] = sit_legs(arm, spec["sit"])
    _solver, arms = pose_arms(arm, spec["arms"])
    if spec.get("mitten"):
        rep["mittens"] = add_mittens(ch, spec["mitten"])
    rep["metrics"] = pose_metrics(arm, spec)
    res = limb_residuals(arm, arms, legs)   # loop 23: measured after the mittens and the last update
    rep["hand_ik_cm"] = res.pop("hand_ik_cm")
    if legs:
        rep["foot_ik_cm"] = res.pop("foot_ik_cm")
    else:
        res.pop("foot_ik_cm")
        for k in ("knee_bend_deg", "toe_floor_cm"):
            res.pop(k)
    rep["ik"] = res
    if spec.get("mitten") and abs(spec["mitten"]["normal"][0]) > 0.5:   # palms face each other (clap)
        rep["metrics"]["palm_gap_m"] = palm_gap_m(rep["mittens"])
    return rep
