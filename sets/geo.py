"""Small mesh helpers shared by sets/ and chars/ (bmesh, no bpy.ops, no classes).
Every helper builds one mesh object, links it into a collection and returns it."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector


def _finish(name, bm, mat, coll, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    coll.objects.link(ob)
    return ob


def box(name, size, loc, mat, coll, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return _finish(name, bm, mat, coll, loc, rot)


def cylinder(name, radius, depth, loc, mat, coll, rot=(0, 0, 0), segments=16, radius2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius,
                          radius2=radius if radius2 is None else radius2, depth=depth)
    return _finish(name, bm, mat, coll, loc, rot, smooth=True)


def sphere(name, radius, loc, mat, coll, scale=(1, 1, 1), rot=(0, 0, 0), seg=16, rings=10,
           top_half=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=radius)
    if top_half:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS")
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    return _finish(name, bm, mat, coll, loc, rot, smooth=True)


def torus(name, major, minor, loc, mat, coll, rot=(0, 0, 0), segments=32, ring=8):
    """Torus about local Z (a tyre ring): plain verts/faces, so the hole shows what is behind."""
    verts, faces = [], []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        for j in range(ring):
            b = 2 * math.pi * j / ring
            r = major + minor * math.cos(b)
            verts.append((r * math.cos(a), r * math.sin(a), minor * math.sin(b)))
    for i in range(segments):
        for j in range(ring):
            i2, j2 = (i + 1) % segments, (j + 1) % ring
            faces.append((i * ring + j, i2 * ring + j, i2 * ring + j2, i * ring + j2))
    bm = bmesh.new()
    bv = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([bv[k] for k in f])
    return _finish(name, bm, mat, coll, loc, rot, smooth=True)


def limb(name, a, b, radius, mat, coll, segments=10):
    """Capsule-ish cylinder from point a to point b (object origin at a, so it rotates at a)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius,
                          radius2=radius * 0.9, depth=d.length)
    bmesh.ops.translate(bm, vec=Vector((0, 0, d.length / 2)), verts=bm.verts)
    for end in (0.0, d.length):
        bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=6, radius=radius,
                                  matrix=Matrix.Translation((0, 0, end)))
    rot = d.to_track_quat("Z", "Y").to_euler()
    return _finish(name, bm, mat, coll, a, rot, smooth=True)


def tri_count(objects, depsgraph):
    total = 0
    for ob in objects:
        if ob.type != "MESH":
            continue
        ev = ob.evaluated_get(depsgraph)
        me = ev.to_mesh()
        total += sum(len(p.vertices) - 2 for p in me.polygons)
        ev.to_mesh_clear()
    return total


def deg(x):
    return math.radians(x)
