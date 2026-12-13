"""Animatic stub: the whole 300 s film in shot order at 480x270, 6 fps.
Rendered shots (state/previews/latest/<id>_preview.mp4) replace storyboard hold cards.
Temp narration: no TTS on the loop machines yet, so the spec's fallback is used: timed silence,
each line placed at its narration.json start and lasting words / fallback_wps. The lines ride
along as a subtitle track (soft subs + .srt) and are printed on the hold cards.
Usage: python3 edit/animatic.py   -> state/previews/latest/animatic.mp4, animatic.srt, animatic_edl.json
Functions only."""
import json
import os
import shutil
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from story import story_io  # noqa: E402

LATEST = os.path.join(ROOT, "state", "previews", "latest")
W, H, FPS = 480, 270, 6
TMP = "/tmp/harika_animatic"


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    path = os.path.join("/usr/share/fonts/truetype/dejavu", name)
    return ImageFont.truetype(path, size) if os.path.exists(path) else ImageFont.load_default()


def words(text):
    return len(text.split())


def temp_narration(lines, wps):
    return [{"line_id": ln["line_id"], "shot": ln["shot"], "speaker": ln["speaker"],
             "text": story_io.resolve(ln["text"]), "start": float(ln["start"]),
             "dur": round(min(float(ln["max_dur"]), words(ln["text"]) / wps), 2),
             "source": "timed_silence"} for ln in lines]


def card(shot, seg, lines, path):
    im = Image.new("RGB", (W, H), seg["sky_bottom"])
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 30], fill=seg["sky_top"])
    t0, t1 = story_io.timecode(shot["start"]), story_io.timecode(shot["start"] + shot["dur"])
    d.text((8, 7), f"{shot['id'].upper()}  {t0}-{t1}  {shot['set']} | {shot['tod']}", fill="#2b2522",
           font=font(13, True))
    y = 40
    for row in textwrap.wrap(story_io.resolve(shot["action"]), 58)[:6]:
        d.text((10, y), row, fill="#2b2522", font=font(12))
        y += 16
    cam = shot["camera"]
    d.text((10, y + 4), f"cast: {', '.join(shot['cast'])}   cam: {cam['shot']} {cam['lens_mm']}mm {cam['move']}",
           fill="#4a3f3a", font=font(10))
    y += 24
    for ln in lines:
        for row in textwrap.wrap(f"{ln['speaker']}: “{ln['text']}”", 62)[:3]:
            d.text((10, y), row, fill="#3b2f2a", font=font(11))
            y += 14
    d.text((W - 118, H - 16), "storyboard hold", fill="#4a3f3a", font=font(10))
    im.save(path)


def ff(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, check=True)


def segment(shot, seg, lines, idx):
    out = os.path.join(TMP, f"seg{idx:03d}.mp4")
    render = os.path.join(LATEST, f"{shot['id']}_preview.mp4")
    common = ["-t", f"{shot['dur']:.3f}", "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p",
              "-crf", "30", "-an", out]
    if os.path.exists(render):
        vf = f"scale={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration={shot['dur']}"
        ff(["-i", render, "-vf", vf] + common)
        return out, "render"
    png = os.path.join(TMP, f"card{idx:03d}.png")
    card(shot, seg, lines, png)
    ff(["-loop", "1", "-i", png] + common)
    return out, "card"


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(narr, path):
    with open(path, "w", encoding="utf-8") as fh:
        for i, ln in enumerate(narr, 1):
            fh.write(f"{i}\n{srt_time(ln['start'])} --> {srt_time(ln['start'] + ln['dur'])}\n"
                     f"{ln['text']}\n\n")


def build_animatic():
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(LATEST, exist_ok=True)
    style = story_io.load("style.json")
    doc = story_io.load("narration.json")
    narr = temp_narration(doc["lines"], float(doc.get("fallback_wps", 2.0)))
    edl, segs = [], []
    for i, shot in enumerate(story_io.shots()):
        seg = style["color_script"]["segments"][shot["tod"]]
        mine = [n for n in narr if n["shot"] == shot["id"]]
        path, src = segment(shot, seg, mine, i)
        segs.append(path)
        edl.append({"shot": shot["id"], "start": shot["start"], "dur": shot["dur"], "source": src,
                    "narration": [n["line_id"] for n in mine]})
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in segs)
    srt = os.path.join(LATEST, "animatic.srt")
    write_srt(narr, srt)
    total = sum(s["dur"] for s in edl)
    out = os.path.join(LATEST, "animatic.mp4")
    # Re-encode at a constant 6 fps: a stream-copy concat drops a few frames at the joins.
    ff(["-f", "concat", "-safe", "0", "-i", lst, "-f", "lavfi", "-t", f"{total:.3f}", "-i",
        "anullsrc=r=48000:cl=mono", "-i", srt, "-map", "0:v", "-map", "1:a", "-map", "2:s",
        "-vf", f"setpts=N/({FPS}*TB)", "-r", str(FPS), "-fps_mode", "cfr", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-crf", "30", "-c:a", "aac", "-b:a", "32k", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=eng", "-t", f"{total:.3f}", out])
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                            "default=nw=1:nk=1", out], capture_output=True, text=True)
    dur = float(probe.stdout.strip() or 0)
    meta = {"file": "state/previews/latest/animatic.mp4", "duration_s": round(dur, 2),
            "planned_s": total, "fps": FPS, "res": [W, H],
            "rendered_shots": [e["shot"] for e in edl if e["source"] == "render"],
            "temp_narration": "timed silence at fallback_wps (no TTS available)",
            "narration": narr, "edl": edl}
    with open(os.path.join(LATEST, "animatic_edl.json"), "w") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    print("ANIMATIC", json.dumps({k: meta[k] for k in ("duration_s", "planned_s", "rendered_shots")}))
    return meta


if __name__ == "__main__":
    build_animatic()
