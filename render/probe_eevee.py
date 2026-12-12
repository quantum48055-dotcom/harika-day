"""Headless render probe. Run as: python3 render/probe_eevee.py <engine> <out.png>
engine: eevee | cycles. Exit 0 and writes the PNG on success."""
import sys
import bpy


def eevee_engine_id():
    # Blender 4.2-4.4 called it BLENDER_EEVEE_NEXT; 5.x is back to BLENDER_EEVEE.
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    for cand in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        if cand in ids:
            return cand
    return None


def build_probe_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0))
    bpy.ops.object.light_add(type="SUN", location=(3, -3, 5))
    bpy.ops.object.camera_add(location=(0, -5, 1.5), rotation=(1.33, 0, 0))
    scene.camera = bpy.context.object
    scene.render.resolution_x = 480
    scene.render.resolution_y = 270
    scene.render.resolution_percentage = 100
    return scene


def render_probe(engine, out_path):
    scene = build_probe_scene()
    if engine == "eevee":
        eid = eevee_engine_id()
        if eid is None:
            raise RuntimeError("no Eevee engine id in this build")
        scene.render.engine = eid
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 4
    else:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 4
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render_probe(sys.argv[1], sys.argv[2])
    print("PROBE_OK", sys.argv[1], bpy.app.version_string)
