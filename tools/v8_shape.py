import bpy
import math
from v8_lib import mv

def loft(n, sections, loc, m, bv=0.025, segs=2, rot=(0, 0, 0), caps=True, smooth=False):
    # sections: list of (z, half_width_x, half_depth_y)
    verts = []
    for z, hx, hy in sections:
        verts.append((-hx, -hy, z))
        verts.append((hx, -hy, z))
        verts.append((hx, hy, z))
        verts.append((-hx, hy, z))
    faces = []
    ns = len(sections)
    for i in range(ns - 1):
        a = i * 4
        b = (i + 1) * 4
        faces.append((a, a + 1, b + 1, b))
        faces.append((a + 1, a + 2, b + 2, b + 1))
        faces.append((a + 2, a + 3, b + 3, b + 2))
        faces.append((a + 3, a, b, b + 3))
    if caps:
        faces.append((0, 1, 2, 3))
        top = (ns - 1) * 4
        faces.append((top + 3, top + 2, top + 1, top))
    me = bpy.data.meshes.new(n)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    bpy.context.scene.collection.objects.link(o)
    mv(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if bv:
        md = o.modifiers.new("B", "BEVEL")
        md.width = bv
        md.segments = segs
        md.use_clamp_overlap = True
        o.modifiers.new("W", "WEIGHTED_NORMAL")
    return o


def dome_cap(n, loc, rad, m, seg=24, rings=12, sc=(1, 1, 1), rot=(0, 0, 0), cut_z=0.0):
    # upper hemisphere only, cut at local z = cut_z * rad
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=rad, location=loc)
    o = bpy.context.object
    o.name = n
    mv(o)
    o.data.materials.append(m)
    o.scale = sc
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = rot
    for p in o.data.polygons:
        p.use_smooth = True
    return o
