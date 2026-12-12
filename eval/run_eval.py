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
    return {"pass": ok, "notes": notes}


def gate_g2():
    """Continuity over shots.json + narration.json."""
    if not os.path.exists(rel("story/shots.json")):
        return {"pass": True, "pending": True, "notes": ["story/shots.json not written yet (loop 2)"]}
    notes = []
    shots = load_json("story/shots.json")
    shots = shots.get("shots", shots) if isinstance(shots, dict) else shots
    total = sum(float(s.get("dur", 0)) for s in shots)
    ok = abs(total - FILM_S) <= FILM_TOL_S
    notes.append(f"film {total:.1f}s")
    for s in shots:
        missing = [k for k in REQUIRED_SHOT_KEYS if s.get(k) in (None, "", [], {})]
        if missing:
            ok = False
            notes.append(f"{s.get('id', '?')} missing {missing}")
    if os.path.exists(rel("story/narration.json")):
        lines = load_json("story/narration.json")
        lines = lines.get("lines", lines) if isinstance(lines, dict) else lines
        spans = [(float(s["start"]), float(s["start"]) + float(s["dur"])) for s in shots]
        for ln in lines:
            a, b = float(ln["start"]), float(ln["start"]) + float(ln["max_dur"])
            if not any(lo - 1e-6 <= a and b <= hi + 1e-6 for lo, hi in spans):
                ok = False
                notes.append(f"line {ln.get('line_id')} crosses a shot cut")
    return {"pass": ok, "notes": notes}


def gate_g3():
    """Budget: samples, tris, preview time. Reads state/previews/latest/budget.json if present."""
    path = "state/previews/latest/budget.json"
    if not os.path.exists(rel(path)):
        return {"pass": True, "pending": True, "notes": ["no shots rendered yet"]}
    b = load_json(path)
    ok = (b.get("eevee_samples", 0) <= MAX_SAMPLES and b.get("max_tris", 0) <= MAX_TRIS
          and b.get("preview_render_s", 0) <= 600)
    return {"pass": ok, "notes": [json.dumps(b)]}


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
            if "bike" in s.get("action", "").lower() and "helmet" not in blob:
                ok = False
                notes.append(f"{s['id']}: bike shot without helmet")
        if cfg.get("public_cut") and cfg.get("school_sign", "").lower() in text:
            ok = False
            notes.append("PUBLIC_CUT on but real school sign present")
    notes.append("visual check pending (no frames)" if not os.path.exists(
        rel("state/previews/latest/contact_sheets")) else "visual check: see contact sheets")
    return {"pass": ok, "notes": notes}


# ---------------------------------------------------------------- scored categories

def score_story():
    pts, notes = 0, []
    if os.path.exists(rel("story/beats.md")):
        beats = [ln for ln in read_text("story/beats.md").splitlines() if re.match(r"^\s*-?\s*\d:\d\d", ln)]
        if len(beats) >= 7:
            pts += 2
        notes.append(f"beat sheet {len(beats)} beats")
    for path, p in (("story/script.md", 3), ("story/narration.json", 3), ("story/shots.json", 4)):
        if os.path.exists(rel(path)):
            pts += p
        else:
            notes.append(f"{path} pending")
    notes.append("visual readability (8) pending frames")
    return min(pts, 20), notes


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


def pending_category(name, maxpts):
    return 0, [f"{name} ({maxpts}) pending artifacts"]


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
    gates = {"G1": gate_g1(env, args["touched"]), "G2": gate_g2(), "G3": gate_g3(), "G4": gate_g4(cfg)}
    gates_pass = all(g["pass"] for g in gates.values())
    cats = {
        "story": score_story(),
        "character": pending_category("character appeal", 20),
        "animation": pending_category("animation", 25),
        "look": pending_category("look", 15),
        "sound": pending_category("sound + edit", 10),
        "code_health": score_code_health(),
    }
    raw = sum(v[0] for v in cats.values())
    return {
        "loop": args["loop"],
        "gates": gates,
        "gates_pass": gates_pass,
        "categories": {k: {"points": v[0], "notes": v[1]} for k, v in cats.items()},
        "score": raw if gates_pass else 0,
        "metrics": {"film_s": None, "foot_slide_cm": None, "beat_offset_f": None,
                    "bike_sync_err_deg": None, "lufs": None, "preview_render_s": 0},
    }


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
