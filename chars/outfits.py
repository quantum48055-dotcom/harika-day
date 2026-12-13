"""Hair and outfits for factory characters (P1, loop 6).

Hair: a shell around the head ellipsoid with a scalloped fringe above the brows, sides down past
the ears and a longer back, given thickness by Solidify; plus a low ponytail built as a Skin chain
(the factory's own skeleton -> Skin -> Subsurf idea) with a hair bobble. All on the head bone.
Outfits: shells copied from the weighted body (vertex groups come along, so the clothes deform
with the same rig), kept where the dominant bone is in the outfit's bone list and pushed out
along the normals; a flared hem cone (kurta skirt) weighted to the pelvis; a trim band at the hem.
Driven by the "hair" and "outfits" blocks of chars/skeletons/<name>.json and the colours in
story/style.json "outfits". Functions only, bmesh only, no bpy.ops."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector


def _lerp(a, b, t):
    return a + (b - a) * max(0.0, min(1.0, t))


def hair_bottom_el(hs, az_deg):
    """Lowest elevation the hair reaches at azimuth az (0 = face centre, 180 = back)."""
    a = abs(az_deg)
    fh = hs["face_half_deg"]
    if a <= fh:
        clump = abs(math.cos(math.radians(az_deg) * hs["fringe_clumps"]))
        return hs["fringe_el"] - hs["fringe_scallop_deg"] * clump
    if a <= fh + hs["sideburn_deg"]:
        return _lerp(hs["fringe_el"], hs["side_el"], (a - fh) / hs["sideburn_deg"])
    return _lerp(hs["side_el"], hs["back_el"], (a - fh - hs["sideburn_deg"]) / (180.0 - fh - hs["sideburn_deg"]))


def hair_shell_mesh(hf, hs, name, nu=64, nv=20):
    """Parametric cap: a pole on top and nv rings per azimuth column running down to
    hair_bottom_el(az), so the hairline follows the fringe/side/back curve smoothly (no stair
    steps from deleting sphere vertices)."""
    s, c, R = hf["s"], hf["c"], hf["R"]
    verts = [None]
    dirs = [Vector((0.0, 0.0, 1.0))]
    for j in range(1, nv + 1):
        for i in range(nu):
            az = -180.0 + 360.0 * i / nu
            el = 90.0 - (90.0 - hair_bottom_el(hs, az)) * j / nv
            a, e = math.radians(az), math.radians(el)
            dirs.append(Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))))
    out = []
    for d in dirs:
        puff = hs["offset_R"] + hs["top_volume_R"] * max(0.0, d.z) + hs["back_volume_R"] * max(0.0, d.y)
        out.append(c + Vector((d.x * s.x, d.y * s.y, d.z * s.z)) * R * (1.0 + puff))
    faces = [(0, 1 + (i + 1) % nu, 1 + i) for i in range(nu)]
    for j in range(nv - 1):
        b0, b1 = 1 + j * nu, 1 + (j + 1) * nu
        faces += [(b0 + i, b0 + (i + 1) % nu, b1 + (i + 1) % nu, b1 + i) for i in range(nu)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in out], [], faces)
    for p in me.polygons:
        p.use_smooth = True
    return me


def ponytail_chain(hf, hs, name, mat, coll):
    """Skin chain from the nape anchor (points given in head-radius units, relative to the
    anchor: x right/left, y back(+)/front(-), z up)."""
    from chars.faces import surface_point
    pt = hs["ponytail"]
    anchor, nrm = surface_point(hf, 180.0, pt["anchor_el"], lift=hs["offset_R"] * hf["R"])
    R = hf["R"]
    verts = [anchor + Vector(p) * R for p in pt["points_R"]]
    edges = [(i, i + 1) for i in range(len(verts) - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], edges, [])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    skin = ob.modifiers.new("Skin", "SKIN")
    skin.use_smooth_shade = True
    sv = me.skin_vertices[0].data
    for i, r in enumerate(pt["radii_R"]):
        sv[i].radius = (r * R, r * R * pt.get("flatten", 1.0))
        sv[i].use_root = i == 0
    sub = ob.modifiers.new("Smooth", "SUBSURF")
    sub.levels = sub.render_levels = 2
    if mat is not None:
        me.materials.append(mat)
    return ob, anchor, nrm


def build_hair(ch, sk, k, lo_raw, mat_fn, coll):
    from chars.faces import _sphere, head_frame, parent_to_bone
    hs = sk.get("hair")
    if not hs or not sk.get("head_ball"):
        return None
    name, arm, bone = sk["name"], ch["rig"], sk["head_ball"]["joint"]
    hf = head_frame(sk, k, lo_raw)
    mat = mat_fn(hs["material"], None) if mat_fn else None
    me = hair_shell_mesh(hf, hs, f"{name}_hair")
    if mat is not None:
        me.materials.append(mat)
    shell = bpy.data.objects.new(f"{name}_hair", me)
    coll.objects.link(shell)
    sol = shell.modifiers.new("Thickness", "SOLIDIFY")
    sol.thickness = hs["thickness_R"] * hf["R"]
    sol.offset = -1.0
    sol.use_even_offset = True
    parent_to_bone(shell, arm, bone, Matrix.Identity(4))
    parts = [shell]
    tail = None
    if hs.get("ponytail"):
        tail, anchor, nrm = ponytail_chain(hf, hs, f"{name}_ponytail", mat, coll)
        parent_to_bone(tail, arm, bone, Matrix.Identity(4))
        tie_mat = mat_fn(hs["ponytail"]["tie_material"], None) if mat_fn else None
        tr = hs["ponytail"]["tie_radius_R"] * hf["R"]
        tie = _sphere(f"{name}_hair_tie", tr, tie_mat, coll, scale=(1.0, 0.7, 1.0))
        p0 = anchor + Vector(hs["ponytail"]["points_R"][1]) * hf["R"] * 0.5
        parent_to_bone(tie, arm, bone, Matrix.Translation(p0))
        parts += [tail, tie]
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for ob in parts:
        ev = ob.evaluated_get(dg)
        tris += sum(len(p.vertices) - 2 for p in ev.data.polygons)
    return {"objects": [o.name for o in parts], "tris": tris, "on_head_bone": all(
        o.parent == arm and o.parent_bone == bone for o in parts),
        "fringe_el_deg": hs["fringe_el"], "brow_top_el_deg": None}


def dominant_bone(dvert, names):
    best, bw = None, 0.0
    for gi, w in dvert.items():
        if (names.get(gi) or "").startswith("_"):
            continue  # loop 12: helper groups (body masks) are not bones
        if w > bw:
            best, bw = names.get(gi), w
    return best


def apply_cuts(bm, dl, names, cuts, k, lo_raw):
    """Clean straight hems: each cut is a plane (point + normal in skeleton metres); vertices of
    the listed bones on the normal's side are removed after bisecting along the plane."""
    for cut in cuts:
        co = Vector(cut["co"])
        co = Vector((co.x * k, co.y * k, (co.z - lo_raw) * k))
        no = Vector(cut["no"]).normalized()
        within = set(cut.get("bones") or [])
        geom_f = [f for f in bm.faces if not within or any(dominant_bone(v[dl], names) in within
                                                            for v in f.verts)]
        geom = list({v for f in geom_f for v in f.verts}) + list({e for f in geom_f for e in f.edges}) + geom_f
        if not geom_f:
            continue
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-5)
        bm.verts.ensure_lookup_table()
        drop = [v for v in bm.verts if (v.co - co).dot(no) > 1e-5
                and (not within or dominant_bone(v[dl], names) in within)]
        bmesh.ops.delete(bm, geom=drop, context="VERTS")


def apply_neckline(bm, dl, names, nk, k, lo_raw):
    """Round neckline (loop 7): an elliptical prism around the neck axis, approximated by
    nk["sides"] vertical planes. Each plane bisects the faces above z0 (so the edge follows the
    polygon, not the face boundary), then every vertex inside the prism above z0 is removed.
    Keep z0 below where the shell crosses the prism walls, so only the walls shape the edge.
    nk: {"center": [x, y], "rx": m, "ry": m, "z0": m, "front_drop_m": m, "sides": n}, skeleton metres."""
    cx, cy = nk["center"][0] * k, nk["center"][1] * k
    rx, ry = nk["rx"] * k, nk["ry"] * k
    z0 = (nk["z0"] - lo_raw) * k
    drop_f = nk.get("front_drop_m", 0.0) * k
    n = int(nk.get("sides", 20))
    pts = [Vector((cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n), 0.0))
           for i in range(n)]

    def zcut(y):
        # deeper scoop at the front (-Y): z0 falls by front_drop at the front-most point
        return z0 - drop_f * max(0.0, (cy - y) / ry)

    def inside(co):
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            e = b - a
            if e.x * (co.y - a.y) - e.y * (co.x - a.x) < -1e-6:
                return False
        return True
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        e = (b - a).normalized()
        no = Vector((e.y, -e.x, 0.0))
        geom_f = [f for f in bm.faces if any(v.co.z > zcut(v.co.y) - 0.02 * k for v in f.verts)]
        if not geom_f:
            continue
        geom = list({v for f in geom_f for v in f.verts}) + list({ed for f in geom_f for ed in f.edges}) + geom_f
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=a, plane_no=no, dist=1e-5)
    bm.verts.ensure_lookup_table()
    drop = [v for v in bm.verts if v.co.z > zcut(v.co.y) and inside(v.co)]
    bmesh.ops.delete(bm, geom=drop, context="VERTS")


def apply_scoop_neckline(bm, nk, k, lo_raw):
    """Scoop neckline (loop 8, G4): remove the part of the shell inside an ellipsoid around the
    neck base. Every edge that crosses the ellipsoid is split exactly on its surface (bisection)
    and the faces are split between the new points, so the edge follows a smooth curve with no
    teeth. nk: {"type": "ellipsoid", "center": [x, y, z], "radii": [rx, ry, rz]} in skeleton
    metres. Returns {"edge_z_min", "edge_z_max", "depth_m"} (skeleton metres) for the report."""
    c = Vector((nk["center"][0] * k, nk["center"][1] * k, (nk["center"][2] - lo_raw) * k))
    r = [x * k for x in nk["radii"]]

    def f(co):
        d = co - c
        return (d.x / r[0]) ** 2 + (d.y / r[1]) ** 2 + (d.z / r[2]) ** 2 - 1.0
    vals = {v: f(v.co) for v in bm.verts}
    new = set()
    for e in list(bm.edges):
        a, b = e.verts
        fa, fb = vals[a], vals[b]
        if (fa < 0.0) == (fb < 0.0):
            continue
        lo_t, hi_t = 0.0, 1.0
        for _ in range(16):
            m = 0.5 * (lo_t + hi_t)
            if (f(a.co.lerp(b.co, m)) < 0.0) == (fa < 0.0):
                lo_t = m
            else:
                hi_t = m
        _ne, nv = bmesh.utils.edge_split(e, a, 0.5 * (lo_t + hi_t))
        vals[nv] = 0.0
        new.add(nv)
    for face in list(bm.faces):
        on = [v for v in face.verts if v in new]
        if len(on) != 2:
            continue
        a, b = on
        if any(e for e in a.link_edges if b in e.verts):
            continue
        bmesh.utils.face_split(face, a, b)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if vals.get(v, 1.0) < 0.0], context="VERTS")
    zs = [v.co.z / k + lo_raw for v in new if v.is_valid]
    if not zs:
        return {"edge_z_min": None, "edge_z_max": None, "depth_m": None}
    return {"edge_z_min": round(min(zs), 4), "edge_z_max": round(max(zs), 4),
            "depth_m": round(max(zs) - min(zs), 4)}


def shell_from_body(body, arm, bones, name, offset_m, mat, coll, zrange=None, cuts=None, k=1.0, lo_raw=0.0,
                    neckline=None):
    """Copy of the weighted body kept where the dominant bone is in `bones`, pushed out along the
    normals by offset_m. Keeps the vertex groups, so an Armature modifier deforms it with the rig."""
    me = body.data.copy()
    me.name = name
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if len(ob.vertex_groups) == 0:
        for g in body.vertex_groups:
            ob.vertex_groups.new(name=g.name)
    names = {g.index: g.name for g in ob.vertex_groups}
    bm = bmesh.new()
    bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    drop = []
    for v in bm.verts:
        b = dominant_bone(v[dl], names)
        if b not in bones or (zrange and not (zrange[0] <= v.co.z <= zrange[1])):
            drop.append(v)
    bmesh.ops.delete(bm, geom=drop, context="VERTS")
    if cuts:
        apply_cuts(bm, dl, names, cuts, k, lo_raw)
    nk_info = None
    if neckline and neckline.get("type") == "ellipsoid":
        nk_info = apply_scoop_neckline(bm, neckline, k, lo_raw)
    elif neckline:
        apply_neckline(bm, dl, names, neckline, k, lo_raw)
    # drop loose bits left by the cuts (islands of < min_island faces)
    _drop_small_islands(bm, 8)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset_m
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    if mat is not None:
        me.materials.append(mat)
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    ob.parent = arm
    if nk_info:
        ob["neckline"] = nk_info
    return ob


def hide_body_under(body, bones, z_max, k, lo_raw, tag):
    """Loop 12: mask the body verts that an opaque shell (tights) fully covers, so the bent knee
    can never poke skin or its contour lines through the shell. z_max in skeleton metres; keep it
    below the shell's top cut so the shell edge always overlaps visible body."""
    zb = (z_max - lo_raw) * k
    names = {g.index: g.name for g in body.vertex_groups}
    vg = body.vertex_groups.new(name=f"_under_{tag}")
    ids = []
    for v in body.data.vertices:
        best, bw = None, 0.0
        for g in v.groups:
            if (names.get(g.group) or "").startswith("_"):
                continue
            if g.weight > bw:
                best, bw = names.get(g.group), g.weight
        if best in bones and v.co.z < zb:
            ids.append(v.index)
    if ids:
        vg.add(ids, 1.0, "REPLACE")
    m = body.modifiers.new(f"hide_under_{tag}", "MASK")
    m.mode = "VERTEX_GROUP"
    m.vertex_group = vg.name
    m.invert_vertex_group = True
    if hasattr(body.modifiers, "move"):
        body.modifiers.move(len(body.modifiers) - 1, 0)
    body["hidden_under_" + tag] = len(ids)
    return len(ids)


def _drop_small_islands(bm, min_faces):
    seen, drop = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        stack, isl = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        stack.append(h)
        if len(isl) < min_faces:
            drop += isl
    if drop:
        bmesh.ops.delete(bm, geom=drop, context="FACES")


def body_extent(body, z0, z1, bones):
    """Half-width/half-depth of the body's torso/hip vertices in a z band (arms excluded)."""
    names = {g.index: g.name for g in body.vertex_groups}
    xs = [(abs(v.co.x), abs(v.co.y)) for v in body.data.vertices if z0 <= v.co.z <= z1
          and dominant_bone({g.group: g.weight for g in v.groups}, names) in bones]
    return max(x for x, _ in xs), max(y for _, y in xs)


def ring_tube(name, z_top, z_bot, r_top, r_bot, y_scale, mat, coll, segments=32):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=segments,
                          radius1=r_bot, radius2=r_top, depth=z_top - z_bot)
    for v in bm.verts:
        v.co = (v.co.x, v.co.y * y_scale, v.co.z + (z_top + z_bot) / 2.0)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def weight_all(ob, arm, bone):
    g = ob.vertex_groups.new(name=bone)
    g.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    ob.parent = arm


def thigh_blend(ob, pelvis_bone, tb, z_top, z_bot):
    """Loop 9: front half of a skirt cone follows the thighs. Weight to the thigh bone on each
    side grows from 0 at the waist to tb["max"] at the hem (smoothstep), times a front factor
    (1 at the front centre line of each leg, 0 at the side seam and behind). The pelvis keeps the
    rest, so a seated rider's raised knee lifts the hem instead of poking through it."""
    gp = ob.vertex_groups[pelvis_bone]
    gl = ob.vertex_groups.new(name=tb.get("left", "knee_L"))
    gr = ob.vertex_groups.new(name=tb.get("right", "knee_R"))
    wmax = tb.get("max", 0.85)
    for v in ob.data.vertices:
        x, y, z = v.co
        t = min(1.0, max(0.0, (z_top - z) / max(1e-6, z_top - z_bot)))
        t = t * t * (3.0 - 2.0 * t)
        r = math.hypot(x, y) or 1.0
        front = max(0.0, -y / r)            # 1 at the front, 0 at the sides/back
        front = min(1.0, front * tb.get("front_gain", 1.4))
        w = wmax * t * front
        if w <= 1e-4:
            continue
        side = min(1.0, max(0.0, 0.5 + x / max(1e-6, tb.get("blend_x_m", 0.06))))
        gp.add([v.index], 1.0 - w, "REPLACE")
        if side > 0.0:
            gl.add([v.index], w * side, "REPLACE")
        if side < 1.0:
            gr.add([v.index], w * (1.0 - side), "REPLACE")


def build_outfit(ch, sk, outfit, colors, mat_fn, coll):
    """outfit: geometry block from the skeleton JSON; colors: story/style.json outfits[name]."""
    name, arm, body = sk["name"], ch["rig"], ch["body"]
    oname = outfit["name"]
    mats = {key: (mat_fn(f"outfit_{oname}_{key}", hexv) if mat_fn else None) for key, hexv in colors.items()}
    parts, hems = [], []
    necklines = {}
    hides = []
    for piece in outfit["pieces"]:
        kind = piece["kind"]
        mat = mats.get(piece["color"])
        if kind == "shell":
            ob = shell_from_body(body, arm, set(piece["bones"]), f"{name}_{oname}_{piece['id']}",
                                 piece["offset_m"], mat, coll, piece.get("zrange"), piece.get("cuts"),
                                 ch.get("k", 1.0), ch.get("lo_raw", 0.0), piece.get("neckline"))
            if "neckline" in ob:
                necklines[piece["id"]] = dict(ob["neckline"])
            if piece.get("line_art_crease_deg") is not None:
                # loop 11: per-shell crease override (0 deg = no crease ink inside, outline kept)
                ob.lineart.use_crease_override = True
                ob.lineart.crease_threshold = math.radians(piece["line_art_crease_deg"])
            if piece.get("line_art_usage"):
                ob.lineart.usage = piece["line_art_usage"]
            if piece.get("corrective_smooth"):
                # loop 12: relax the bent-knee crumple on the shell so it draws no fold contours
                cs = piece["corrective_smooth"]
                m = ob.modifiers.new("corrective_smooth", "CORRECTIVE_SMOOTH")
                m.factor = cs.get("factor", 1.0)
                m.iterations = cs.get("iterations", 8)
                m.smooth_type = cs.get("smooth_type", "LENGTH_WEIGHTED")
                m.rest_source = "ORCO"
            if piece.get("outline_shell"):
                # loop 13: contour-only ink for an occlusion-only shell (tights): an inverted hull
                # (Solidify outward, flipped normals, back-face-culled ink material). Only the hull's
                # far side shows, so it draws the outer silhouette and never a knee fold inside.
                outline_shell(ob, piece["outline_shell"])
            if piece.get("hide_body_under"):
                # applied after every piece is built: the mask group must not join the
                # dominant-bone test of later shells (it dropped the shoes)
                hides.append((set(piece["bones"]), piece["hide_body_under"]["z_max"], piece["id"]))
        elif kind == "hem":
            # z in skeleton metres (same frame as the joints), converted to the scaled body
            zk, zlo = ch.get("k", 1.0), ch.get("lo_raw", 0.0)
            z_top, z_bot = (piece["z_top"] - zlo) * zk, (piece["z_bot"] - zlo) * zk
            ex, ey = body_extent(body, z_top - 0.03, z_top + 0.03, set(piece["extent_bones"]))
            r_top = ex + piece["margin_m"]
            ob = ring_tube(f"{name}_{oname}_{piece['id']}", z_top, z_bot, r_top, r_top * piece["flare"],
                           (ey + piece["margin_m"]) / r_top, mat, coll)
            weight_all(ob, arm, piece["bone"])
            if piece.get("thigh_blend"):
                thigh_blend(ob, piece["bone"], piece["thigh_blend"], z_top, z_bot)
            hems.append((z_top, z_bot, r_top, r_top * piece["flare"], (ey + piece["margin_m"]) / r_top))
            sol = ob.modifiers.new("Thickness", "SOLIDIFY")
            sol.thickness = piece.get("thickness_m", 0.006)
            sol.offset = -1.0
            if piece.get("trim"):
                t = piece["trim"]
                band_top = z_bot + t["height_m"]
                rt = r_top + (r_top * piece["flare"] - r_top) * (z_top - band_top) / (z_top - z_bot)
                band = ring_tube(f"{name}_{oname}_{piece['id']}_trim", band_top, z_bot - 0.002,
                                 rt + 0.004, r_top * piece["flare"] + 0.004, (ey + piece["margin_m"]) / r_top,
                                 mats.get(t["color"]), coll)
                weight_all(band, arm, piece["bone"])
                parts.append(band)
        else:
            continue
        parts.append(ob)
    hidden = {tag: hide_body_under(body, bones, z_max, ch.get("k", 1.0), ch.get("lo_raw", 0.0), tag)
              for bones, z_max, tag in hides}
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tris = sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons) for o in parts)
    return {"outfit": oname, "body_hidden_verts": hidden, "objects": [o.name for o in parts], "tris": tris,
            "deformed_by_rig": all(any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)
                                   for o in parts),
            "colors": colors, "hand_clip_verts": hand_clip(body, hems), "necklines": necklines}


def outline_material(name, hex_color, alpha=1.0):
    """Flat ink colour, back faces culled (camera and shadows): the inverted-hull outline."""
    from render.toon import hex_rgb
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*hex_rgb(hex_color), alpha)
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    mat.use_backface_culling = True
    if hasattr(mat, "use_backface_culling_shadow"):
        mat.use_backface_culling_shadow = True
    mat.diffuse_color = (*hex_rgb(hex_color), 1.0)
    return mat


def outline_shell(ob, spec):
    """Add the inverted-hull outline to a shell object (after its Armature/Corrective Smooth)."""
    ink = outline_material("ink_outline", spec.get("color", "#3B2F2A"))
    ob.data.materials.append(ink)
    sol = ob.modifiers.new("outline_hull", "SOLIDIFY")
    sol.thickness = spec.get("thickness_m", 0.005)
    sol.offset = 1.0
    sol.use_flip_normals = True
    sol.use_rim = False
    sol.material_offset = len(ob.data.materials) - 1
    for m in ob.data.materials[:-1]:
        if m is not None:
            m.use_backface_culling = False
    return sol


def hand_clip(body, hems, bones=("hand_L", "hand_R", "wrist_L", "wrist_R")):
    """Loop 7 clip check: body verts of the hands/wrists that sit inside a hem cone (rest pose)."""
    names = {g.index: g.name for g in body.vertex_groups}
    n = 0
    for v in body.data.vertices:
        if dominant_bone({g.group: g.weight for g in v.groups}, names) not in bones:
            continue
        for z_top, z_bot, r_top, r_bot, ys in hems:
            if z_bot <= v.co.z <= z_top:
                r = r_bot + (r_top - r_bot) * (v.co.z - z_bot) / (z_top - z_bot)
                if (v.co.x / r) ** 2 + (v.co.y / (r * ys)) ** 2 < 1.0:
                    n += 1
                    break
    return n


def helmet_bottom_el(hm, az_deg):
    a = abs(az_deg)
    if a <= hm["front_half_deg"]:
        return hm["front_el"]
    if a <= 90.0:
        return _lerp(hm["front_el"], hm["side_el"], (a - hm["front_half_deg"]) / (90.0 - hm["front_half_deg"]))
    return _lerp(hm["side_el"], hm["back_el"], (a - 90.0) / 90.0)


def build_helmet(ch, sk, k, lo_raw, mat_fn, coll):
    """Kid's bike helmet fitted over the hair (loop 7): a parametric shell like the hair cap,
    offset outside the hair volume, cut higher at the front so the eyes and fringe stay clear,
    a short visor, two vent stripes, and a chin strap (Skin chain) under the jaw. All on the
    head bone. Driven by sk["helmet"] (sizes in head radii R, angles in degrees)."""
    from chars.faces import head_frame, parent_to_bone, surface_point
    hm = sk.get("helmet")
    if not hm or not sk.get("head_ball"):
        return None
    name, arm, bone = sk["name"], ch["rig"], sk["head_ball"]["joint"]
    hf = head_frame(sk, k, lo_raw)
    mat = mat_fn(hm["material"], None) if mat_fn else None
    vent_mat = mat_fn(hm["vent_material"], None) if mat_fn else None
    strap_mat = mat_fn(hm["strap_material"], None) if mat_fn else None
    s, c, R = hf["s"], hf["c"], hf["R"]
    nu, nv = hm.get("nu", 48), hm.get("nv", 12)
    dirs = [Vector((0.0, 0.0, 1.0))]
    for j in range(1, nv + 1):
        for i in range(nu):
            az = -180.0 + 360.0 * i / nu
            el = 90.0 - (90.0 - helmet_bottom_el(hm, az)) * j / nv
            a, e = math.radians(az), math.radians(el)
            dirs.append(Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))))
    out = [c + Vector((d.x * s.x, d.y * s.y, d.z * s.z)) * R * (1.0 + hm["offset_R"] + hm["dome_R"] * max(0.0, d.z))
           for d in dirs]
    faces = [(0, 1 + (i + 1) % nu, 1 + i) for i in range(nu)]
    for j in range(nv - 1):
        b0, b1 = 1 + j * nu, 1 + (j + 1) * nu
        faces += [(b0 + i, b0 + (i + 1) % nu, b1 + (i + 1) % nu, b1 + i) for i in range(nu)]
    me = bpy.data.meshes.new(f"{name}_helmet")
    me.from_pydata([tuple(v) for v in out], [], faces)
    for p in me.polygons:
        p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    shell = bpy.data.objects.new(f"{name}_helmet", me)
    coll.objects.link(shell)
    sol = shell.modifiers.new("Thickness", "SOLIDIFY")
    sol.thickness = hm["thickness_R"] * R
    sol.offset = 1.0
    sol.use_even_offset = True
    parent_to_bone(shell, arm, bone, Matrix.Identity(4))
    parts = [shell]
    # loop 10: rim lip from the shell's outer bottom edge in to the head/hair, so a low or side
    # camera no longer looks up into the dark hollow between shell and hair under the brim
    rim = hm.get("rim")
    if rim:
        ring = dirs[1 + (nv - 1) * nu:]
        rverts = []
        for i, d in enumerate(ring):
            az = -180.0 + 360.0 * i / nu
            a = abs(az)
            if a <= hm["front_half_deg"]:
                inner = rim["inner_front_R"]
            elif a <= 90.0:
                inner = _lerp(rim["inner_front_R"], rim["inner_side_R"], (a - hm["front_half_deg"]) / (90.0 - hm["front_half_deg"]))
            else:
                inner = _lerp(rim["inner_side_R"], rim["inner_back_R"], (a - 90.0) / 90.0)
            sd = Vector((d.x * s.x, d.y * s.y, d.z * s.z))
            outer = 1.0 + hm["offset_R"] + hm["dome_R"] * max(0.0, d.z) + hm["thickness_R"] * rim.get("outer_frac", 0.98)
            rverts += [tuple(c + sd * R * outer), tuple(c + sd * R * (1.0 + inner))]
        rfaces = [(2 * i, 2 * ((i + 1) % nu), 2 * ((i + 1) % nu) + 1, 2 * i + 1) for i in range(nu)]
        rme = bpy.data.meshes.new(f"{name}_helmet_rim")
        rme.from_pydata(rverts, [], rfaces)
        rmat = mat_fn(rim["material"], None) if mat_fn else None
        if rmat is not None:
            rme.materials.append(rmat)
        rob = bpy.data.objects.new(rme.name, rme)
        coll.objects.link(rob)
        if hasattr(rob, "lineart"):
            rob.lineart.usage = "OCCLUSION_ONLY"
        parent_to_bone(rob, arm, bone, Matrix.Identity(4))
        parts.append(rob)
    # visor: a flattened half-disc sticking out over the forehead
    vz = hm["front_el"] + hm["visor"]["el_above_deg"]
    vp, vn = surface_point(hf, 0.0, vz, lift=hm["offset_R"] * R)
    # loop 8: a true half-ellipse (the old full circle folded onto itself gave flipped faces that
    # shaded near-black)
    hw, dp = hm["visor"]["half_width_R"] * R, hm["visor"]["depth_R"] * R
    vverts = [(hw * math.cos(math.pi * i / 16), -dp * math.sin(math.pi * i / 16), 0.0) for i in range(17)]
    vme = bpy.data.meshes.new(f"{name}_helmet_visor")
    vme.from_pydata(vverts, [], [tuple(range(16, -1, -1))])
    vme.polygons[0].use_smooth = False   # loop 9: flat plate, no smoothed rim shading
    visor_mat = mat_fn(hm.get("visor_material", hm["material"]), None) if mat_fn else None
    if visor_mat is not None:
        vme.materials.append(visor_mat)
    visor = bpy.data.objects.new(f"{name}_helmet_visor", vme)
    coll.objects.link(visor)
    vs = visor.modifiers.new("Thickness", "SOLIDIFY")
    vs.thickness = hm["visor"].get("thickness_R", hm["thickness_R"] * 0.6) * R
    if hasattr(visor, "lineart"):
        # loop 9: inking a 1 cm plate all round made it a black sliver in side view; the visor
        # still hides lines behind it and reads by its darker orange against the shell
        visor.lineart.usage = hm["visor"].get("line_art_usage", "OCCLUSION_ONLY")
    tilt = Matrix.Rotation(math.radians(hm["visor"]["tilt_deg"]), 4, "X")
    parent_to_bone(visor, arm, bone, Matrix.Translation(vp) @ tilt)
    parts.append(visor)
    # vent stripes: thin raised strips running front to back on the dome
    for side in (-1, 1):
        pts = []
        for t in range(9):
            el = hm["front_el"] + 8.0 + (180.0 - 2 * (hm["front_el"] + 8.0)) * t / 8.0
            elv = min(el, 180.0 - el)
            az = side * hm["vent_az_deg"] if el <= 90.0 else 180.0 - side * hm["vent_az_deg"]
            p, _n = surface_point(hf, az, elv, lift=(hm["offset_R"] + hm["dome_R"] * math.sin(math.radians(elv))
                                                    + hm["thickness_R"]) * R)
            pts.append(p)
        vm = bpy.data.meshes.new(f"{name}_helmet_vent_{side}")
        vm.from_pydata([tuple(p) for p in pts], [(i, i + 1) for i in range(len(pts) - 1)], [])
        vo = bpy.data.objects.new(vm.name, vm)
        coll.objects.link(vo)
        sk_mod = vo.modifiers.new("Skin", "SKIN")
        sk_mod.use_smooth_shade = True
        for sv in vm.skin_vertices[0].data:
            sv.radius = (hm["vent_radius_R"] * R, hm["vent_radius_R"] * R * 0.5)
        if vent_mat is not None:
            vm.materials.append(vent_mat)
        parent_to_bone(vo, arm, bone, Matrix.Identity(4))
        parts.append(vo)
    # chin strap: ear -> under the jaw -> other ear
    st = hm["strap"]
    spts = [surface_point(hf, az, el, lift=st["lift_R"] * R)[0] for az, el in st["path_az_el"]]
    sm = bpy.data.meshes.new(f"{name}_helmet_strap")
    sm.from_pydata([tuple(p) for p in spts], [(i, i + 1) for i in range(len(spts) - 1)], [])
    so = bpy.data.objects.new(sm.name, sm)
    coll.objects.link(so)
    smod = so.modifiers.new("Skin", "SKIN")
    smod.use_smooth_shade = True
    for sv in sm.skin_vertices[0].data:
        sv.radius = (st["radius_R"] * R, st["radius_R"] * R)
    if strap_mat is not None:
        sm.materials.append(strap_mat)
    parent_to_bone(so, arm, bone, Matrix.Identity(4))
    parts.append(so)
    if st.get("buckle_R"):
        from chars.faces import _sphere
        mid = spts[len(spts) // 2]
        buckle = _sphere(f"{name}_helmet_buckle", st["buckle_R"] * R, strap_mat, coll, scale=(1.3, 0.6, 0.9))
        parent_to_bone(buckle, arm, bone, Matrix.Translation(mid))
        parts.append(buckle)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tris = sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons) for o in parts)
    # hair Solidify can push outward, so compare with the hair's largest extent at the back
    hr = sk.get("hair")
    clear = hm["offset_R"] > hr["offset_R"] + hr["back_volume_R"] + hr["thickness_R"] if hr else True
    return {"objects": [o.name for o in parts], "tris": tris,
            "on_head_bone": all(o.parent == arm and o.parent_bone == bone for o in parts),
            "front_el_deg": hm["front_el"], "clears_hair": bool(clear),
            "above_brow": None}
