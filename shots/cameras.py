"""Shot cameras from story/shots.json camera specs. Functions only.
camera spec: {"shot": wide|medium|close..., "lens_mm": int, "move": "static" | "tracking alongside" | ...}
Layout data per shot lives in shots/layout.json (offsets in metres from the subject)."""
import bpy
from mathutils import Vector

SENSOR_MM = 36.0


def make_camera(coll, spec, name="shot_cam"):
    cam = bpy.data.cameras.new(name)
    cam.lens = float(spec["lens_mm"])
    cam.sensor_width = SENSOR_MM
    cam.clip_start = 0.05
    cam.clip_end = 400.0
    ob = bpy.data.objects.new(name, cam)
    coll.objects.link(ob)
    return ob


def aim(cam_ob, eye, target):
    eye, target = Vector(eye), Vector(target)
    cam_ob.location = eye
    cam_ob.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()


def key_track(cam_ob, subject_path, offset, look_offset, frames):
    """'tracking alongside': camera keeps a fixed offset from a subject moving along subject_path(f).
    Keys the first and last frame with linear interpolation (subject moves at constant speed)."""
    for f in frames:
        p = Vector(subject_path(f))
        aim(cam_ob, p + Vector(offset), p + Vector(look_offset))
        cam_ob.keyframe_insert("location", frame=f)
        cam_ob.keyframe_insert("rotation_euler", frame=f)
