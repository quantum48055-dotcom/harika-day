"""Render a shot preview: <=6 fps frames at 480x270 Eevee, 8 keyframes kept as PNG, a preview mp4,
and state/previews/latest/budget.json. Run headless through scripts/render_shot.sh (xvfb-run).
Usage: python3 render/preview.py s06 [--step 4] [--only-frame N]
Functions only."""
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import bpy  # noqa: E402

from shots import build_shot  # noqa: E402

LATEST = os.path.join(ROOT, "state", "previews", "latest")


def keyframe_set(frames, n=8):
    if len(frames) <= n:
        return list(frames)
    return [frames[round(i * (len(frames) - 1) / (n - 1))] for i in range(n)]


def render_frames(scene, frames, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for i, f in enumerate(frames):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(out_dir, f"f{i:04d}.png")
        bpy.ops.render.render(write_still=True)
        paths.append((f, scene.render.filepath))
    return paths


def encode_mp4(frame_dir, out_path, fps):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i",
           os.path.join(frame_dir, "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "26", out_path]
    subprocess.run(cmd, check=True)


def write_budget(shot_id, report, scene, secs, n_frames):
    path = os.path.join(LATEST, "budget.json")
    data = json.load(open(path)) if os.path.exists(path) else {"shots": {}}
    data.setdefault("shots", {})
    samples = getattr(scene.eevee, "taa_render_samples", 0) if hasattr(scene, "eevee") else 0
    data["shots"][shot_id] = {"eevee_samples": samples, "tris": report["tris"],
                              "preview_render_s": round(secs, 1), "frames_rendered": n_frames,
                              "res": [scene.render.resolution_x, scene.render.resolution_y],
                              "line_art": report["line_art"],
                              "line_art_source": report["line_art_source"]}
    shots = data["shots"].values()
    data["eevee_samples"] = max(s["eevee_samples"] for s in shots)
    data["max_tris"] = max(s["tris"] for s in shots)
    data["preview_render_s"] = round(sum(s["preview_render_s"] for s in shots), 1)
    with open(path, "w") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    return data


def main(argv):
    shot_id = argv[0]
    step = int(argv[argv.index("--step") + 1]) if "--step" in argv else 6
    report = build_shot.build(shot_id)
    scene = bpy.context.scene
    tmp = f"/tmp/harika_frames/{shot_id}"
    shutil.rmtree(tmp, ignore_errors=True)
    if "--only-frame" in argv:
        render_frames(scene, [int(argv[argv.index("--only-frame") + 1])], tmp)
        print("FRAME", tmp)
        return
    frames = list(range(scene.frame_start, scene.frame_end + 1, step))
    t0 = time.time()
    done = render_frames(scene, frames, tmp)
    secs = time.time() - t0
    os.makedirs(LATEST, exist_ok=True)
    encode_mp4(tmp, os.path.join(LATEST, f"{shot_id}_preview.mp4"), scene.render.fps / step)
    keys = keyframe_set(done)
    kdir = os.path.join(LATEST, f"{shot_id}_keys")
    shutil.rmtree(kdir, ignore_errors=True)
    os.makedirs(kdir)
    for f, p in keys:
        shutil.copy(p, os.path.join(kdir, f"{shot_id}_f{f:05d}.png"))
    budget = write_budget(shot_id, report, scene, secs, len(done))
    print("PREVIEW", json.dumps({"shot": shot_id, "frames": len(done), "render_s": round(secs, 1),
                                 "keys": [f for f, _ in keys], "budget": budget["shots"][shot_id]}))


if __name__ == "__main__":
    main(sys.argv[1:])
