"""Character factory: skeleton JSON (joints + radii) -> Skin modifier -> smoothing -> Skin
"Create Armature" -> auto weights. One factory builds every character from chars/skeletons/*.json.
Usage (headless): xvfb-run -a python3 chars/factory.py harika [--turnaround] [--expressions] [--outfit home|school] [--helmet] [--save out.blend]
Writes chars/out/<name>_report.json (+ <name>_turnaround.png with --turnaround).
Functions only; guards API differences with bpy.app.version."""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy  # noqa: E402

OUT = os.path.join(ROOT, "chars", "out")


def load_skeleton(name):
    with open(os.path.join(ROOT, "chars", "skeletons", f"{name}.json")) as fh:
        sk = json.load(fh)
    joints = dict(sk["joints"])
    for jl in sk.get("mirror", []):
        j = joints[jl]
        par = j["parent"]
        par_r = par[:-2] + "_R" if par and par.endswith("_L") else par
        x, y, z = j["pos"]
        joints[jl[:-2] + "_R"] = {"pos": [-x, y, z], "radius": list(j["radius"]), "parent": par_r}
    sk["joints"] = joints
    return sk


def ordered_joints(joints):
    """Parents before children, deterministic (sorted by name within a depth)."""
    order, done = [], set()
    while len(order) < len(joints):
        for name in sorted(joints):
            if name in done:
                continue
            par = joints[name]["parent"]
            if par is None or par in done:
                order.append(name)
                done.add(name)
    return order


def skeleton_mesh(sk, coll):
    """One vertex per joint, one edge per parent link; Skin radii + root on the root joint."""
    names = ordered_joints(sk["joints"])
    idx = {n: i for i, n in enumerate(names)}
    verts = [tuple(sk["joints"][n]["pos"]) for n in names]
    edges = [(idx[sk["joints"][n]["parent"]], idx[n]) for n in names if sk["joints"][n]["parent"]]
    me = bpy.data.meshes.new(f"{sk['name']}_skel")
    me.from_pydata(verts, edges, [])
    ob = bpy.data.objects.new(f"{sk['name']}_skel", me)
    coll.objects.link(ob)
    skin = ob.modifiers.new("Skin", "SKIN")
    skin.use_smooth_shade = True
    sv = me.skin_vertices[0].data
    for n, i in idx.items():
        sv[i].radius = tuple(sk["joints"][n]["radius"])
        sv[i].use_root = sk["joints"][n]["parent"] is None
    return ob, names


def ctx(ob, selected=None):
    sel = selected or [ob]
    return bpy.context.temp_override(object=ob, active_object=ob, selected_objects=sel,
                                     selected_editable_objects=sel)


def evaluated_copy(ob, name, coll):
    """Apply Skin + Subsurf by evaluating into a new mesh (no operator context needed)."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    me.name = name
    body = bpy.data.objects.new(name, me)
    coll.objects.link(body)
    for p in me.polygons:
        p.use_smooth = True
    return body


def add_head_ball(body, sk):
    """Append a UV-sphere head (bmesh) to the body mesh before scaling; returns its vertex ids."""
    import bmesh
    hb = sk.get("head_ball")
    if not hb:
        return []
    bm = bmesh.new()
    bm.from_mesh(body.data)
    n0 = len(bm.verts)
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=hb["radius"])
    bm.verts.ensure_lookup_table()
    sx, sy, sz = hb.get("scale", (1, 1, 1))
    cx, cy, cz = hb["center"]
    new = bm.verts[n0:]
    for v in new:
        v.co = (v.co.x * sx + cx, v.co.y * sy + cy, v.co.z * sz + cz)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(body.data)
    bm.free()
    return list(range(n0, len(body.data.vertices)))


def bbox_z(ob):
    zs = [v.co.z for v in ob.data.vertices]
    return min(zs), max(zs)


def scale_to_height(body, skel, height):
    lo, hi = bbox_z(body)
    k = height / (hi - lo)
    for ob in (body, skel):
        for v in ob.data.vertices:
            v.co = (v.co.x * k, v.co.y * k, (v.co.z - lo) * k)
    rad = skel.data.skin_vertices[0].data
    for r in rad:
        r.radius = (r.radius[0] * k, r.radius[1] * k)
    return k, lo


def chin_z(body, sk, k, lo_raw):
    """Chin = narrowest horizontal slice of the body between the neck and head joints (the
    head's lower edge), measured on the final mesh; heads_tall = height / (top - chin)."""
    j = sk["joints"]
    z0 = (j["neck"]["pos"][2] - lo_raw) * k
    z1 = (j[sk["head_joint"]]["pos"][2] - lo_raw) * k
    best_z, best_w = z0, 1e9
    steps = 24
    for i in range(steps + 1):
        z = z0 + (z1 - z0) * i / steps
        xs = [abs(v.co.x) for v in body.data.vertices if abs(v.co.z - z) < 0.008]
        w = max(xs) if xs else 1e9
        if w < best_w:
            best_w, best_z = w, z
    # the chin sits where the slice starts widening again: walk up until width > 1.6 x neck
    for i in range(steps + 1):
        z = best_z + (z1 - best_z) * i / steps
        xs = [abs(v.co.x) for v in body.data.vertices if abs(v.co.z - z) < 0.008]
        if xs and max(xs) > 1.6 * best_w:
            return z
    return best_z


def create_armature(skel, names, sk):
    """Skin 'Create Armature' on the skeleton mesh, then name each bone after its tail joint."""
    before = set(bpy.data.objects)
    with ctx(skel):
        bpy.ops.object.skin_armature_create(modifier="Skin")
    arm = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")
    arm.name = f"{sk['name']}_rig"
    pos = {n: skel.data.vertices[i].co.copy() for i, n in enumerate(names)}
    for b in arm.data.bones:
        tail = arm.matrix_world @ b.tail_local
        best = min(pos, key=lambda n: (pos[n] - tail).length)
        b.name = best
    return arm


def auto_weights(body, arm):
    """Parent with automatic (bone heat) weights; any vertex left unweighted gets the nearest
    bone (fallback for heat-weighting failures). Returns (n_zero_before_fix, n_zero_after)."""
    with ctx(arm, [body, arm]):
        try:
            bpy.ops.object.parent_set(type="ARMATURE_AUTO")
        except RuntimeError as err:
            print("FACTORY auto weights failed:", err)
    if not any(m.type == "ARMATURE" for m in body.modifiers):
        mod = body.modifiers.new("Armature", "ARMATURE")
        mod.object = arm
        body.parent = arm
    groups = {b.name: (body.vertex_groups.get(b.name) or body.vertex_groups.new(name=b.name))
              for b in arm.data.bones}
    zero = [v.index for v in body.data.vertices if not any(g.weight > 1e-4 for g in v.groups)]
    segs = [(b.name, arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local)
            for b in arm.data.bones]
    for vi in zero:
        co = body.matrix_world @ body.data.vertices[vi].co
        name = min(segs, key=lambda s: seg_dist(co, s[1], s[2]))[0]
        groups[name].add([vi], 1.0, "REPLACE")
    left = sum(1 for v in body.data.vertices if not any(g.weight > 1e-4 for g in v.groups))
    return len(zero), left


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length


def deform_check(body, arm, bone="shoulder_L", deg=60.0):
    """Rotate one bone and measure how far the hand-side vertices move (rig really deforms)."""
    pb = arm.pose.bones.get(bone)
    if pb is None:
        return None
    dg = bpy.context.evaluated_depsgraph_get()
    rest = [v.co.copy() for v in body.evaluated_get(dg).data.vertices]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (0.0, math.radians(deg), 0.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    moved = max((v.co - r).length for v, r in zip(body.evaluated_get(dg).data.vertices, rest))
    pb.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    return round(moved, 3)


def build_character(name, coll, mat_fn=None, outfit=None, helmet=False):
    sk = load_skeleton(name)
    if mat_fn is not None and sk.get("palette"):
        # loop 15: cast skeletons carry their own colours (skin, hair, lids) by material name
        base_fn, pal_sk = mat_fn, sk["palette"]

        def mat_fn(mname, hexv):
            return base_fn(mname, hexv or pal_sk.get(mname))
    skel, names = skeleton_mesh(sk, coll)
    sub = skel.modifiers.new("Smooth", "SUBSURF")
    sub.levels = sub.render_levels = sk.get("subsurf_levels", 2)
    body = evaluated_copy(skel, f"{name}_body", coll)
    skel.modifiers.remove(sub)
    head_ids = add_head_ball(body, sk)
    k, lo_raw = scale_to_height(body, skel, sk["height_m"])
    arm = create_armature(skel, names, sk)
    if arm.name not in coll.objects:
        for c in list(arm.users_collection):
            c.objects.unlink(arm)
        coll.objects.link(arm)
    zero_before, zero_after = auto_weights(body, arm)
    if head_ids:
        hname = sk["head_ball"]["joint"]
        for g in body.vertex_groups:
            g.remove(head_ids)
        body.vertex_groups[hname].add(head_ids, 1.0, "REPLACE")
    skel.hide_render = True
    skel.hide_viewport = True
    if mat_fn is not None:
        body.data.materials.append(mat_fn(sk["material"], None))
    lo, hi = bbox_z(body)
    if sk.get("head_ball"):
        hb = sk["head_ball"]
        chin = (hb["center"][2] - hb["radius"] * hb.get("scale", (1, 1, 1))[2] - lo_raw) * k
    else:
        chin = chin_z(body, sk, k, lo_raw)
    report = {"character": name, "height_m": round(hi - lo, 4), "height_target_m": sk["height_m"],
              "heads_tall": round((hi - lo) / (hi - chin), 2),
              "heads_tall_target": sk.get("heads_tall_target"), "bones": len(arm.data.bones),
              "bone_names": sorted(b.name for b in arm.data.bones),
              "verts": len(body.data.vertices), "tris": sum(len(p.vertices) - 2 for p in body.data.polygons),
              "zero_weight_verts_auto": zero_before, "zero_weight_verts": zero_after,
              "scale_applied": round(k, 4),
              "deform_check_m": deform_check(body, arm)}
    report.update(limb_metrics(sk))
    face = None
    if sk.get("face"):
        from chars import faces
        face = faces.build_face({"rig": arm, "body": body}, sk, k, lo_raw, mat_fn, coll)
        report["face"] = {key: v for key, v in face.items() if not key.startswith("_")}
    from chars import outfits
    hair = outfits.build_hair({"rig": arm, "body": body}, sk, k, lo_raw, mat_fn, coll)
    if hair:
        fc = sk.get("face", {})
        if fc:
            hair["brow_top_el_deg"] = fc["eye"]["el"] + fc["brow"]["el_above_eye"] + fc["brow"]["arch_deg"] \
                + fc["brow"]["raise_deg"]
        report["hair"] = hair
    outfit = outfit or sk.get("default_outfit")
    if outfit and outfit in sk.get("outfits", {}):
        from story import story_io
        # loop 15: a cast outfit may carry its own colours; else story/style.json outfits.<name>
        colors = sk["outfits"][outfit].get("colors") or story_io.load("style.json")["outfits"][outfit]["colors"]
        report["outfit"] = outfits.build_outfit({"rig": arm, "body": body, "k": k, "lo_raw": lo_raw}, sk,
                                                dict(sk["outfits"][outfit], name=outfit), colors, mat_fn, coll)
    if helmet:
        report["helmet"] = outfits.build_helmet({"rig": arm, "body": body}, sk, k, lo_raw, mat_fn, coll)
        if report["helmet"] and hair:
            report["helmet"]["above_brow"] = sk["helmet"]["front_el"] > (hair.get("brow_top_el_deg") or 0)
    return {"body": body, "rig": arm, "skel": skel, "report": report, "face": face}


def limb_metrics(sk):
    """Side-view readability: how far the hands sit from the body centre and how long the feet
    are (loop 4 penalty: arms merged into the torso in side view, stub feet). Skeleton metres."""
    j = sk["joints"]
    hand, ankle, toe = j.get("hand_L"), j.get("ankle_L"), j.get("toe_L")
    out = {}
    if hand:
        out["hand_offset_x_m"] = round(abs(hand["pos"][0]), 3)
    if ankle and toe:
        out["toe_ahead_of_ankle_m"] = round(ankle["pos"][1] - toe["pos"][1], 3)
    return out


def studio(name, res, outfit=None, helmet=False):
    """Toon studio scene (bright-morning segment) with the character built: used by the
    turnaround and the expression sheet."""
    from render import toon
    from story import story_io
    style = story_io.load("style.json")
    seg = style["color_script"]["segments"]["bright_morning"]
    scene = bpy.context.scene
    scene.render.engine = toon.eevee_engine_id() or "CYCLES"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = style["render"]["samples_preview"]
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.view_settings.view_transform = style["render"]["view_transform"]
    coll = bpy.data.collections.new("CAST")
    scene.collection.children.link(coll)
    pal = style["palette"]
    cache = {}

    def mat_fn(mname, _hex):
        if mname not in cache:
            cache[mname] = toon.toon_material(mname, _hex or pal[mname], style, seg)
        return cache[mname]
    ch = build_character(name, coll, mat_fn, outfit, helmet)
    toon.sky_world(scene, seg)
    # loop 6: studio sheets use a near-frontal key (style.render.studio_key_angle_deg) so the
    # shadow terminator stays off the face; shots keep their colour-script key angle.
    seg_key = dict(seg, key_angle_deg=style["render"].get("studio_key_angle_deg", seg["key_angle_deg"]))
    toon.key_light(scene, scene.collection, seg_key)
    cam_data = bpy.data.cameras.new("turn_cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("turn_cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, ch, cam, coll, style


def aim(cam, eye, target):
    import mathutils
    eye, target = mathutils.Vector(eye), mathutils.Vector(target)
    cam.location = eye
    cam.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()


EXPRESSIONS = [("neutral", {}), ("blink", {"blink": 1.0}), ("A", {"A": 1.0}), ("I", {"I": 1.0}),
               ("U", {"U": 1.0}), ("E", {"E": 1.0}), ("O", {"O": 1.0}),
               ("smile", {"smile": 1.0, "brow_raise": 0.6}),
               ("look left", {"look": (0.45, 0.0)}), ("look right", {"look": (-0.45, 0.0), "brow_furrow": 0.7})]


def expression_sheet(name, out_png, outfit=None):
    """Head close-ups for every face control (shape keys + look-at) in a 5 x 2 labelled grid;
    records the mean pixel change of each panel against neutral (proves the keys move)."""
    from chars import faces
    from render import toon
    from PIL import Image, ImageChops, ImageDraw, ImageStat
    size = 240
    scene, ch, cam, coll, style = studio(name, (size, size), outfit)
    face = ch["face"]
    hb = load_skeleton(name)["head_ball"]
    k = ch["report"]["scale_applied"]
    # head centre in final coordinates (same maths as faces.head_frame)
    hz = ch["report"]["height_m"] - hb["radius"] * k * hb.get("scale", (1, 1, 1))[2]
    dist = 0.95
    aim(cam, (0.22, -dist, hz + 0.03), (0.0, 0.0, hz - 0.01))
    la = toon.line_art(scene, coll, cam, style, size / 1080 * 2, dist)
    paths = []
    for i, (label, expr) in enumerate(EXPRESSIONS):
        faces.set_expression(face, expr)
        scene.render.filepath = os.path.join(OUT, f"_expr_{i}.png")
        bpy.ops.render.render(write_still=True)
        paths.append((label, scene.render.filepath))
    faces.set_expression(face, {})
    ims = [(lab, Image.open(p).convert("RGB")) for lab, p in paths]
    base = ims[0][1]
    diffs = {}
    for lab, im in ims[1:]:
        diffs[lab] = round(sum(ImageStat.Stat(ImageChops.difference(base, im)).mean) / 3, 3)
    cols, rows = 5, 2
    sheet = Image.new("RGB", (cols * size, rows * (size + 22)), (247, 241, 227))
    draw = ImageDraw.Draw(sheet)
    for i, (lab, im) in enumerate(ims):
        x, y = (i % cols) * size, (i // cols) * (size + 22)
        sheet.paste(im, (x, y))
        draw.text((x + 8, y + size + 4), lab, fill=(59, 47, 42))
    sheet.save(out_png)
    for _lab, p in paths:
        os.remove(p)
    ch["report"]["expression_sheet"] = os.path.relpath(out_png, ROOT)
    ch["report"]["expression_mean_pixel_change"] = diffs
    ch["report"]["expression_line_art_strokes"] = toon.stroke_count(la, scene.frame_current) if la else 0
    return ch


def turnaround(name, out_png, outfit=None, helmet=False):
    """Front / three-quarter / side / back toon renders composited into one PNG strip."""
    from render import toon
    scene, ch, cam, coll, style = studio(name, (270, 480), outfit, helmet)
    h = ch["report"]["height_m"]
    dist = 3.4
    la = toon.line_art(scene, coll, cam, style, 1.0, dist)
    if la is not None:
        la.modifiers["line_art"].radius, _ = toon.line_radius(style, cam, 270, 1.0, dist)
    frames = []
    import mathutils
    for i, ang in enumerate((0, 45, 90, 180)):
        a = math.radians(ang)
        eye = mathutils.Vector((dist * math.sin(a), -dist * math.cos(a), h * 0.55))
        target = mathutils.Vector((0, 0, h * 0.5))
        cam.location = eye
        cam.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, f"_turn_{os.path.basename(out_png)[:-4]}_{i}.png")
        bpy.ops.render.render(write_still=True)
        frames.append(scene.render.filepath)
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
    if la is not None:
        ch["report"]["turnaround_line_art_strokes"] = toon.stroke_count(la, scene.frame_current)
    return ch


def main(argv):
    name = argv[0]
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    outfit = argv[argv.index("--outfit") + 1] if "--outfit" in argv else None
    helmet = "--helmet" in argv
    if "--turnaround" in argv:
        tag = f"_{outfit}" if outfit else ""
        png = os.path.join(OUT, f"{name}_turnaround{tag}{'_helmet' if helmet else ''}.png")
        ch = turnaround(name, png, outfit, helmet)
        ch["report"]["turnaround"] = os.path.relpath(png, ROOT)
        if "--expressions" in argv:
            turn_rep = ch["report"]
            bpy.ops.wm.read_factory_settings(use_empty=True)
            ch = expression_sheet(name, os.path.join(OUT, f"{name}_expressions.png"), outfit)
            turn_rep.update({key: ch["report"][key] for key in ch["report"]
                             if key.startswith("expression")})
            ch["report"] = turn_rep
    elif "--expressions" in argv:
        ch = expression_sheet(name, os.path.join(OUT, f"{name}_expressions.png"), outfit)
    else:
        coll = bpy.data.collections.new("CAST")
        bpy.context.scene.collection.children.link(coll)
        ch = build_character(name, coll, outfit=outfit, helmet=helmet)
    rep = ch["report"]
    print("FACTORY", json.dumps(rep))
    # loop 7: a non-default outfit/helmet run writes its own report so the default stays put
    rtag = (f"_{outfit}" if outfit else "") + ("_helmet" if "--helmet" in argv else "")
    with open(os.path.join(OUT, f"{name}_report{rtag}.json"), "w") as fh:
        json.dump(rep, fh, indent=2)
        fh.write("\n")
    if "--save" in argv:
        bpy.ops.wm.save_as_mainfile(filepath=argv[argv.index("--save") + 1])
    return rep


if __name__ == "__main__":
    main(sys.argv[1:])
