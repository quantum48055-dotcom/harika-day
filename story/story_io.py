"""Story data helpers: load the bible JSON, resolve placeholders, shot lookups.
Functions only. Used by make_script.py now and by shots/build_shot.py, audio/ and edit/ later.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(ROOT, "story", name), encoding="utf-8") as fh:
        return json.load(fh)


def config():
    return load("config.json")


def school_sign(cfg=None):
    cfg = cfg or config()
    return cfg["public_cut_school_sign"] if cfg.get("public_cut") else cfg["school_sign"]


def resolve(text, cfg=None):
    """Fill {SCHOOL_SIGN} (and future placeholders) from config.json, honouring PUBLIC_CUT."""
    return text.replace("{SCHOOL_SIGN}", school_sign(cfg))


def shots():
    return load("shots.json")["shots"]


def cast_alias():
    return {k: v for k, v in load("shots.json").get("cast_alias", {}).items() if k != "note"}


def resolve_cast(names, alias=None):
    """shots.json cast names -> factory skeleton names (loop 16: crossing_guard -> guard,
    classmates -> classmate_1..4). Unknown names pass through unchanged. Pass alias (from
    cast_alias()) to resolve many shots without re-reading shots.json (loop 18)."""
    alias = cast_alias() if alias is None else alias
    out = []
    for n in names:
        for m in alias.get(n, [n]):
            if m not in out:
                out.append(m)
    return out


def lines():
    return load("narration.json")["lines"]


def shot_by_id(shot_id):
    return next(s for s in shots() if s["id"] == shot_id)


def lines_for_shot(shot_id):
    return [ln for ln in lines() if ln["shot"] == shot_id]


def outfit_for_shot(shot_id, style=None):
    style = style or load("style.json")
    return next((name for name, o in style["outfits"].items() if shot_id in o["shots"]), None)


def timecode(seconds):
    m, s = divmod(float(seconds), 60.0)
    return f"{int(m)}:{s:04.1f}"
