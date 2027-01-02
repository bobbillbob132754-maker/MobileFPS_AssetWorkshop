import bpy
import math
from v11_lib import mv

def _bevel(o, bv, segs, angle=None):
    if not bv:
        return
    md = o.modifiers.new("B", "BEVEL")
    md.width = bv
    md.segments = segs
    md.use_clamp_overlap = True
    if angle is not None:
        md.limit_method = "ANGLE"
        md.angle_limit = angle
    o.modifiers.new("W", "WEIGHTED_NORMAL")

def _prep(o, loc, rot, m):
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

def box(n, loc, sz, m, bv=0.03, segs=3, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = n
    o.dimensions = sz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mv(o)
    o.data.materials.append(m)
    _bevel(o, bv, segs)
    o.rotation_euler = rot
    return o

def cyl(n, loc, rad, dep, m, v=20, rot=(0, 0, 0), bv=0.02, segs=3):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=rad, depth=dep, location=loc)
    o = bpy.context.object
    o.name = n
    mv(o)
    o.data.materials.append(m)
    for p in o.data.polygons:
        if abs(p.normal.z) < 0.5:
            p.use_smooth = True
    _bevel(o, bv, segs)
    o.rotation_euler = rot
    return o

def sph(n, loc, rad, m, seg=24, rings=16, sc=(1, 1, 1), rot=(0, 0, 0)):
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

def prism(n, pts, thick, loc, m, bv=0.025, segs=3, rot=(0, 0, 0)):
    k = len(pts)
    verts = [(x, -thick / 2.0, z) for x, z in pts] + [(x, thick / 2.0, z) for x, z in pts]
    faces = [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))]
    for i in range(k):
        j = (i + 1) % k
        faces.append((i, j, k + j, k + i))
    me = bpy.data.meshes.new(n)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    _prep(o, loc, rot, m)
    _bevel(o, bv, segs)
    return o

def loft_round(n, sections, loc, m, sides=16, bv=0.015, segs=2, rot=(0, 0, 0), smooth=True):
    verts = []
    for sec in sections:
        if len(sec) == 3:
            z, rx, ry = sec
            cx = 0.0
            cy = 0.0
        else:
            z, cx, cy, rx, ry = sec
        for i in range(sides):
            th = 2.0 * math.pi * i / sides
            verts.append((cx + rx * math.cos(th), cy + ry * math.sin(th), z))
    faces = []
    ns = len(sections)
    for i in range(ns - 1):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = (i + 1) * sides + (j + 1) % sides
            d = (i + 1) * sides + j
            faces.append((a, b, c, d))
    faces.append(tuple(range(sides - 1, -1, -1)))
    top0 = (ns - 1) * sides
    faces.append(tuple(top0 + j for j in range(sides)))
    me = bpy.data.meshes.new(n)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    _prep(o, loc, rot, m)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    _bevel(o, bv, segs, angle=math.radians(35))
    return o

def shield_plate(n, pts, thick, bulge, loc, m, bv=0.015, segs=2, rot=(0, 0, 0)):
    k = len(pts)
    halfw = max(abs(x) for x, z in pts) if pts else 1.0
    if halfw == 0:
        halfw = 1.0
    verts = []
    for x, z in pts:
        y = -thick / 2.0 - bulge * (1.0 - (x / halfw) ** 2)
        verts.append((x, y, z))
    for x, z in pts:
        verts.append((x, thick / 2.0, z))
    faces = [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))]
    for i in range(k):
        j = (i + 1) % k
        faces.append((i, j, k + j, k + i))
    me = bpy.data.meshes.new(n)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    _prep(o, loc, rot, m)
    for p in o.data.polygons:
        p.use_smooth = True
    _bevel(o, bv, segs)
    return o

def cape_mesh(n, w_top, w_bot, h, loc, m, folds=6, amp=0.045, thick=0.022, rot=(0, 0, 0)):
    nx, nz = folds * 4, 14
    verts = []
    for iz in range(nz + 1):
        fz = iz / nz
        z = h * fz
        w = w_bot + (w_top - w_bot) * fz
        for ix in range(nx + 1):
            fx = ix / nx
            x = (fx - 0.5) * w
            fold = math.sin(fx * math.pi * folds) * amp * (1.0 - 0.25 * fz)
            y = 0.04 * math.sin(fz * math.pi) - 0.05 * fz + fold
            verts.append((x, y, z))
    faces = []
    for iz in range(nz):
        for ix in range(nx):
            a = iz * (nx + 1) + ix
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(n)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    _prep(o, loc, rot, m)
    for p in o.data.polygons:
        p.use_smooth = True
    sol = o.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 0
    sub = o.modifiers.new("Sub", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    return o