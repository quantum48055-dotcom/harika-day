"""Harika's Day evaluator (loop 1 stub, grows each phase).

Usage: python3 eval/run_eval.py [--loop N] [--touched shot_id,shot_id]
Writes state/metrics.json and prints a one-line summary. Exit 0 = all gates pass.
Functions only, no classes. Checks that need artifacts not built yet report "pending":
a pending check neither fails a gate nor earns points.
"""
import ast
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from story import story_io  # noqa: E402  (loop 18: shared cast-name lookup)
FILM_S = 300.0
FILM_TOL_S = 2.0
MAX_SAMPLES = 32
MAX_TRIS = 1_500_000
REQUIRED_DIRS = ["story", "chars/skeletons", "motion/clips", "sets", "shots", "render",
                 "audio", "edit", "colab", "eval", "state", "scripts"]
REQUIRED_SHOT_KEYS = ["id", "start", "dur", "set", "cast", "camera", "action", "audio"]
# Names that would break the "original only" rule if they showed up in story or set data.
IP_TERMS = ["disney", "pixar", "dreamworks", "peppa", "bluey", "dora", "pokemon", "nickelodeon",
            "cartoon network", "hello kitty", "mickey", "elsa", "chhota bheem", "nike", "adidas",
            "coca-cola", "pepsi", "mcdonald", "lego"]
REAL_PLACE_TERMS = ["openstreetmap", "google maps", "osm.org", "street view", "lat:", "lon:",
                    "latitude", "longitude"]
PERIL_TERMS = ["crash", "falls off", "injur", "blood", "scary", "monster", "chase", "lost",
               "cry in fear", "danger"]


def rel(path):
    return os.path.join(ROOT, path)


def load_json(path):
    with open(rel(path)) as fh:
        return json.load(fh)


def read_text(path):
    with open(rel(path), encoding="utf-8") as fh:
        return fh.read()


def python_files():
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        out += [os.path.join(base, f) for f in files if f.endswith(".py")]
    return sorted(out)


def json_files():
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        out += [os.path.join(base, f) for f in files if f.endswith(".json")]
    return sorted(out)


# ---------------------------------------------------------------- gates

def gate_g1(env, touched):
    """Touched shots build + render headless. Loop 1: the headless probe render must work."""
    notes = []
    ok = env.get("preview_engine") in ("eevee", "cycles-proxy")
    notes.append(f"preview engine {env.get('preview_engine')}")
    for shot_id in touched:
        log = rel(f"state/previews/latest/{shot_id}.log")
        if not os.path.exists(log) or "Traceback" in open(log).read():
            ok = False
            notes.append(f"{shot_id}: missing log or traceback")
        for art in (f"{shot_id}_preview.mp4", f"{shot_id}_build.json", f"contact_sheets/{shot_id}.png"):
            if not os.path.exists(rel(f"state/previews/latest/{art}")):
                ok = False
                notes.append(f"{shot_id}: missing {art}")
        sheet, build = (rel(f"state/previews/latest/{a}") for a in (f"contact_sheets/{shot_id}.png",
                                                                      f"{shot_id}_build.json"))
        if os.path.exists(sheet) and os.path.exists(build) and os.path.getmtime(sheet) < os.path.getmtime(build):
            ok = False      # loop 13: the contact sheet must be rebuilt after the shot
            notes.append(f"{shot_id}: contact sheet older than the build")
        keys = rel(f"state/previews/latest/{shot_id}_keys")
        n_keys = len(os.listdir(keys)) if os.path.isdir(keys) else 0
        if n_keys != 8:
            ok = False
        notes.append(f"{shot_id}: {n_keys} keyframes")
    h_ok, h_notes = holds_check()
    return {"pass": ok and h_ok, "notes": notes + h_notes}


def holds_check():
    """Loop 31: rendered key-pose holds (render/holds.py) must render headless: a clean holds.log and a png
    for every shot in holds_build.json, each at most budget samples with Line Art from CAST."""
    path = "state/previews/latest/holds_build.json"
    if not os.path.exists(rel(path)):
        # loop 32: holds are expected once render/holds.py exists; a missing build report fails G1
        if os.path.exists(rel("render/holds.py")):
            return False, ["holds: render/holds.py present but holds_build.json missing"]
        return True, []
    rep, ok, notes = load_json(path), True, []
    log = rel("state/previews/latest/holds.log")
    if not os.path.exists(log) or "Traceback" in open(log).read():
        ok = False
        notes.append("holds: missing holds.log or traceback")
    missing = [sid for sid, h in rep.get("shots", {}).items() if not os.path.exists(rel(h["png"]))]
    bad_la = [sid for sid, h in rep.get("shots", {}).items() if h.get("line_art") and h.get("line_art_source") != "CAST"]
    over = [sid for sid, h in rep.get("shots", {}).items() if h.get("eevee_samples", 0) > MAX_SAMPLES
            or h.get("tris", 0) > MAX_TRIS]
    ok = ok and not missing and not bad_la and not over
    notes.append(f"holds: {len(rep.get('shots', {}))} rendered, missing {missing}, line art off CAST {bad_la}, "
                 f"over budget {over}, render {rep.get('render_s_total')}s")
    return ok, notes


KNOWN_SETS = ["bedroom", "street", "school_exterior", "classroom", "dance_hall", "music_room",
              "garden", "end_card"]
SHOT_DUR_RANGE = (6.0, 12.0)


def shots_list():
    shots = load_json("story/shots.json")
    return shots.get("shots", shots) if isinstance(shots, dict) else shots


def narration_doc():
    doc = load_json("story/narration.json")
    return doc if isinstance(doc, dict) else {"lines": doc}


def word_count(text):
    return len(re.findall(r"[A-Za-z0-9{}'_]+", text))


def gate_g2():
    """Continuity over shots.json + narration.json."""
    if not os.path.exists(rel("story/shots.json")):
        return {"pass": True, "pending": True, "notes": ["story/shots.json not written yet (loop 2)"]}
    notes = []
    shots = shots_list()
    total = sum(float(s.get("dur", 0)) for s in shots)
    ok = abs(total - FILM_S) <= FILM_TOL_S
    notes.append(f"film {total:.1f}s, {len(shots)} shots")
    t = 0.0
    alias = story_io.cast_alias()
    for s in shots:
        missing = [k for k in REQUIRED_SHOT_KEYS if s.get(k) in (None, "", [], {})]
        if missing:
            ok = False
            notes.append(f"{s.get('id', '?')} missing {missing}")
        if abs(float(s.get("start", -1)) - t) > 1e-6:
            ok = False
            notes.append(f"{s.get('id', '?')} starts at {s.get('start')} not {t:g} (gap/overlap)")
        t += float(s.get("dur", 0))
        if s.get("set") not in KNOWN_SETS:
            ok = False
            notes.append(f"{s.get('id', '?')} unknown set {s.get('set')}")
        # every cast name resolves (story_io.resolve_cast, cast_alias read once) to a factory skeleton
        for m in story_io.resolve_cast(s.get("cast", []), alias):
            if not os.path.exists(rel(f"chars/skeletons/{m}.json")):
                ok = False
                notes.append(f"{s.get('id', '?')} cast {m} has no skeleton")
    if os.path.exists(rel("story/narration.json")):
        doc = narration_doc()
        lines = doc["lines"]
        wps = float(doc.get("fallback_wps", 2.0))
        ids = [ln.get("line_id") for ln in lines]
        if len(ids) != len(set(ids)):
            ok = False
            notes.append("duplicate line_id")
        by_id = {s["id"]: s for s in shots}
        spans = [(float(s["start"]), float(s["start"]) + float(s["dur"])) for s in shots]
        for ln in lines:
            a, b = float(ln["start"]), float(ln["start"]) + float(ln["max_dur"])
            if not any(lo - 1e-6 <= a and b <= hi + 1e-6 for lo, hi in spans):
                ok = False
                notes.append(f"line {ln.get('line_id')} crosses a shot cut")
            sh = by_id.get(ln.get("shot"))
            if ln.get("shot") and (not sh or not (sh["start"] - 1e-6 <= a and b <= sh["start"] + sh["dur"] + 1e-6)):
                ok = False
                notes.append(f"line {ln.get('line_id')} not inside its shot {ln.get('shot')}")
            need = word_count(ln["text"]) / wps
            if need > float(ln["max_dur"]) + 1e-6:
                ok = False
                notes.append(f"line {ln.get('line_id')} needs {need:.1f}s at {wps:g} w/s > max_dur {ln['max_dur']}")
        for s in shots:
            for cue in s.get("audio", []):
                if cue.startswith("vo:") and cue[3:] not in ids:
                    ok = False
                    notes.append(f"{s['id']} cue {cue} has no narration line")
    anim = "state/previews/latest/animatic_edl.json"
    if os.path.exists(rel(anim)):
        meta = load_json(anim)
        if abs(meta.get("duration_s", 0) - FILM_S) > FILM_TOL_S:
            ok = False
        notes.append(f"animatic {meta.get('duration_s')}s, rendered {meta.get('rendered_shots')}, "
                     f"holds {len(meta.get('hold_shots', []))}, cards {meta.get('card_shots')}")
        by_id = {s["id"]: s for s in shots}
        for n in meta.get("narration", []):
            sh = by_id.get(n["shot"])
            if not sh or n["start"] < sh["start"] - 1e-6 or n["start"] + n["dur"] > sh["start"] + sh["dur"] + 1e-6:
                ok = False
                notes.append(f"animatic narration {n['line_id']} outside its shot")
        if [e["shot"] for e in meta.get("edl", [])] != [s["id"] for s in shots]:
            ok = False
            notes.append("animatic shot order differs from shots.json")
    return {"pass": ok, "notes": notes}


def loop_preview_seconds(b, touched):
    """Loop 29: the 10-minute budget is per loop, touched shots only (spec G3). budget.json keeps every
    shot ever rendered, so sum only the touched shots' renders plus this loop's check renders
    (state/loop_render_s.json, written by hand or by the Student: {"loop": N, "check_render_s": s})."""
    extra = rel("state/loop_render_s.json")
    if not touched:
        # loop 31: a loop that renders only holds counts this loop's measured renders, not every shot ever
        cur = load_json("state/STATE.json").get("loop")
        if os.path.exists(extra) and load_json("state/loop_render_s.json").get("loop") == cur:
            return round(load_json("state/loop_render_s.json").get("check_render_s", 0), 1)
        return b.get("preview_render_s", 0)
    tot = sum((b.get("shots", {}).get(s) or {}).get("preview_render_s", 0) for s in touched)
    extra = rel("state/loop_render_s.json")
    if os.path.exists(extra):
        tot += load_json("state/loop_render_s.json").get("check_render_s", 0)
    return round(tot, 1)


def gate_g3(touched=()):
    """Budget: samples, tris, preview time. Reads state/previews/latest/budget.json if present."""
    path = "state/previews/latest/budget.json"
    if not os.path.exists(rel(path)):
        return {"pass": True, "pending": True, "notes": ["no shots rendered yet"]}
    b = load_json(path)
    secs = loop_preview_seconds(b, touched)
    ok = (b.get("eevee_samples", 0) <= MAX_SAMPLES and b.get("max_tris", 0) <= MAX_TRIS and secs <= 600)
    notes = [f"samples {b.get('eevee_samples')}, max tris {b.get('max_tris')}, preview this loop {secs}s "
             f"(touched {', '.join(touched) or 'all'}; all shots ever {b.get('preview_render_s')}s)"]
    for sid, sb in b.get("shots", {}).items():
        if sb.get("line_art") and sb.get("line_art_source") != "CAST":
            ok = False
            notes.append(f"{sid}: Line Art source {sb.get('line_art_source')} is not the CAST collection")
    return {"pass": ok, "notes": notes}


def story_text():
    parts = []
    for path in ("story/beats.md", "story/script.md", "story/shots.json", "story/narration.json"):
        if os.path.exists(rel(path)):
            parts.append(read_text(path).lower())
    for base, _, files in os.walk(rel("sets")):
        for f in files:
            if f.endswith((".json", ".py", ".md")):
                parts.append(open(os.path.join(base, f), encoding="utf-8").read().lower())
    return "\n".join(parts)


def gate_g4(cfg):
    """Look + safety automated checks (Evaluator adds the visual check once frames exist)."""
    notes = []
    ok = True
    text = story_text()
    for term in IP_TERMS:
        if re.search(r"\b" + re.escape(term), text):
            ok = False
            notes.append(f"IP term '{term}' in story/set data")
    for term in REAL_PLACE_TERMS:
        if term in text:
            ok = False
            notes.append(f"real-place marker '{term}'")
    for term in PERIL_TERMS:
        if term in text:
            ok = False
            notes.append(f"peril word '{term}'")
    if os.path.exists(rel("story/shots.json")):
        shots = load_json("story/shots.json")
        shots = shots.get("shots", shots) if isinstance(shots, dict) else shots
        for s in shots:
            blob = json.dumps(s).lower()
            if "crossing" in s.get("action", "").lower() and not all(
                    w in blob for w in ("stop", "look", "crossing_guard")):
                ok = False
                notes.append(f"{s['id']}: crossing shot without stop + look + crossing guard")
            if "bike" in s.get("action", "").lower() and "helmet" not in blob:
                ok = False
                notes.append(f"{s['id']}: bike shot without helmet")
        street_spec = load_json("sets/street.json") if os.path.exists(rel("sets/street.json")) else None
        for s in shots:
            bpath = f"state/previews/latest/{s['id']}_build.json"
            if not os.path.exists(rel(bpath)):
                continue
            br = load_json(bpath)
            if "bike" in s.get("props", []) and "helmet" not in br.get("cast", []):
                ok = False
                notes.append(f"{s['id']}: built bike shot without a helmet")
            if "coco_y_range" in br and street_spec and s.get("set") == "street":
                lo = street_spec["road_width_m"] / 2
                hi = lo + street_spec["footpath_width_m"]
                y0, y1 = br["coco_y_range"]
                if not (lo <= y0 and y1 <= hi):
                    ok = False
                    notes.append(f"{s['id']}: Coco off the footpath (y {y0:.2f}..{y1:.2f}, footpath {lo}..{hi})")
                else:
                    notes.append(f"{s['id']}: Coco stays on the footpath")
        if cfg.get("public_cut") and cfg.get("school_sign", "").lower() in text:
            ok = False
            notes.append("PUBLIC_CUT on but real school sign present")
    nk_ok, nk_notes = neckline_coverage()
    ok = ok and nk_ok
    notes += nk_notes
    notes.append("visual check pending (no frames)" if not os.path.exists(
        rel("state/previews/latest/contact_sheets")) else "visual check: see contact sheets")
    return {"pass": ok, "notes": notes}


NECKLINE_MAX_DEPTH_M = 0.045  # loop 8: age-appropriate scoop for an 8-year-old


def neckline_coverage():
    """Loop 8 (G4 kid-safety): every built outfit neckline is a shallow scoop (edge drop from
    shoulder line to front <= NECKLINE_MAX_DEPTH_M) and no outfit uses the old deep prism cut.
    The Evaluator still checks coverage visually on every outfit."""
    notes, ok = [], True
    sk_dir = rel("chars/skeletons")
    for f in sorted(os.listdir(sk_dir)) if os.path.isdir(sk_dir) else []:
        if not f.endswith(".json") or os.path.getsize(os.path.join(sk_dir, f)) == 0:
            continue
        sk = load_json(f"chars/skeletons/{f}")
        for oname, o in (sk.get("outfits") or {}).items():
            for pc in o.get("pieces", []):
                nk = pc.get("neckline")
                if nk and nk.get("type") != "ellipsoid":
                    ok = False
                    notes.append(f"{sk.get('name')} {oname}/{pc['id']}: neckline is not the scoop cut")
    out = rel("chars/out")
    for f in sorted(os.listdir(out)) if os.path.isdir(out) else []:
        if not (f.endswith(".json") and "_report" in f):
            continue
        for pid, nk in ((load_json(f"chars/out/{f}").get("outfit") or {}).get("necklines") or {}).items():
            d = nk.get("depth_m")
            if d is None or d > NECKLINE_MAX_DEPTH_M:
                ok = False
                notes.append(f"{f} {pid}: neckline depth {d} m > {NECKLINE_MAX_DEPTH_M}")
            else:
                notes.append(f"{f} {pid}: neckline scoop depth {d} m (<= {NECKLINE_MAX_DEPTH_M})")
    return ok, notes


def score_animation_auto():
    """Loop 8: measured riding mechanics from the shot build reports (at most 3 automated
    points; timing, arcs, pets and secondary motion come from the Evaluator)."""
    pts, notes, worst = 0, [], None
    lat = rel("state/previews/latest")
    for f in sorted(os.listdir(lat)) if os.path.isdir(lat) else []:
        if not f.endswith("_build.json"):
            continue
        rd = load_json(f"state/previews/latest/{f}").get("rider")
        if not rd:
            continue
        sync, foot = rd.get("bike_sync_err_deg"), rd.get("foot_to_pedal_cm")
        worst = sync if worst is None else max(worst, sync or 0)
        got = (2 if sync is not None and sync <= 1.0 else 0) + (1 if foot is not None and foot <= 2.0 else 0)
        pts = max(pts, got)
        notes.append(f"{f[:-11]}: bike_sync_err_deg {sync}, foot_to_pedal_cm {foot}, "
                     f"hand_to_grip_cm {rd.get('hand_to_grip_cm')}, unreachable frames {rd.get('unreachable_frames')}")
    if not notes:
        notes.append("animation (25) pending artifacts")
    return min(pts, 3), notes, worst


# ---------------------------------------------------------------- scored categories

HOBBY_WORDS = {"drawing": ["draw", "sketch"], "dance": ["dance", "adavu"], "music": ["swara", "tanpura", "sing"]}


def beat_windows():
    rows = [ln for ln in read_text("story/beats.md").splitlines() if re.match(r"^\s*-?\s*\d:\d\d", ln)]
    out = []
    for row in rows:
        m = re.search(r"(\d):(\d\d)\D+(\d):(\d\d)", row)
        if m:
            a, b, c, d = (int(x) for x in m.groups())
            out.append((a * 60 + b, c * 60 + d))
    return out


def score_story():
    pts, notes = 0, []
    if os.path.exists(rel("story/beats.md")):
        beats = beat_windows()
        if len(beats) >= 7:
            pts += 2
        notes.append(f"beat sheet {len(beats)} beats")
    have_shots = os.path.exists(rel("story/shots.json"))
    have_lines = os.path.exists(rel("story/narration.json"))
    if have_shots:
        shots = shots_list()
        sub = 0
        lo, hi = SHOT_DUR_RANGE
        if 25 <= len(shots) <= 35 and all(lo <= float(s["dur"]) <= hi for s in shots):
            sub += 1
        else:
            notes.append(f"{len(shots)} shots or a shot outside {lo:g}-{hi:g}s")
        uncovered = []
        for i, (a, b) in enumerate(beat_windows()):
            beat = f"b{i + 1}"
            mine = [s for s in shots if s.get("beat") == beat]
            if not mine or abs(mine[0]["start"] - a) > 2 or abs(mine[-1]["start"] + mine[-1]["dur"] - b) > 2:
                uncovered.append(beat)
        if not uncovered:
            sub += 1
        else:
            notes.append(f"beats off their windows: {uncovered}")
        casts = {c for s in shots for c in s.get("cast", [])}
        blob = " ".join(s.get("action", "") for s in shots).lower()
        hobbies = [h for h, words in HOBBY_WORDS.items() if any(w in blob for w in words)]
        if {"harika", "coco", "luna"} <= casts and len(hobbies) == 3:
            sub += 1
        else:
            notes.append(f"pets/hobbies: cast {sorted(casts)}, hobbies {hobbies}")
        cfg = load_json("story/config.json")
        raw_sign = cfg.get("school_sign", "").lower()
        if raw_sign and raw_sign in (read_text("story/shots.json") + read_text("story/narration.json")).lower():
            notes.append("school sign hard-coded; use {SCHOOL_SIGN} so PUBLIC_CUT swaps it")
        else:
            sub += 1
        pts += sub
    else:
        notes.append("story/shots.json pending")
    if have_lines:
        lines = narration_doc()["lines"]
        speakers = {ln.get("speaker") for ln in lines}
        if lines and all(re.match(r"^[a-z]\d{3}$", ln.get("line_id", "")) for ln in lines) and "harika" in speakers:
            pts += 3
        else:
            notes.append("narration ids not stable pattern or no Harika lines")
    else:
        notes.append("story/narration.json pending")
    if os.path.exists(rel("story/script.md")) and have_shots and have_lines:
        script = read_text("story/script.md")
        absent = [s["id"] for s in shots_list() if s["id"].upper() not in script]
        absent += [ln["line_id"] for ln in narration_doc()["lines"] if ln["line_id"] not in script]
        if not absent:
            pts += 3
        else:
            notes.append(f"script.md stale, missing {absent[:5]} (re-run story/make_script.py)")
    else:
        notes.append("story/script.md pending")
    notes.append("visual readability (8) pending frames")
    return min(pts, 20), notes


def score_look_plan():
    """Look (15): up to 3 points for style.json before frames exist; frames score the rest."""
    if not os.path.exists(rel("story/style.json")):
        return 0, ["story/style.json pending", "frames (12) pending"]
    st = load_json("story/style.json")
    pts, notes = 0, []
    shots = shots_list() if os.path.exists(rel("story/shots.json")) else []
    segs = st.get("color_script", {}).get("segments", {})
    tods = {s.get("tod") for s in shots}
    if shots and tods <= set(segs) and all("key_color" in v and "shadow_tint" in v for v in segs.values()):
        pts += 1
    else:
        notes.append(f"color script missing {sorted(tods - set(segs))}")
    owners = {}
    for name, o in st.get("outfits", {}).items():
        for sid in o.get("shots", []):
            owners.setdefault(sid, []).append(name)
    unowned = [s["id"] for s in shots if s["id"] not in owners or len(owners[s["id"]]) != 1]
    if shots and not unowned:
        pts += 1
    else:
        notes.append(f"outfit not exactly one for {unowned[:5]}")
    la = st.get("line_art", {})
    if (la.get("weights_px_1080") and "characters" in la.get("targets", "")
            and st.get("toon_ramp", {}).get("stops")
            and st.get("render", {}).get("samples_final", 99) <= MAX_SAMPLES):
        pts += 1
    else:
        notes.append("line weights / toon ramp / samples incomplete")
    lum_bad = shadow_luminance_violations(st)
    if lum_bad is not None and not lum_bad:
        notes.append("toon shadows darken every palette colour in every segment (<= ratio x base)")
    elif lum_bad:
        pts = max(0, pts - 1)
        notes.append(f"toon shadow brighter than allowed: {lum_bad[:4]}")
    for bj in sorted(os.listdir(rel("state/previews/latest"))) if os.path.isdir(rel("state/previews/latest")) else []:
        if bj.endswith("_build.json"):
            b = load_json(f"state/previews/latest/{bj}")
            if b.get("line_art") and not b.get("line_art_strokes"):
                pts = max(0, pts - 1)
                notes.append(f"{bj}: Line Art built but stroke count missing/zero")
            wp = b.get("wheel_parts")
            if "bike" in b.get("cast", []):
                if wp and wp.get("spokes", 0) >= 3 and wp.get("hub") and wp.get("spokes_line_art_usage") == ["EXCLUDE"]:
                    notes.append(f"{bj}: wheels = {wp['tyre']} + hub + {wp['spokes']} un-inked spokes")
                else:
                    notes.append(f"{bj}: wheel spokes/hub missing or inked (loop 4 penalty)")
    sheets = rel("state/previews/latest/contact_sheets")
    if os.path.isdir(sheets) and os.listdir(sheets):
        notes.append(f"frames: {len(os.listdir(sheets))} contact sheet(s); visual points (12) come from the Evaluator")
    else:
        notes.append("frames (12) pending")
    return pts, notes


def shadow_luminance_violations(st):
    """Acceptance (loop 4): every toon shadow colour has luminance <= shadow_max_lum_ratio x base,
    for every palette colour in every colour-script segment. Uses render/toon.py's own maths
    (pure functions, imported without bpy) so eval and build cannot drift."""
    try:
        import importlib.util
        import types
        if "bpy" not in sys.modules:
            sys.modules["bpy"] = types.ModuleType("bpy")  # toon's colour maths needs no bpy
        spec = importlib.util.spec_from_file_location("toon_eval", rel("render/toon.py"))
        toon = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(toon)
    except Exception as err:  # noqa: BLE001
        return [f"toon import failed: {err}"]
    if not hasattr(toon, "shadow_color"):
        return None
    ramp = st.get("toon_ramp", {})
    ratio = ramp.get("shadow_max_lum_ratio", 0.8)
    bad = []
    cols = {k: v for k, v in st.get("palette", {}).items() if isinstance(v, str) and v.startswith("#")}
    for sname, seg in st.get("color_script", {}).get("segments", {}).items():
        tint = toon.hex_rgb(seg["shadow_tint"])
        for cname, hx in cols.items():
            base = toon.hex_rgb(hx)
            sh = toon.shadow_color(base, tint, ramp.get("shadow_mix", 0.55), ratio)
            if toon.luminance(sh) > ratio * toon.luminance(base) + 1e-6:
                bad.append(f"{sname}/{cname}")
    return bad


def score_character():
    """Character appeal (20): automated factory checks give at most 4 points (the rig exists and
    is on-model in size); appeal itself (faces, hair, outfits, silhouettes) comes from the
    Evaluator's look at the turnaround and shots."""
    out = rel("chars/out")
    reps = sorted(f for f in os.listdir(out) if f.endswith("_report.json")) if os.path.isdir(out) else []
    if not reps or not os.path.exists(rel("chars/factory.py")):
        return 0, ["character factory pending (proxies only)"]
    pts, notes = 0, []
    for f in reps:
        r = load_json(f"chars/out/{f}")
        if "height_m" not in r:
            continue  # loop 16: cast_report.json and other non-character reports
        name = r.get("character")
        ok_h = abs(r.get("height_m", 0) - r.get("height_target_m", 1)) <= 0.03 * r.get("height_target_m", 1)
        ok_heads = (r.get("heads_tall_target") is None
                    or abs(r.get("heads_tall", 0) - r["heads_tall_target"]) <= 0.3)
        ok_rig = r.get("bones", 0) >= 15 and r.get("zero_weight_verts", 1) == 0
        ok_def = (r.get("deform_check_m") or 0) > 0.05
        ok_turn = bool(r.get("turnaround")) and os.path.exists(rel(r["turnaround"]))
        got = sum((ok_h, ok_heads, ok_rig, ok_def))
        notes.append(f"{name}: height {r.get('height_m')} m, {r.get('heads_tall')} heads, "
                     f"{r.get('bones')} bones, zero-weight {r.get('zero_weight_verts')}, "
                     f"deform {r.get('deform_check_m')} m, turnaround {'yes' if ok_turn else 'no'}")
        pts = max(pts, got if ok_turn else min(got, 2))
        fc_ok, fc_notes = face_controls(r)
        if fc_ok:
            pts = max(pts, min(got, 4) + 1)
        notes += fc_notes
        ho_ok, ho_notes = hair_outfit(r)
        if fc_ok and ho_ok:
            pts = max(pts, min(got, 4) + 2)
        notes += ho_notes
        hs_ok, hs_notes = helmet_school(name)
        if fc_ok and ho_ok and hs_ok:
            pts = max(pts, min(got, 4) + 3)
        notes += hs_notes
    notes.append("appeal (dance/evening outfits, other cast, on-model in shots) pending: Evaluator scores the rest")
    return min(pts, 7), notes


def helmet_school(name):
    """Loop 7: helmet on the head bone, clear of the hair, front edge above the brows; school
    outfit pieces rig-deformed with style.json colours; no hand verts inside the skirt/hem."""
    path = f"chars/out/{name}_report_school_helmet.json"
    if not os.path.exists(rel(path)):
        return False, [f"{name}: helmet + school outfit pending"]
    r = load_json(path)
    h, o = r.get("helmet") or {}, r.get("outfit") or {}
    cols = load_json("story/style.json").get("outfits", {}).get("school", {}).get("colors")
    ok = bool(h.get("on_head_bone") and h.get("clears_hair") and h.get("above_brow")
              and o.get("outfit") == "school" and o.get("deformed_by_rig") and o.get("colors") == cols
              and o.get("hand_clip_verts", 1) == 0)
    return ok, [f"{name} helmet {len(h.get('objects', []))} parts on head bone {h.get('on_head_bone')}, "
                f"clears hair {h.get('clears_hair')}, above brow {h.get('above_brow')}; school outfit "
                f"{len(o.get('objects', []))} pieces, colours match {o.get('colors') == cols}, "
                f"hand clip verts {o.get('hand_clip_verts')}"]


def hair_outfit(r):
    """Loop 6: hair on the head bone with the fringe above the brows (brow top incl. raise), and
    an outfit whose pieces all deform with the rig and whose colours match story/style.json."""
    h, o = r.get("hair"), r.get("outfit")
    if not h or not o:
        return False, [f"{r.get('character')}: hair/outfit pending"]
    style_cols = load_json("story/style.json").get("outfits", {}).get(o.get("outfit"), {}).get("colors")
    fringe_ok = h.get("brow_top_el_deg") is None or h.get("fringe_el_deg", 0) > h["brow_top_el_deg"]
    ok = bool(h.get("on_head_bone") and fringe_ok and o.get("deformed_by_rig") and o.get("colors") == style_cols)
    return ok, [f"{r.get('character')} hair {len(h.get('objects', []))} parts on head bone {h.get('on_head_bone')}, "
                f"fringe {h.get('fringe_el_deg')} deg vs brow top {h.get('brow_top_el_deg')} deg; outfit "
                f"{o.get('outfit')} {len(o.get('objects', []))} pieces, rig-deformed {o.get('deformed_by_rig')}, "
                f"colours match style {o.get('colors') == style_cols}"]


FACE_KEYS = {"lids": ["blink"], "mouth": ["A", "I", "U", "E", "O", "smile"]}


def face_controls(r):
    """Spec face controls: eyes with iris/pupil, blink key, brows, visemes A I U E O smile,
    look-at on both eyes, all on the head bone, and the expression sheet shows each change."""
    f = r.get("face")
    if not f:
        return False, [f"{r.get('character')}: face pending"]
    missing = [f"{obj}:{k}" for obj, keys in FACE_KEYS.items() for k in keys
               if k not in f.get("shape_keys", {}).get(obj, [])]
    # loop 16: cast face parts carry an "<n>_" prefix (1_brows); compare on the bare part name
    parts = {re.sub(r"^\d+_", "", p) for p in f.get("parts", [])}
    need = {"eyeball", "iris", "pupil", "lids", "brows", "mouth"}
    look = len(f.get("look_at", {}).get("constrained", [])) >= 2
    diffs = r.get("expression_mean_pixel_change", {})
    still = [k for k, v in diffs.items() if v <= 0.02]
    sheet = r.get("expression_sheet") and os.path.exists(rel(r["expression_sheet"]))
    ok = not missing and need <= parts and look and f.get("all_on_head_bone") and sheet and not still
    note = (f"{r.get('character')} face: parts {sorted(parts)}, keys {f.get('shape_keys')}, look-at "
            f"{'yes' if look else 'NO'}, head bone {f.get('all_on_head_bone')}, sheet {'yes' if sheet else 'no'}")
    if missing or still or not need <= parts:
        note += f"; missing {missing + sorted(need - parts)}; unchanged panels {still}"
    return bool(ok), [note]


def score_code_health():
    pts, notes = 0, []
    classes = []
    for f in python_files():
        try:
            tree = ast.parse(open(f, encoding="utf-8").read())
        except SyntaxError as exc:
            classes.append(f"{os.path.relpath(f, ROOT)} syntax error {exc.lineno}")
            continue
        classes += [f"{os.path.relpath(f, ROOT)}:{n.lineno}" for n in ast.walk(tree)
                    if isinstance(n, ast.ClassDef)]
    if not classes:
        pts += 3
    else:
        notes.append("classes found: " + ", ".join(classes[:5]))
    bad_json = []
    for f in json_files():
        try:
            json.load(open(f))
        except ValueError:
            bad_json.append(os.path.relpath(f, ROOT))
    if not bad_json:
        pts += 2
    else:
        notes.append("bad json: " + ", ".join(bad_json))
    if os.path.exists(rel("README.md")) and all(d.split("/")[0] in read_text("README.md")
                                                  for d in REQUIRED_DIRS):
        pts += 2
    else:
        notes.append("README missing or not listing the layout")
    unseeded = []
    for f in python_files():
        src = open(f, encoding="utf-8").read()
        if re.search(r"\brandom\.(random|uniform|choice|randint)\(", src) and "seed" not in src:
            unseeded.append(os.path.relpath(f, ROOT))
    if not unseeded:
        pts += 1
    else:
        notes.append("unseeded randomness: " + ", ".join(unseeded))
    st = load_json("state/STATE.json")
    if all(k in st for k in ("loop", "last_kept", "best", "kept_commits", "lock")):
        pts += 2
    else:
        notes.append("STATE.json schema incomplete")
    missing_dirs = [d for d in REQUIRED_DIRS if not os.path.isdir(rel(d))]
    if missing_dirs:
        pts = max(0, pts - 2)
        notes.append("missing dirs: " + ", ".join(missing_dirs))
    return pts, notes


def film_seconds():
    if not os.path.exists(rel("story/shots.json")):
        return None
    return sum(float(s.get("dur", 0)) for s in shots_list())


def preview_seconds(touched=()):
    path = "state/previews/latest/budget.json"
    return loop_preview_seconds(load_json(path), touched) if os.path.exists(rel(path)) else 0


def pending_category(name, maxpts):
    return 0, [f"{name} ({maxpts}) pending artifacts"]


# ---------------------------------------------------------------- sound (loop 33)

def animatic_audio(sr=16000):
    """Decoded animatic soundtrack as mono float32 at sr (None if no animatic or no audio)."""
    import subprocess
    import numpy as np
    path = rel("state/previews/latest/animatic.mp4")
    if not os.path.exists(path):
        return None
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", str(sr),
                        "-f", "f32le", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return None
    return np.frombuffer(r.stdout, dtype="<f4")


def animatic_loudness():
    import subprocess
    path = rel("state/previews/latest/animatic.mp4")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-map", "0:a:0", "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", txt)
    p = re.search(r"Peak:\s+(-?[\d.]+) dBFS", txt)
    return (float(i.group(1)) if i else None), (float(p.group(1)) if p else None)


def drone_check(x, sr, shots, tonic):
    """Tanpura shots: Sa and Pa (+-2 %) stand >= 12 dB over the median 60-1000 Hz spectrum."""
    import numpy as np
    out, ok = {}, True
    for s in shots:
        if not any(a.startswith("music:") and "tanpura" in a for a in s["audio"]):
            continue
        seg = x[int((s["start"] + 0.5) * sr): int((s["start"] + s["dur"]) * sr)]
        if len(seg) < sr:
            continue
        mag = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        f = np.fft.rfftfreq(len(seg), 1 / sr)
        band = (f >= 60) & (f <= 1000)
        med = np.median(mag[band]) + 1e-12
        lvl = {}
        for name, hz in (("sa", tonic), ("pa", tonic * 0.75)):
            m = (f >= hz * 0.98) & (f <= hz * 1.02)
            lvl[name] = round(float(20 * np.log10(mag[m].max() / med)), 1)
        out[s["id"]] = lvl
        ok = ok and min(lvl.values()) >= 12
    return ok, out


def tala_offsets(x, sr, build):
    """Adi tala click regions: onsets in the click band (2-5 kHz, above most tanpura partials) matched to the beat
    grid. Returns (offsets in frames of the onset nearest each beat found within +-3 frames, beats in the
    regions, onsets that sit off the grid)."""
    import numpy as np
    from scipy.signal import butter, sosfilt, find_peaks
    from motion import beat_grid
    grid = build["grid"]
    fps = int(grid.get("fps", 24))
    sos = butter(4, [2000, 5000], "bandpass", fs=sr, output="sos")
    offs, n_beats, off_grid = [], 0, 0
    for reg in build["regions"]:
        if reg["cue"] != "adi_tala_click":
            continue
        a, b = int(reg["start"] * sr), int(reg["end"] * sr)
        k = int(0.004 * sr)
        env = np.convolve(np.abs(sosfilt(sos, x[a:b])), np.ones(k) / k, "same")
        pk, _ = find_peaks(env, height=env.max() * 0.15, distance=int(0.12 * sr))
        onsets = []
        for p in pk:                                   # onset = first rise above half the peak, before it
            lo = max(0, p - int(0.05 * sr))
            above = np.nonzero(env[lo:p + 1] >= env[p] * 0.5)[0]
            onsets.append((lo + (above[0] if len(above) else p - lo)) / sr + reg["start"])
        beats = beat_grid.beats(reg["start"], reg["end"], grid)
        n_beats += len(beats)
        for bt in beats:
            near = [(t - bt["t"]) * fps for t in onsets if abs(t - bt["t"]) * fps <= 3]
            if near:
                offs.append(min(near, key=abs))
        off_grid += sum(1 for t in onsets if abs(beat_grid.offset_frames(t, grid)) > 3)
    return offs, n_beats, off_grid


def duck_depth(x, sr, build):
    """Median dB the music sits lower inside a narration window than in the 1 s before it (music shots only)."""
    import numpy as np
    music = [(r["start"], r["end"]) for r in build["regions"]]
    wins = build.get("duck_windows", [])
    diffs = []
    for a, b, _ in wins:
        if not any(ms <= a - 1.0 and b <= me for ms, me in music):
            continue
        if any(b2 > a - 1.0 and a2 < a for a2, b2, _ in wins if (a2, b2) != (a, b)):
            continue
        rin = np.sqrt(np.mean(x[int(a * sr): int(b * sr)] ** 2)) + 1e-9
        rout = np.sqrt(np.mean(x[int((a - 1.0) * sr): int(a * sr)] ** 2)) + 1e-9
        diffs.append(float(20 * np.log10(rout / rin)))
    return (round(float(np.median(diffs)), 1) if diffs else None), len(diffs)


def read_wav_mono(path):
    """16-bit wav -> (mono float, sr)."""
    import wave
    import numpy as np
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float) / 32768
    return x.reshape(-1, ch).mean(axis=1), sr


def yin_f0(seg, sr, fmin=150.0, fmax=800.0):
    """Fundamental of a short voiced segment (YIN difference function, 0.15 threshold, parabolic refine)."""
    import numpy as np
    lo, hi = int(sr / fmax), int(sr / fmin)
    n = len(seg) - hi
    if n <= hi:
        return None
    d = np.array([np.sum((seg[:n] - seg[k:k + n]) ** 2) for k in range(hi + 1)])
    cm = d[1:] * np.arange(1, hi + 1) / np.maximum(np.cumsum(d[1:]), 1e-12)
    cm = np.concatenate([[1.0], cm])
    cand = np.nonzero(cm[lo:hi] < 0.15)[0]
    k = lo + (cand[0] if len(cand) else int(np.argmin(cm[lo:hi])))
    while k + 1 < hi and cm[k + 1] < cm[k]:
        k += 1
    if 1 <= k < hi:
        a, b, c = cm[k - 1], cm[k], cm[k + 1]
        den = a - 2 * b + c
        k = k + (0.5 * (a - c) / den if den else 0)
    return sr / k


def vowel_onsets(x, sr, notes, fps):
    """Signed frame offset of each sung vowel onset from its grid slot: voiced band (250-1500 Hz) envelope, onset =
    first rise past half-way from the dip before the slot to the note's peak, searched within +-3 frames."""
    import numpy as np
    from scipy.signal import butter, sosfilt
    env = np.abs(sosfilt(butter(4, [250, 1500], "bandpass", fs=sr, output="sos"), x))
    k = int(0.008 * sr)
    env = np.convolve(env, np.ones(k) / k, "same")
    win = 3.0 / fps
    out = []
    for ev in notes:
        a, t, b = int((ev["t"] - win) * sr), int(ev["t"] * sr), int((ev["t"] + win) * sr)
        dip_i = a + int(np.argmin(env[a:t + 1]))
        peak = float(env[t:t + int(0.2 * sr)].max())
        thr = env[dip_i] + 0.5 * (peak - env[dip_i])
        up = np.nonzero(env[dip_i:b] >= thr)[0]
        out.append(None if not len(up) else round((dip_i + up[0] - t) / sr * fps, 2))
    return out


def swara_check(build, x_anim, sr_anim):
    """Sung swaras (loop 34): pitch of each note on the voice stem (YIN over the note's middle) against its raga
    pitch, and vowel onsets against the grid on both the stem and the animatic mix."""
    import numpy as np
    sw = build.get("swaras") or {}
    notes = sw.get("notes") or []
    if not notes or not sw.get("file") or not os.path.exists(rel(sw["file"])):
        return None
    fps = int(build["grid"].get("fps", 24))
    stem, sr = read_wav_mono(rel(sw["file"]))
    cents = []
    for ev in notes:
        a = int((ev["t"] + 0.3 * ev["dur"]) * sr)
        b = int((ev["t"] + 0.8 * ev["dur"]) * sr)
        f = yin_f0(stem[a:b], sr)
        cents.append(None if not f else round(1200 * float(np.log2(f / ev["hz"])), 1))
    on_stem = vowel_onsets(stem, sr, notes, fps)
    on_mix = vowel_onsets(x_anim, sr_anim, notes, fps) if x_anim is not None else []
    good = [c for c in cents if c is not None]
    mix_ok = [o for o in on_mix if o is not None]
    return {"notes": len(notes), "by_cue": {c: sum(1 for e in notes if e["cue"] == c) for c in
                                             sorted({e["cue"] for e in notes})},
            "pitch_worst_cents": max((abs(c) for c in good), default=None),
            "pitch_median_cents": round(float(np.median(np.abs(good))), 1) if good else None,
            "pitch_measured": len(good),
            "onset_worst_f_stem": max((abs(o) for o in on_stem if o is not None), default=None),
            "onset_worst_f_mix": max((abs(o) for o in mix_ok), default=None),
            "onsets_found_mix": len(mix_ok), "cents": cents, "onsets_mix_f": on_mix}


def shot_lufs():
    """Loudness (LUFS) of each music shot in the mixed bed, K-weighted + gated (audio/loudness.py)."""
    from audio import loudness
    path = rel("audio/out/music_bed.wav")
    if not os.path.exists(path):
        return {}
    import wave
    import numpy as np
    with wave.open(path) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2) / 32768
    return {s["id"]: round(loudness.lufs(x[int(s["start"] * sr): int((s["start"] + s["dur"]) * sr)], sr), 1)
            for s in story_io.shots() if any(a.startswith("music:") for a in s["audio"])}


def score_sound():
    """Loop 33: music bed checks on the animatic soundtrack; loop 34 adds the loudness balance and the sung swaras.
    Auto points are a floor (max 5.5 while narration and SFX are pending); the Evaluator scores what it hears."""
    pts, notes, metrics = 0.0, [], {}
    bpath = "state/previews/latest/audio_build.json"
    if not os.path.exists(rel(bpath)) or not os.path.exists(rel("audio/cues.json")):
        return 0, ["sound + edit (10): no music bed yet"], metrics
    build, cues = load_json(bpath), load_json("audio/cues.json")
    shots = story_io.shots()
    used = sorted({a[6:] for s in shots for a in s["audio"] if a.startswith("music:")})
    unmapped = [c for c in used if c not in cues["cues"]]
    if not unmapped and abs(build.get("duration_s", 0) - FILM_S) <= 0.05:
        pts += 1
    notes.append(f"music cues {len(used)}, unmapped {unmapped or 'none'}, bed {build.get('duration_s')}s")
    x = animatic_audio()
    if x is None or not len(x) or float(abs(x).max()) < 1e-4:
        return pts, notes + ["animatic has no soundtrack"], metrics
    lufs, tp = animatic_loudness()
    metrics.update({"lufs": lufs, "true_peak_db": tp})
    if lufs is not None and abs(lufs - cues["target_lufs"]) <= 1 and tp is not None and tp <= -1.0:
        pts += 1
    notes.append(f"animatic {lufs} LUFS, true peak {tp} dBTP")
    d_ok, d = drone_check(x, 16000, shots, float(cues["tonic_hz"]))
    metrics["drone_db_over_median"] = d
    pts += 0.5 if d_ok else 0
    notes.append(f"tanpura Sa/Pa over median: {'pass' if d_ok else 'FAIL'} {d}")
    offs, n_beats, off_grid = tala_offsets(x, 16000, build)
    worst = round(max(abs(o) for o in offs), 2) if offs else None
    metrics.update({"beat_offset_f": worst, "tala_beats_hit": len(offs), "tala_beats": n_beats,
                    "tala_off_grid_onsets": off_grid})
    pts += 0.5 if offs and worst <= 1.0 and len(offs) >= 0.95 * n_beats else 0
    notes.append(f"tala clicks on {len(offs)}/{n_beats} beats, worst offset {worst} f, {off_grid} onsets off the grid")
    depth, n = duck_depth(x, 16000, build)
    metrics.update({"duck_db": depth, "duck_windows_measured": n})
    pts += 0.5 if depth is not None and depth >= 4 else 0
    notes.append(f"music dips {depth} dB under narration ({n} windows)")
    lv = shot_lufs()                                   # loop 34: designed balance holds in perceived loudness
    metrics["shot_lufs"] = lv
    if lv:
        music_ids = [k for k, v in lv.items() if v > -60]
        loudest = max(music_ids, key=lambda k: lv[k])
        bal = {"lullaby_soft": lv.get("s32", 0) <= lv.get("s31", 0) <= -20,
               "drone_under": lv.get("s20", 0) <= -19,
               "finale_loudest": lv.get("s27", -99) >= max(v for k, v in lv.items() if k not in ("s21", "s22")) - 0.05,
               "dawn_soft": lv.get("s01", 0) < lv.get("s03", 0)}
        metrics["balance"] = bal
        pts += 0.5 if all(bal.values()) else 0
        notes.append(f"balance (LUFS): {bal}, loudest music shot {loudest} {lv[loudest]}")
    lim = {r["cue"]: r.get("limited_over_3db_pct") for r in build["regions"]}
    metrics["limited_over_3db_pct"] = lim
    if lim.get("finale_song") is not None:
        notes.append(f"finale limited > 3 dB {lim['finale_song']} % of the time")
    sw = swara_check(build, x, 16000)
    metrics["swaras"] = {k: v for k, v in (sw or {}).items() if k not in ("cents", "onsets_mix_f")}
    if sw:
        ok = (sw["notes"] >= 48 and sw["pitch_measured"] == sw["notes"] and sw["pitch_worst_cents"] <= 10
              and sw["onsets_found_mix"] == sw["notes"] and sw["onset_worst_f_mix"] <= 1.0)
        pts += 1.0 if ok else 0
        notes.append(f"swaras {sw['notes']} notes {sw['by_cue']}: pitch worst {sw['pitch_worst_cents']} cents "
                     f"(median {sw['pitch_median_cents']}), onsets worst {sw['onset_worst_f_mix']} f in the mix "
                     f"({sw['onsets_found_mix']} found), {sw['onset_worst_f_stem']} f on the stem: "
                     f"{'pass' if ok else 'FAIL'}")
    else:
        notes.append("swaras: none")
    notes.append("pending: narration voice (35), SFX (36), lip sync (37)")
    return round(pts, 1), notes, metrics


# ---------------------------------------------------------------- main

def parse_args(argv):
    args = {"loop": None, "touched": []}
    i = 0
    while i < len(argv):
        if argv[i] == "--loop":
            args["loop"] = int(argv[i + 1]); i += 2
        elif argv[i] == "--touched":
            args["touched"] = [s for s in argv[i + 1].split(",") if s]; i += 2
        else:
            i += 1
    return args


def evaluate(args):
    env = load_json("state/env.json") if os.path.exists(rel("state/env.json")) else {}
    cfg = load_json("story/config.json") if os.path.exists(rel("story/config.json")) else {}
    gates = {"G1": gate_g1(env, args["touched"]), "G2": gate_g2(), "G3": gate_g3(args["touched"]), "G4": gate_g4(cfg)}
    gates_pass = all(g["pass"] for g in gates.values())
    anim_pts, anim_notes, sync_worst = score_animation_auto()
    snd_pts, snd_notes, snd_metrics = score_sound()
    cats = {
        "story": score_story(),
        "character": score_character(),
        "animation": (anim_pts, anim_notes),
        "look": score_look_plan(),
        "sound": (snd_pts, snd_notes),
        "code_health": score_code_health(),
    }
    raw = sum(v[0] for v in cats.values())
    return {
        "loop": args["loop"],
        "gates": gates,
        "gates_pass": gates_pass,
        "categories": {k: {"points": v[0], "notes": v[1]} for k, v in cats.items()},
        "score": raw if gates_pass else 0,
        "metrics": {"film_s": film_seconds(), "foot_slide_cm": foot_slide_worst(), "beat_offset_f": snd_metrics.get("beat_offset_f"),
                    "bike_sync_err_deg": sync_worst, "lufs": snd_metrics.get("lufs"), "sound": snd_metrics, "preview_render_s": preview_seconds(args["touched"]),
                    "floor_contact": floor_contact()},
    }


def floor_contact(tol_cm=2.0):
    """Loop 24: world-space contact from the set reports (render_set.floor_contact_cm): lowest mesh
    point of each placed character against its floor. Lists everyone off the floor by > tol_cm."""
    out_dir, worst, off = rel("sets/out"), None, []
    for fn in sorted(os.listdir(out_dir)) if os.path.isdir(out_dir) else []:
        if not fn.endswith("_report.json"):
            continue
        for name, c in (load_json(f"sets/out/{fn}").get("cast") or {}).items():
            v = c.get("floor_contact_cm") if isinstance(c, dict) else None
            if v is None:
                continue
            worst = v if worst is None or abs(v) > abs(worst) else worst
            if abs(v) > tol_cm:
                off.append(f"{fn[:-12]}/{name} {v} cm")
    return {"worst_cm": worst, "tol_cm": tol_cm, "off_floor": off}


def foot_slide_worst():
    """Loop 13: worst stance-foot drift (cm) reported by any built shot (pets.foot_slide_cm)."""
    vals = []
    d = rel("state/previews/latest")
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if fn.endswith("_build.json"):
            v = load_json(f"state/previews/latest/{fn}").get("foot_slide_cm")
            if v is not None:
                vals.append(v)
    return max(vals) if vals else None


def main():
    result = evaluate(parse_args(sys.argv[1:]))
    with open(rel("state/metrics.json"), "w") as fh:
        json.dump(result, fh, indent=2)
        fh.write("\n")
    gl = " ".join(f"{k}:{'pass' if v['pass'] else 'FAIL'}{'(pending)' if v.get('pending') else ''}"
                  for k, v in result["gates"].items())
    print(f"score {result['score']}/100 | {gl}")
    return 0 if result["gates_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
