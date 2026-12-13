"""Faces for factory characters: eyeballs with iris/pupil/highlight, eyelids with a "blink" shape
key, brows (raise / furrow keys), mouth with visemes (A, I, U, E, O, smile), nose, cheeks, and a
look-at target that both eyes Damped-Track. Every part hangs off the head bone, so the face follows
the rig. Driven by the "face" block of chars/skeletons/<name>.json (angles on the head ellipsoid,
sizes as fractions of the head radius). Functions only, bmesh only, no bpy.ops.
Loop 5 (P1)."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

VISEMES = ("A", "I", "U", "E", "O", "smile")


def head_frame(sk, k, lo_raw):
    """Head ellipsoid in final (scaled) coordinates: centre, radius, per-axis scale."""
    hb = sk["head_ball"]
    cx, cy, cz = hb["center"]
    return {"c": Vector((cx * k, cy * k, (cz - lo_raw) * k)), "R": hb["radius"] * k,
            "s": Vector(hb.get("scale", (1, 1, 1)))}


def head_dir(az_deg, el_deg):
    """Unit direction on the head: az + = character's left (+X), el + = up, front = -Y."""
    az, el = math.radians(az_deg), math.radians(el_deg)
    return Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))


def surface_point(hf, az_deg, el_deg, lift=0.0):
    d = head_dir(az_deg, el_deg)
    p = hf["c"] + Vector((d.x * hf["s"].x, d.y * hf["s"].y, d.z * hf["s"].z)) * hf["R"]
    n = Vector((d.x / hf["s"].x, d.y / hf["s"].y, d.z / hf["s"].z)).normalized()
    return p + n * lift, n


def _mesh_object(name, verts, faces, mat, coll):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for p in me.polygons:
        p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def _cap(name, radius, deg, mat, coll, seg=24, rings=16):
    """Spherical cap facing -Y (the eye's front), half-angle deg, centred on the origin."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=radius)
    cut = -radius * math.cos(math.radians(deg))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > cut + 1e-6], context="VERTS")
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"),
                     verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def _sphere(name, radius, mat, coll, scale=(1, 1, 1), seg=16, rings=10):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=radius)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def parent_to_bone(ob, arm, bone, world):
    """Bone-parent keeping a world matrix (no operator)."""
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = world


def no_ink(ob, usage="EXCLUDE"):
    """Keep small face shapes out of Line Art: at medium/wide shot distances the ink would swamp
    them. OCCLUSION_ONLY parts still hide lines behind them (closed lids hide the eye outline)."""
    if hasattr(ob, "lineart"):
        ob.lineart.usage = usage


def lid_verts(center, radius, phi_max_deg, nu=13, nv=7, lam_deg=105.0):
    """Upper lid patch on a sphere around an eye: polar angle 0 (top) .. phi_max toward the
    front, azimuth -lam..lam around the front. Same topology for every phi_max (shape keys)."""
    out = []
    for j in range(nv):
        phi = math.radians(phi_max_deg) * j / (nv - 1)
        for i in range(nu):
            lam = math.radians(-lam_deg + 2 * lam_deg * i / (nu - 1))
            out.append(center + Vector((math.sin(phi) * math.sin(lam), -math.sin(phi) * math.cos(lam),
                                        math.cos(phi))) * radius)
    return out


def grid_faces(nu, nv, base=0):
    return [(base + j * nu + i, base + j * nu + i + 1, base + (j + 1) * nu + i + 1, base + (j + 1) * nu + i)
            for j in range(nv - 1) for i in range(nu - 1)]


def build_eyes(hf, fc, arm, bone, mats, coll, name):
    e = fc["eye"]
    re = e["radius_R"] * hf["R"]
    pivots, parts = [], []
    lids_basis, lids_blink, faces, edge_faces = [], [], [], []
    nu, nv = 13, 7
    for side, sgn in (("L", 1), ("R", -1)):
        surf, nrm = surface_point(hf, sgn * e["az"], e["el"])
        center = surf - nrm * re * (1.0 - e["protrude"])
        piv = bpy.data.objects.new(f"{name}_eye_{side}", None)
        piv.empty_display_size = re
        coll.objects.link(piv)
        # pivot -Y looks along the surface normal so the iris sits where the eye faces
        rot = (-nrm).to_track_quat("-Y", "Z").to_matrix().to_4x4()
        parent_to_bone(piv, arm, bone, Matrix.Translation(center) @ rot)
        white = _sphere(f"{name}_eyeball_{side}", re, mats["eye_white"], coll, seg=24, rings=14)
        iris = _cap(f"{name}_iris_{side}", re * 1.015, e["iris_deg"], mats["iris"], coll)
        pupil = _cap(f"{name}_pupil_{side}", re * 1.03, e["pupil_deg"], mats["pupil"], coll)
        hl = _sphere(f"{name}_eye_hl_{side}", re * e.get("highlight_radius", 0.14), mats["eye_white"], coll, seg=10, rings=6)
        hl.location = Vector(e["highlight"]).normalized() * re * e.get("highlight_dist", 0.97)
        hl.location.x *= sgn
        no_ink(hl)
        no_ink(white, "OCCLUSION_ONLY")   # a faces_inner (thinner) Line Art pass comes later
        no_ink(pupil, "OCCLUSION_ONLY")
        no_ink(iris, "OCCLUSION_ONLY")
        for ob in (white, iris, pupil, hl):
            ob.parent = piv
        base = len(lids_basis)
        lids_basis += lid_verts(center, re * e.get("lid_radius", 1.16), e["lid_open_deg"], nu, nv)
        lids_blink += lid_verts(center, re * e.get("lid_radius", 1.16), e["lid_blink_deg"], nu, nv)
        faces += grid_faces(nu, nv, base)
        # loop 9: dark lid-edge (lash) strip just outside the lid's lower edge. Zero width while
        # open (both rows at the open edge, so nothing renders); edge_deg wide when closed.
        if mats.get("lid_edge") is not None:
            # loop 10: lifted off the lid (lid_edge_offset, was 1.006: z-fight stipple) and
            # drooping toward the middle (lid_edge_droop_deg) so the closed lash line curves
            rr = re * e.get("lid_radius", 1.16) * e.get("lid_edge_offset", 1.006)
            p0, p1 = e.get("lid_edge_phi_deg", [e["lid_blink_deg"] - 10.0, e["lid_blink_deg"]])
            lam_max = e.get("lid_edge_lam_deg", 80.0)
            droop = e.get("lid_edge_droop_deg", 0.0)
            sb = len(lids_basis)
            for row in range(2):
                lids_basis += lid_verts(center, rr, e["lid_open_deg"], nu, 2)[nu:]
                ph = p1 if row else p0
                for i in range(nu):
                    lam = math.radians(-lam_max + 2 * lam_max * i / (nu - 1))
                    cmax = math.cos(math.radians(lam_max))
                    phi = math.radians(ph + droop * (math.cos(lam) - cmax) / max(1e-6, 1.0 - cmax))
                    lids_blink.append(center + Vector((math.sin(phi) * math.sin(lam), -math.sin(phi) * math.cos(lam),
                                                       math.cos(phi))) * rr)
            edge_faces += grid_faces(nu, 2, sb)
        pivots.append(piv)
        parts += [white, iris, pupil, hl]
    lids = _mesh_object(f"{name}_lids", lids_basis, faces + edge_faces, mats["lid"], coll)
    if edge_faces:
        lids.data.materials.append(mats["lid_edge"])
        for p in lids.data.polygons[len(faces):]:
            p.material_index = 1
            p.use_smooth = False
    lids.shape_key_add(name="Basis", from_mix=False)
    kb = lids.shape_key_add(name="blink", from_mix=False)
    kb.value = 0.0          # new keys are not guaranteed to start at 0 (5.3 starts them at 1)
    for v, co in zip(kb.data, lids_blink):
        v.co = co
    no_ink(lids, "OCCLUSION_ONLY")
    world = lids.matrix_world.copy()
    parent_to_bone(lids, arm, bone, world)
    return pivots, parts, lids, re


def brow_strip(hf, b, az0, el0, sgn, mode):
    """Arched strip over one eye. mode: rest | raise | furrow. Returns 2 x n verts."""
    n, out_top, out_bot = 7, [], []
    half = b["half_span_deg"]
    w = b["width_R"] * hf["R"]
    for i in range(n):
        t = -1 + 2 * i / (n - 1)                # -1 inner .. +1 outer
        az = sgn * (az0 + t * half)
        el = el0 + b["arch_deg"] * (1 - t * t)
        if mode == "raise":
            el += b["raise_deg"]
        elif mode == "furrow":
            el += -b["furrow_deg"] * (1 - t) / 2 + b["furrow_deg"] * 0.3 * (1 + t) / 2
        p, nrm = surface_point(hf, az, el, lift=0.004)
        up = Vector((0, 0, 1)) - nrm * nrm.z
        up.normalize()
        taper = 1.0 - 0.45 * abs(t) ** 2
        out_top.append(p + up * w * 0.5 * taper)
        out_bot.append(p - up * w * 0.5 * taper)
    return out_top + out_bot, n


def build_brows(hf, fc, arm, bone, mats, coll, name):
    e, b = fc["eye"], fc["brow"]
    el0 = e["el"] + b["el_above_eye"]
    shapes = {}
    for mode in ("rest", "raise", "furrow"):
        vs, faces = [], []
        for sgn in (1, -1):
            strip, n = brow_strip(hf, b, e["az"], el0, sgn, mode)
            base = len(vs)
            vs += strip
            faces += [(base + i, base + i + 1, base + n + i + 1, base + n + i) for i in range(n - 1)]
        shapes[mode] = (vs, faces)
    vs, faces = shapes["rest"]
    brows = _mesh_object(f"{name}_brows", vs, faces, mats["brow"], coll)
    brows.shape_key_add(name="Basis", from_mix=False)
    for mode in ("raise", "furrow"):
        kb = brows.shape_key_add(name=f"brow_{mode}", from_mix=False)
        kb.value = 0.0
        for v, co in zip(kb.data, shapes[mode][0]):
            v.co = co
    no_ink(brows, "OCCLUSION_ONLY")
    parent_to_bone(brows, arm, bone, brows.matrix_world.copy())
    return brows


def mouth_verts(hf, m, shape, n=24):
    """Fan: centre + n rim points. shape = [half_width_R, half_height_R, upturn_R, top_frac]."""
    R = hf["R"]
    hw, hh, up, top = shape[0] * R, shape[1] * R, shape[2] * R, shape[3]
    verts = []
    centre_v = up * 0.35
    pts = [(0.0, centre_v)]
    for i in range(n):
        t = 2 * math.pi * i / n
        u = hw * math.cos(t)
        s = math.sin(t)
        v = hh * s * (top if s > 0 else 1.0) + up * (u / max(hw, 1e-6)) ** 2
        pts.append((u, v))
    for u, v in pts:
        p, _n = surface_point(hf, math.degrees(u / R), m["el"] + math.degrees(v / R), lift=0.003)
        verts.append(p)
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return verts, faces


def build_mouth(hf, fc, arm, bone, mats, coll, name):
    m = fc["mouth"]
    vis = m["visemes"]
    vs, faces = mouth_verts(hf, m, vis["rest"])
    mouth = _mesh_object(f"{name}_mouth", vs, faces, mats["mouth"], coll)
    mouth.shape_key_add(name="Basis", from_mix=False)
    for key in VISEMES:
        kb = mouth.shape_key_add(name=key, from_mix=False)
        kb.value = 0.0
        for v, co in zip(kb.data, mouth_verts(hf, m, vis[key])[0]):
            v.co = co
    no_ink(mouth, "OCCLUSION_ONLY")
    parent_to_bone(mouth, arm, bone, mouth.matrix_world.copy())
    return mouth


def build_face(ch, sk, k, lo_raw, mat_fn, coll):
    """Adds the face to a built character. Returns the report block."""
    fc = sk.get("face")
    if not fc or not sk.get("head_ball"):
        return None
    name, arm = sk["name"], ch["rig"]
    bone = sk["head_ball"]["joint"]
    pal_names = fc["materials"]
    mats = {key: (mat_fn(mname, None) if mat_fn else None) for key, mname in pal_names.items()}
    hf = head_frame(sk, k, lo_raw)
    pivots, eye_parts, lids, re = build_eyes(hf, fc, arm, bone, mats, coll, name)
    brows = build_brows(hf, fc, arm, bone, mats, coll, name)
    mouth = build_mouth(hf, fc, arm, bone, mats, coll, name)
    nose_p, nose_n = surface_point(hf, 0, fc["nose"]["el"])
    nr = fc["nose"]["radius_R"] * hf["R"]
    nose = _sphere(f"{name}_nose", nr, mats["nose"], coll, scale=(1.0, 0.8, 0.8))
    no_ink(nose, "OCCLUSION_ONLY")
    parent_to_bone(nose, arm, bone, Matrix.Translation(nose_p - nose_n * nr * 0.35))
    cheeks = []
    for sgn, side in ((1, "L"), (-1, "R")):
        cp, cn = surface_point(hf, sgn * fc["cheeks"]["az"], fc["cheeks"]["el"])
        cr = fc["cheeks"]["radius_R"] * hf["R"]
        ck = _sphere(f"{name}_cheek_{side}", cr, mats["blush"], coll, scale=(1.0, 1.0, 0.55))
        rot = (-cn).to_track_quat("-Y", "Z").to_matrix().to_4x4()
        # flatten along the normal: local Y squashed, centre just under the skin
        ck.scale = (1.0, 0.18, 1.0)
        parent_to_bone(ck, arm, bone, Matrix.Translation(cp - cn * cr * 0.12) @ rot @ Matrix.Diagonal((1, 0.18, 1, 1)))
        no_ink(ck)
        cheeks.append(ck)
    # look-at controller: an empty in front of the face, child of the head bone
    tgt = bpy.data.objects.new(f"{name}_look_target", None)
    tgt.empty_display_size = 0.05
    coll.objects.link(tgt)
    front, _n = surface_point(hf, 0, fc["eye"]["el"])
    parent_to_bone(tgt, arm, bone, Matrix.Translation(front + Vector((0, -fc["look_target_m"], 0))))
    for piv in pivots:
        con = piv.constraints.new("DAMPED_TRACK")
        con.target = tgt
        con.track_axis = "TRACK_NEGATIVE_Y"
    bpy.context.view_layer.update()
    parts = pivots + eye_parts + [lids, brows, mouth, nose] + cheeks
    face_objs = [o for o in parts if o.type == "MESH"]
    bone_parented = all(_under_bone(o, arm, bone) for o in parts)
    return {"objects": {"eye_pivots": [p.name for p in pivots], "lids": lids.name, "brows": brows.name,
                        "mouth": mouth.name, "nose": nose.name, "cheeks": [c.name for c in cheeks],
                        "look_target": tgt.name},
            "parts": sorted({o.name.split("_", 1)[1].rsplit("_", 1)[0] if o.name.endswith(("_L", "_R"))
                             else o.name.split("_", 1)[1] for o in face_objs}),
            "shape_keys": {"lids": [kb.name for kb in lids.data.shape_keys.key_blocks[1:]],
                           "brows": [kb.name for kb in brows.data.shape_keys.key_blocks[1:]],
                           "mouth": [kb.name for kb in mouth.data.shape_keys.key_blocks[1:]]},
            "look_at": {"target": tgt.name, "constrained": [p.name for p in pivots
                                                            if any(c.type == "DAMPED_TRACK" and c.target == tgt
                                                                   for c in p.constraints)]},
            "line_art_usage": {o.name: getattr(getattr(o, "lineart", None), "usage", "n/a") for o in face_objs},
            "shape_key_values_at_rest": {o.name: [round(kb.value, 3) for kb in o.data.shape_keys.key_blocks[1:]]
                                         for o in (lids, brows, mouth)},
            "all_on_head_bone": bone_parented, "head_bone": bone, "eye_radius_m": round(re, 4),
            "face_tris": sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in face_objs),
            "_handles": {"lids": lids, "brows": brows, "mouth": mouth, "target": tgt}}


def _under_bone(ob, arm, bone):
    p = ob
    while p is not None:
        if p.parent == arm and p.parent_type == "BONE" and p.parent_bone == bone:
            return True
        p = p.parent
    return False


def set_expression(face, expr):
    """expr: {"blink": 0..1, "A": .., "smile": .., "brow_raise": .., "look": (x, z) metres}."""
    h = face["_handles"]
    for ob in (h["lids"], h["brows"], h["mouth"]):
        for kb in ob.data.shape_keys.key_blocks[1:]:
            kb.value = float(expr.get(kb.name, 0.0))
    tgt = h["target"]
    if "_rest" not in face:
        face["_rest"] = tgt.matrix_world.copy()
    lx, lz = expr.get("look", (0.0, 0.0))
    tgt.matrix_world = Matrix.Translation((lx, 0.0, lz)) @ face["_rest"]
    bpy.context.view_layer.update()
