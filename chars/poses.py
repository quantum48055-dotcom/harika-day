"""Standing poses for factory characters (loop 20). Functions only, data in POSES.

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
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from chars.rider import _aim, _rest_at, _two_bone

SIDES = (("L", 1.0), ("R", -1.0))

# target / pole: [x, y, z] with x towards the character's own side (mirrored for R)
ARMS_DOWN = {"target": [0.24, 0.02, -0.9], "pole": [0.2, 1.0, 0.0]}
POSES = {
    "arms_down": {"arms": {"L": ARMS_DOWN, "R": ARMS_DOWN}},
    "hands_behind": {"arms": {"L": {"target": [0.05, 0.42, -0.78], "pole": [0.8, 0.4, 0.0]},
                              "R": {"target": [0.05, 0.42, -0.78], "pole": [0.8, 0.4, 0.0]}}},
    "hand_raised": {"arms": {"L": ARMS_DOWN, "R": {"target": [0.22, -0.12, 0.92], "pole": [1.0, 0.3, 0.0]}}},
    "hands_on_hips": {"arms": {"L": {"target": [0.12, 0.08, -0.62], "pole": [1.0, 0.3, 0.0]},
                               "R": {"target": [0.12, 0.08, -0.62], "pole": [1.0, 0.3, 0.0]}}},
    # loop 21: wrists in front of the chest, each on its own side; palms meet at the midline
    "clap": {"arms": {s: {"target": [0.15, -0.55, -0.15], "mid": True, "pole": [1.0, 0.2, -0.6],
                          "hand_dir": [-0.25, -0.55, 0.8]} for s in ("L", "R")},
             "mitten": {"normal": [-1.0, 0.0, 0.0]}},
    "clap_open": {"arms": {s: {"target": [0.45, -0.55, -0.12], "mid": True, "pole": [1.0, 0.2, -0.6],
                               "hand_dir": [0.0, -0.55, 0.85]} for s in ("L", "R")},
                  "mitten": {"normal": [-1.0, 0.0, 0.0]}},
    "draw_reach": {"arms": {"L": ARMS_DOWN, "R": {"target": [0.02, -0.72, -0.55], "pole": [0.6, 0.5, -0.4]}}},
    # adavu half-sit (aramandi): arms out in one straight line at shoulder height, flat pataka hands
    # facing front; knees turned out to the sides, heels together, toes out, torso upright (loop 21)
    "adavu_stance": {"arms": {"L": {"target": [0.98, -0.02, 0.0], "pole": [0.0, 1.0, 0.0]},
                              "R": {"target": [0.98, -0.02, 0.0], "pole": [0.0, 1.0, 0.0]}},
                     "mitten": {"normal": [0.0, -1.0, 0.0]},
                     "half_sit_m": 0.135, "heel_x_m": 0.055, "knee_pole": [1.0, -0.3, 0.0], "toe_out_deg": 48},
}


def mirror(v, sg):
    return Vector((v[0] * sg, v[1], v[2]))


def pose_arms(arm, arms):
    pb = arm.pose.bones
    worst = 0.0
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
    return round(worst, 2)


def half_sit(arm, drop, out_m, knee_pole, heel_x=None, toe_out_deg=0.0):
    """Lower the rig by drop and bend the legs so each ankle stays on its floor spot (moved out, or
    drawn in to |x| = heel_x so the heels meet); the knees bend toward knee_pole, the feet turn out."""
    pb = arm.pose.bones
    rest_ankle = {s: pb[f"ankle_{s}"].tail.copy() for s, _ in SIDES}
    arm.location.z -= drop
    bpy.context.view_layer.update()
    worst = 0.0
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
    return round(worst, 2)


def add_mittens(ch, spec):
    """Flat pataka palm on each hand: an ellipsoid long along the hand bone, thin along `normal`
    (character space, mirrored for R), in the body's skin material, bone-parented to hand_X."""
    from chars.faces import parent_to_bone
    arm, body = ch["rig"], ch["body"]
    pb = arm.pose.bones
    k = ch["report"].get("scale_applied", 1.0)
    half = spec.get("half_m", [0.04, 0.068, 0.016])   # width, length, thickness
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
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1.0)
        bmesh.ops.scale(bm, vec=Vector(half) * k, verts=bm.verts)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(f"{body.name}_mitten_{s}", me)
        coll.objects.link(ob)
        if mat:
            ob.data.materials.append(mat)
        world = arm.matrix_world @ Matrix.Translation(centre) @ rot.to_4x4()
        parent_to_bone(ob, arm, f"hand_{s}", world)
        out[s] = [round(v, 3) for v in centre]
    return out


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
    return m


def pose_character(ch, name):
    """Apply a named pose to a factory character dict (rig in ch["rig"]). Returns a small report."""
    spec = POSES[name]
    arm = ch["rig"]
    for p in arm.pose.bones:
        p.rotation_mode = "QUATERNION"
    rep = {"pose": name}
    if spec.get("half_sit_m"):
        rep["foot_ik_cm"] = half_sit(arm, spec["half_sit_m"], spec.get("feet_out_m", 0.0), spec["knee_pole"],
                                     spec.get("heel_x_m"), spec.get("toe_out_deg", 0.0))
        rep["drop_m"] = spec["half_sit_m"]
    rep["hand_ik_cm"] = pose_arms(arm, spec["arms"])
    if spec.get("mitten"):
        rep["mittens"] = add_mittens(ch, spec["mitten"])
    rep["metrics"] = pose_metrics(arm, spec)
    return rep
