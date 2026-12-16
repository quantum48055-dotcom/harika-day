"""Rendered key-pose holds (loop 31): every storyboard-card shot that has a set-sheet view
(sets/<set>.json "sheet" views naming a shot) is rendered once from that view, with the set's cast
in their sheet poses (the frames reviewed at the loop 25 check-in), at 1.2x preview size so the
animatic can move a crop window inside it (edit/animatic.py) without upscaling.
Shots that already have a full animated render (state/previews/latest/<id>_preview.mp4) are skipped.

Usage (headless):
  xvfb-run -a python3 render/holds.py               # all card shots with a view
  xvfb-run -a python3 render/holds.py --shots s01,s02
Writes state/previews/latest/holds/<id>.png, holds_build.json, holds.log, and this loop's render
seconds into state/loop_render_s.json (counted by eval G3). Functions only, seeded."""
import json
import math
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy  # noqa: E402

from render import toon  # noqa: E402
from sets import geo, render_set  # noqa: E402
from story import story_io  # noqa: E402

LATEST = os.path.join(ROOT, "state", "previews", "latest")
HOLDS = os.path.join(LATEST, "holds")
SETS = ["bedroom", "street", "school_exterior", "classroom", "dance_hall", "music_room", "garden"]


STAGING_KEYS = ("places", "cover", "lamp_off")


def hold_views(only=()):
    """(set, tod, shot_id, cam, target, lens, view) for every sheet view that names a card shot.
    Loop 32: the view dict may stage its own shot (places / cover / lamp_off) and give its crop move."""
    lens = {s["id"]: s["camera"]["lens_mm"] for s in story_io.shots()}
    out = []
    for set_name in SETS:
        with open(os.path.join(ROOT, "sets", f"{set_name}.json")) as fh:
            views = json.load(fh)["sheet"]["views"]
        for v in views:
            sid = v.get("shot")
            if not sid or (only and sid not in only):
                continue
            if os.path.exists(os.path.join(LATEST, f"{sid}_preview.mp4")):
                continue                                   # animated render wins
            out.append((set_name, v["tod"], sid, v["cam"], v["target"], lens[sid], v))
    return out


def render_holds(only=(), scale=1.2):
    os.makedirs(HOLDS, exist_ok=True)
    style = story_io.load("style.json")
    pw, ph = style["render"]["preview_res"]
    rw, rh = int(round(pw * scale)), int(round(ph * scale))
    groups = {}
    for v in hold_views(only):
        staged = any(k in v[6] for k in STAGING_KEYS)
        groups.setdefault((v[0], v[1], v[2] if staged else None), []).append(v)
    shots, t_render, t_build = {}, 0.0, 0.0
    for (set_name, tod, staged_sid), vs in groups.items():
        t0 = time.time()
        view = vs[0][6] if staged_sid else {}
        places = render_set.view_places(set_name, view) if staged_sid else None
        scene, set_coll, cast_coll, _info, placed = render_set.build(set_name, tod, places=places)
        if staged_sid:
            stage_view(scene, set_coll, view, set_name)
        scene.render.resolution_x, scene.render.resolution_y = rw, rh
        dg = bpy.context.evaluated_depsgraph_get()
        tris = geo.tri_count(list(scene.objects), dg)
        t_build += time.time() - t0
        spec = render_set.sheet_spec(set_name)
        ref = spec["places"][spec["scale_ref"]][:3]
        for _s, _t, sid, cam_loc, target, lens, v in vs:
            cam = render_set.aim_camera(scene, cam_loc, target, lens)
            dist = sum((a - b) ** 2 for a, b in zip(cam_loc, ref)) ** 0.5
            la = toon.line_art(scene, cast_coll, cam, style, rh / 1080, dist)
            path = os.path.join(HOLDS, f"{sid}.png")
            scene.render.filepath = path
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            secs = time.time() - t1
            t_render += secs
            samples = getattr(scene.eevee, "taa_render_samples", 0) if hasattr(scene, "eevee") else 0
            shots[sid] = {"set": set_name, "tod": tod, "cam": cam_loc, "target": target, "lens_mm": lens,
                          "res": [rw, rh], "tris": tris, "eevee_samples": samples,
                          "line_art": la is not None, "line_art_source": "CAST" if la else None,
                          "line_art_strokes": toon.stroke_count(la, scene.frame_current) if la else 0,
                          "render_s": round(secs, 1), "png": os.path.relpath(path, ROOT),
                          "staged": bool(staged_sid), "move": v.get("move"),
                          "cast_poses": {n: (p or {}).get("pose") for n, p in placed.items()
                                         if isinstance(p, dict) and "pose" in p},
                          "staging": {n: p.get("staging") for n, p in placed.items()
                                      if isinstance(p, dict) and p.get("staging")}}
            if la:
                bpy.data.objects.remove(la)
            bpy.data.objects.remove(cam)
    rep = {"kind": "rendered key-pose holds (one frame per shot, cast in set-sheet poses)",
           "scale": scale, "shots": shots, "render_s_total": round(t_render, 1),
           "build_s_total": round(t_build, 1)}
    with open(os.path.join(LATEST, "holds_build.json"), "w") as fh:
        json.dump(rep, fh, indent=2)
        fh.write("\n")
    return rep


def stage_view(scene, set_coll, view, set_name):
    """Loop 32 view staging beyond the cast: a cover (a quilt drawn over a sleeper, an ellipsoid in a
    set colour) and lamp_off (the bedside lamp unlit at night: light and glow rings hidden, shade in
    its daytime colour)."""
    style = story_io.load("style.json")
    with open(os.path.join(ROOT, "sets", f"{set_name}.json")) as fh:
        colors = json.load(fh).get("colors", {})
    for c in view.get("cover", []):
        mat = render_set.mat_factory(style, style["color_script"]["segments"][view["tod"]])(
            f"cover_{c['name']}", colors[c["color"]][c.get("index", 0)] if isinstance(colors[c["color"]], list)
            else colors[c["color"]])
        geo.sphere(f"cover_{c['name']}", 1.0, tuple(c["at"]), mat, set_coll, scale=tuple(c["scale"]),
                   rot=tuple(math.radians(a) for a in c.get("rot_deg", [0, 0, 0])), top_half=c.get("top_half", True))
    if view.get("lamp_off"):
        shade = render_set.mat_factory(style, style["color_script"]["segments"][view["tod"]])(
            "bd_lamp_shade_off", colors["lamp_shade"])
        for ob in scene.objects:
            n = ob.name
            if n.startswith("lamp_light") or n.startswith("lamp_pool"):
                ob.hide_render = True
            elif n.startswith("bedside_lamp_shade"):
                ob.data.materials.clear()
                ob.data.materials.append(shade)


def record_loop_seconds(rep):
    """G3 counts this loop's hold renders (no hand-entered number)."""
    with open(os.path.join(ROOT, "state", "STATE.json")) as fh:
        loop = json.load(fh)["loop"]
    path = os.path.join(ROOT, "state", "loop_render_s.json")
    prev = json.load(open(path)) if os.path.exists(path) else {}
    runs = prev.get("runs", []) if prev.get("loop") == loop else []
    runs.append({"n": len(rep["shots"]), "render_s": rep["render_s_total"]})
    total = round(sum(r["render_s"] for r in runs), 1)   # loop 32: every hold run this loop counts for G3
    with open(path, "w") as fh:
        json.dump({"loop": loop, "check_render_s": total, "runs": runs,
                   "note": f"{len(runs)} hold run(s) this loop (render/holds.py), measured"}, fh)
        fh.write("\n")


def holds_sheet(cols=5, tw=240, th=135):
    """Contact sheet of every hold (shot id + set + time of day) for the Evaluator and the check-ins."""
    from PIL import Image, ImageDraw
    rep = json.load(open(os.path.join(LATEST, "holds_build.json")))
    ids = sorted(rep["shots"])
    rows, lab = (len(ids) + cols - 1) // cols, 16
    img = Image.new("RGB", (cols * tw, rows * (th + lab)), (250, 246, 238))
    dr = ImageDraw.Draw(img)
    for i, sid in enumerate(ids):
        h = rep["shots"][sid]
        x, y = (i % cols) * tw, (i // cols) * (th + lab)
        img.paste(Image.open(os.path.join(ROOT, h["png"])).convert("RGB").resize((tw, th)), (x, y + lab))
        dr.text((x + 4, y + 2), f"{sid} {h['set']} | {h['tod']}", fill=(59, 47, 42))
    os.makedirs(os.path.join(LATEST, "contact_sheets"), exist_ok=True)
    out = os.path.join(LATEST, "contact_sheets", "holds.png")
    img.save(out)
    return out


def main(argv):
    if "--sheet-only" in argv:
        print("HOLDSHEET", holds_sheet())
        return None
    only = tuple(argv[argv.index("--shots") + 1].split(",")) if "--shots" in argv else ()
    rep = render_holds(only)
    record_loop_seconds(rep)
    holds_sheet()
    print("HOLDS", json.dumps({"n": len(rep["shots"]), "render_s": rep["render_s_total"],
                               "build_s": rep["build_s_total"]}))
    return rep


if __name__ == "__main__":
    main(sys.argv[1:])
