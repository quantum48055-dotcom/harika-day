"""Set sheet render (P2, loop 16): build a set with Harika (home outfit), Coco and Luna placed for
scale, one view per shot time of day, toon-shaded with Line Art on cast + key props only.

Usage (headless):
  xvfb-run -a python3 sets/render_set.py bedroom            # sets/out/bedroom_sheet.png + bedroom_report.json
  xvfb-run -a python3 sets/render_set.py bedroom --check    # build twice, compare object count + tris (no render)
  ... --with-check                                          # sheet, then the determinism check
Views, cast places and outfits come from sets/<set>.json "sheet" (loop 18); a view naming a shot
takes its lens from story/shots.json. Functions only, seeded."""
import json
import math
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy  # noqa: E402

from chars import cast, factory, faces, pets, poses, proxies  # noqa: E402
from render import toon  # noqa: E402
from sets import bedroom, classroom, dance_hall, garden, geo, music_room, school_exterior, street  # noqa: E402
from story import story_io  # noqa: E402

OUT = os.path.join(ROOT, "sets", "out")
BUILDERS = {"bedroom": bedroom.build_bedroom, "street": street.build_street,
            "school_exterior": school_exterior.build_school_exterior, "classroom": classroom.build_classroom,
            "dance_hall": dance_hall.build_dance_hall, "music_room": music_room.build_music_room,
            "garden": garden.build_garden}

CHECK_TODS = ["dawn", "bright_morning", "blue_night"]


def sheet_spec(set_name):
    """Views + cast places from sets/<set>.json "sheet" (loop 18). A view naming a shot takes the
    lens from story/shots.json so the sheet frames like the film; others carry lens_mm."""
    with open(os.path.join(ROOT, "sets", f"{set_name}.json")) as fh:
        sh = json.load(fh)["sheet"]
    lens = {s["id"]: s["camera"]["lens_mm"] for s in story_io.shots()}
    views = [[v["label"], v["tod"], v["cam"], v["target"], lens[v["shot"]] if v.get("shot") else v["lens_mm"]]
             for v in sh["views"]]
    places = {n: place_tuple(p) for n, p in sh["places"].items()}
    return {"views": views, "places": places, "outfits": sh.get("outfits", {}), "helmets": sh.get("helmets", []),
            "props": sh.get("props", {}),
            "scale_ref": sh.get("scale_ref", "harika"), "check_tods": sh.get("check_tods", CHECK_TODS)}


PLACE_EXTRAS = ("lie", "lie_z", "seat_z", "hip_lift", "expr", "hold")


def place_tuple(p):
    """(x, y, z, turn, pose, extras) from a sheet place; extras (loop 32) carry per-shot staging:
    lie (on the back, head along the turn), lie_z / seat_z (explicit body height, no settle),
    expr (face shape keys), hold (a prop between the hands)."""
    return (*p["at"], p.get("turn", 0), p.get("pose"), {k: p[k] for k in PLACE_EXTRAS if k in p})


def view_places(set_name, view):
    """Loop 32: a sheet view may override the set's cast for its own shot ("places": {name: place or
    null to leave that character out}), so each hold shows its shot's key pose, not the generic sheet."""
    places = dict(sheet_spec(set_name)["places"])
    for name, p in view.get("places", {}).items():
        if p is None:
            places.pop(name, None)
        else:
            places[name] = place_tuple(p)
    return places


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def mat_factory(style, seg):
    cache, pal = {}, style["palette"]

    def mat_fn(name, hexv):
        key = (name, hexv)
        if key not in cache:
            cache[key] = toon.toon_material(name, hexv or pal[name], style, seg)
        return cache[key]
    return mat_fn


def place(new_objects, loc, turn_deg, name):
    """Parent every root-level object a build made to one empty, then move/turn the empty (body and
    outfit shells move with their armature, face/hair/props are bone-parented)."""
    root = bpy.data.objects.new(f"{name}_place", None)
    bpy.context.scene.collection.objects.link(root)
    for ob in new_objects:
        if ob.parent is None and ob is not root:
            ob.parent = root
    root.location = loc
    root.rotation_euler.z = math.radians(turn_deg)
    return root


def floor_contact_cm(new_objects, floor_z):
    """Loop 24: lowest evaluated mesh vertex of a placed character against a flat floor height (cm).
    Kept for callers without a set to ray cast; loop 26 sets use surface_contact() instead."""
    pts = low_points(new_objects, 1)
    return None if not pts else round((pts[0].z - floor_z) * 100.0, 2)


def low_points(new_objects, n=60, band_m=0.06):
    """World positions of the character's lowest evaluated mesh vertices (within band_m of the lowest),
    thinned to at most n evenly picked points. Loop 26."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for ob in new_objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world.copy()
        pts += [mw @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    if not pts:
        return []
    pts.sort(key=lambda p: p.z)
    low = [p for p in pts if p.z <= pts[0].z + band_m]
    step = max(1, len(low) // n)
    return low[::step][:n]


def surface_z_below(x, y, z_from, skip):
    """Loop 26: height of the first set surface straight below (x, y), ignoring the cast (any object in
    skip) - rugs, mats, stepping stones, sills and wall caps count, not the flat floor height."""
    from mathutils import Vector
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    origin = Vector((x, y, z_from))
    for _ in range(12):
        hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, origin, Vector((0.0, 0.0, -1.0)), distance=6.0)
        if not hit:
            return None
        if ob is None or ob.name not in skip:
            return loc.z
        origin = loc - Vector((0.0, 0.0, 1e-4))
    return None


def surface_contact(new_objects, skip, probe_up=0.5):
    """Loop 26: contact against the surface actually under the character. For each low vertex, the gap to
    the first set surface below it (ray from probe_up above the vertex); the contact is the smallest gap
    (cm, > 0 floats, < 0 sinks), so a tail hanging off a sill does not count but paws on it do.
    Returns (gap_cm, surface_z under the feet, centre xy of the touching points)."""
    best = None
    for p in low_points(new_objects):
        sz = surface_z_below(p.x, p.y, p.z + probe_up, skip)
        if sz is None or p.z - sz > 0.5:
            continue
        gap = p.z - sz
        if best is None or gap < best[0] - 1e-6:
            best = (gap, sz, [p])
        elif abs(gap - best[0]) < 0.03:
            best[2].append(p)
    if best is None:
        return None, None, None
    xs, ys = [p.x for p in best[2]], [p.y for p in best[2]]
    return round(best[0] * 100.0, 2), best[1], (sum(xs) / len(xs), sum(ys) / len(ys))


def contact_shadow(name, xy, surface_z, radius, coll, seg):
    """Loop 26: soft contact shadow lying on the surface under a character: a disc with a radial alpha
    falloff in the time-of-day shadow tint (not inked: it lives in the SET collection)."""
    import bmesh
    me = bpy.data.meshes.new(f"{name}_contact_shadow")
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(f"{name}_contact_shadow", me)
    coll.objects.link(ob)
    ob.location = (xy[0], xy[1], surface_z + 0.004)
    ob.scale = (radius, radius * 0.8, 1.0)
    mat = bpy.data.materials.get(f"contact_shadow_{seg.get('_name', 'seg')}")
    if mat is None:
        mat = bpy.data.materials.new(f"contact_shadow_{seg.get('_name', 'seg')}")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        grad = nt.nodes.new("ShaderNodeTexGradient")
        grad.gradient_type = "SPHERICAL"
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
        ramp.color_ramp.elements[1].position = 0.6
        ramp.color_ramp.elements[1].color = (0.62, 0.62, 0.62, 1)   # peak opacity 0.62 at the centre
        emit = nt.nodes.new("ShaderNodeEmission")
        tint = toon.hex_rgb(seg["shadow_tint"])
        emit.inputs["Color"].default_value = (*[c * 0.4 for c in tint], 1.0)
        emit.inputs["Strength"].default_value = 1.0
        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        mixs = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
        nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mixs.inputs["Fac"])
        nt.links.new(transp.outputs["BSDF"], mixs.inputs[1])
        nt.links.new(emit.outputs["Emission"], mixs.inputs[2])
        nt.links.new(mixs.outputs["Shader"], out.inputs["Surface"])
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
        elif hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
        if hasattr(mat, "use_transparent_shadow"):
            mat.use_transparent_shadow = True
    me.materials.append(mat)
    if hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    return ob


def add_props(props, cast_coll, mat_fn, palette):
    """Sheet props placed for scale (loop 18): the bike, fitted like s06 (shots/layout.json)."""
    out = {}
    if "bike" in props:
        with open(os.path.join(ROOT, "shots", "layout.json")) as fh:
            lay = json.load(fh)["s06"]
        b = proxies.bike(cast_coll, mat_fn, palette, seat=tuple(lay["bike_seat"]), bar=tuple(lay["bike_bar"]),
                         crank_len=lay.get("crank_len", 0.12))
        b["root"].location = props["bike"]["at"]
        b["root"].rotation_euler.z = math.radians(props["bike"].get("turn", 0))
        out["bike"] = props["bike"]["at"]
    return out


def add_cast(places, cast_coll, mat_fn, outfit_by_cast, helmets=(), shadow_coll=None, seg=None):
    reports = {}
    for name, pl in places.items():
        x, y, z, turn, pose = pl[:5]
        extra = pl[5] if len(pl) > 5 else {}
        before = set(bpy.data.objects)
        if name in ("coco", "luna"):
            ch = pets.build_pet(name, cast_coll, mat_fn)
            if pose:
                clip = pets.load_clip(pose)
                _k, pm = pets.pose_pet(ch, pets.sample_clip(clip, clip["keys"][-1]["t"]))
                ch["report"]["pose_report"] = dict(pm, pose=pose)   # loop 23: pet pose metrics in the report
        else:
            ch = factory.build_character(name, cast_coll, mat_fn, outfit=outfit_by_cast.get(name),
                                         helmet=name in helmets)
            props = factory.load_skeleton(name).get("props", {})
            if props.get("stop_sign"):  # the crossing guard carries the STOP plate (chars/cast.py)
                ch["report"]["stop_sign"] = cast.build_stop_sign(ch, props["stop_sign"], mat_fn, cast_coll)
            if pose:  # loop 20: named standing poses (chars/poses.py)
                ch["report"]["pose_report"] = poses.pose_character(ch, pose)
            if extra.get("expr") and ch.get("face"):
                faces.set_expression(ch["face"], extra["expr"])
        new = [o for o in bpy.data.objects if o not in before]
        root = place(new, (x, y, z), turn, name)
        staged = stage_extras(ch, root, extra, cast_coll, mat_fn)
        if staged.get("hold_prop"):
            new.append(staged["hold_prop"])
        cast_names = {o.name for o in cast_coll.all_objects} | {o.name for o in new}
        gap0, sz, cxy = surface_contact(new, cast_names)
        lift_cm = 0.0
        if staged.get("fixed_z"):
            gap1 = gap0
        elif gap0 is not None and abs(gap0) > 0.2:
            # loop 26: settle onto the surface actually under the feet (rug, mat, stone, sill, wall cap)
            root.location.z -= gap0 / 100.0
            lift_cm = -gap0
            gap1, sz, cxy = surface_contact(new, cast_names)
            if gap1 is not None and abs(gap1) > 0.2:   # the touching points moved to another surface: once more
                root.location.z -= gap1 / 100.0
                lift_cm -= gap1
                gap1, sz, cxy = surface_contact(new, cast_names)
        else:
            gap1 = gap0
        shadow = None
        if sz is not None and shadow_coll is not None:
            r = 0.2 if name in ("coco", "luna") else 0.3
            contact_shadow(name, cxy, sz, r, shadow_coll, seg)
            shadow = {"surface_z": round(sz, 4), "radius_m": r}
        reports[name] = {"tris": ch["report"].get("tris"), "height_m": ch["report"].get("height_m"),
                         "pose": pose, "at": [x, y, round(root.location.z, 4)],
                         "floor_contact_cm": gap1, "contact_before_settle_cm": gap0,
                         "settled_cm": round(lift_cm, 2), "contact_shadow": shadow,
                         "pose_report": ch["report"].get("pose_report"),
                         "staging": {k: v for k, v in staged.items() if k != "hold_prop"} or None}
    return reports


def stage_extras(ch, root, extra, cast_coll, mat_fn):
    """Loop 32 per-shot staging after place(): lie on the back (head toward the turn direction, face
    up, body height lie_z), or sit with the hips at seat_z + hip_lift (the pose bent the legs), and a
    held prop between the wrists. Both fix the height, so the surface settle is skipped."""
    out = {}
    if extra.get("lie"):
        root.rotation_euler = (math.radians(-90.0), 0.0, root.rotation_euler.z)
        root.location.z = extra.get("lie_z", root.location.z)
        out.update(fixed_z=True, lie=True)
    elif "seat_z" in extra and ch.get("rig") is not None:
        bpy.context.view_layer.update()
        rig = ch["rig"]
        hip = rig.matrix_world @ rig.pose.bones["knee_L"].head
        root.location.z += extra["seat_z"] + extra.get("hip_lift", 0.08) - hip.z
        out.update(fixed_z=True, seat_z=extra["seat_z"])
    hold = extra.get("hold")
    if hold and ch.get("rig") is not None:
        bpy.context.view_layer.update()
        rig = ch["rig"]
        pts = [rig.matrix_world @ rig.pose.bones[f"wrist_{sd}"].tail for sd in ("L", "R")]
        mid = (pts[0] + pts[1]) / 2
        loc = (mid.x + hold.get("offset", [0, 0, 0])[0], mid.y + hold.get("offset", [0, 0, 0])[1],
               mid.z + hold.get("offset", [0, 0, 0])[2])
        rot = [math.radians(a) for a in hold.get("rot_deg", [0, 0, 0])]
        ob = geo.box(f"hold_{hold['prop']}", hold["size"], loc, mat_fn(f"hold_{hold['prop']}", hold["color"]),
                     cast_coll, rot=rot)
        out.update(hold_prop=ob, hold=hold["prop"])
    return out


def build(set_name, tod, with_cast=True, places=None):
    style = story_io.load("style.json")
    cfg = story_io.config()
    seg = style["color_script"]["segments"][tod]
    scene = reset()
    scene.render.engine = toon.eevee_engine_id() or "CYCLES"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = style["render"]["samples_preview"]
    scene.render.resolution_x, scene.render.resolution_y = style["render"]["preview_res"]
    scene.view_settings.view_transform = style["render"]["view_transform"]
    scene.view_settings.exposure = seg.get("exposure", 0.0)
    set_coll = bpy.data.collections.new("SET")
    cast_coll = bpy.data.collections.new("CAST")
    scene.collection.children.link(set_coll)
    scene.collection.children.link(cast_coll)
    mat_fn = mat_factory(style, seg)
    info = BUILDERS[set_name](set_coll, mat_fn, cfg["seed"], props_coll=cast_coll, tod=tod, seg=seg)
    scene.view_settings.exposure += info.get("exposure_offset", 0.0)
    spec = sheet_spec(set_name)
    seg = dict(seg, _name=tod)
    placed = add_cast(places if places is not None else spec["places"], cast_coll, mat_fn, spec["outfits"], spec["helmets"],
                      shadow_coll=set_coll, seg=seg) if with_cast else {}
    if with_cast:
        placed.update(add_props(spec["props"], cast_coll, mat_fn, style["palette"]))
    toon.sky_world(scene, seg)
    toon.key_light(scene, scene.collection, seg)
    return scene, set_coll, cast_coll, info, placed


def aim_camera(scene, loc, target, lens):
    cam = bpy.data.objects.new("set_cam", bpy.data.cameras.new("set_cam"))
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    scene.collection.objects.link(cam)
    factory.aim(cam, tuple(loc), tuple(target))
    scene.camera = cam
    return cam


def check(set_name):
    """Seeded build twice per checked time of day, set + cast (loop 18: was dawn, set only):
    identical scene object count and tris."""
    by_tod = {}
    for tod in sheet_spec(set_name)["check_tods"]:
        out = []
        for _ in range(2):
            scene, _sc, _cc, info, _c = build(set_name, tod, with_cast=True)
            dg = bpy.context.evaluated_depsgraph_get()
            out.append((len(scene.objects), geo.tri_count(list(scene.objects), dg)))
        by_tod[tod] = {"runs": out, "identical": out[0] == out[1]}
    return {"by_tod": by_tod, "identical": all(v["identical"] for v in by_tod.values())}


def sheet(set_name):
    from PIL import Image, ImageDraw
    os.makedirs(OUT, exist_ok=True)
    style = story_io.load("style.json")
    spec = sheet_spec(set_name)
    views = spec["views"]
    by_tod = {}
    for v in views:
        by_tod.setdefault(v[1], []).append(v)
    frames, rep_views, tris_max, info_last, cast_last = {}, [], 0, None, None
    t_render = 0.0
    for tod, vs in by_tod.items():
        scene, set_coll, cast_coll, info, placed = build(set_name, tod)
        dg = bpy.context.evaluated_depsgraph_get()
        tris = geo.tri_count(list(scene.objects), dg)
        tris_max = max(tris_max, tris)
        info_last, cast_last = info, placed
        for label, _tod, loc, target, lens in vs:
            cam = aim_camera(scene, loc, target, lens)
            dist = math.dist(loc, spec["places"][spec["scale_ref"]][:3])
            la = toon.line_art(scene, cast_coll, cam, style, style["render"]["preview_res"][1] / 1080, dist)
            path = os.path.join(OUT, f"_{set_name}_{len(frames)}.png")
            scene.render.filepath = path
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            secs = time.time() - t0
            t_render += secs
            strokes = toon.stroke_count(la, scene.frame_current) if la else 0
            frames[label] = path
            rep_views.append({"label": label, "tod": tod, "cam": loc, "target": target, "lens_mm": lens,
                              "tris": tris, "line_art_strokes": strokes, "render_s": round(secs, 1),
                              "lamp_on": info.get("lamp_light") is not None, "sun_patch": info.get("sun_patch")})
            bpy.data.objects.remove(la)
            bpy.data.objects.remove(cam)
    w, h = style["render"]["preview_res"]
    cols, lab = 2, 18
    rows = (len(frames) + cols - 1) // cols
    img = Image.new("RGB", (cols * w, rows * (h + lab)), (250, 246, 238))
    dr = ImageDraw.Draw(img)
    for i, (label, path) in enumerate(frames.items()):
        x, y = (i % cols) * w, (i // cols) * (h + lab)
        img.paste(Image.open(path).convert("RGB"), (x, y + lab))
        dr.text((x + 6, y + 3), label, fill=(59, 47, 42))
        os.remove(path)
    png = os.path.join(OUT, f"{set_name}_sheet.png")
    img.save(png)
    rep = {"set": set_name, "sheet": os.path.relpath(png, ROOT), "views": rep_views,
           "tris_max_with_cast": tris_max, "tris_budget": 1500000, "set_objects": len(info_last["objects"]),
           "key_props_line_art": info_last["key_props"], "text_objects": info_last["text_objects"],
           "cast": cast_last, "render_s_total": round(t_render, 1),
           "note": info_last.get("note", "")}
    return rep


def main(argv):
    name = argv[0]
    os.makedirs(OUT, exist_ok=True)
    if "--check" in argv:
        rep = check(name)
        print("SETCHECK", json.dumps(rep))
        return rep
    rep = sheet(name)
    rep["determinism"] = check(name) if "--with-check" in argv else None
    with open(os.path.join(OUT, f"{name}_report.json"), "w") as fh:
        json.dump(rep, fh, indent=2)
        fh.write("\n")
    print("SET", json.dumps(rep))
    return rep


if __name__ == "__main__":
    main(sys.argv[1:])
