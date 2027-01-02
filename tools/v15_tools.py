import bpy
import bmesh
import math
from v15_lib import mv

def _link(o, loc, rot, m):
    bpy.context.scene.collection.objects.link(o)
    mv(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)

def _finish(bm, n, loc, rot, m, sub=1, smooth=True, solidify=0.0):
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    _link(o, loc, rot, m)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if solidify > 0:
        sol = o.modifiers.new("Solid", "SOLIDIFY")
        sol.thickness = solidify
        sol.offset = 0
    if sub > 0:
        md = o.modifiers.new("Sub", "SUBSURF")
        md.levels = sub
        md.render_levels = sub
    return o

def _harden(o, off, segs):
    if off <= 0:
        return
    for p in o.data.polygons:
        p.use_smooth = True
    md = o.modifiers.new("B", "BEVEL")
    md.width = off
    md.segments = segs
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(30)
    md.use_clamp_overlap = True
    md.harden_normals = True
    md.miter_outer = "MITER_ARC"
    wn = o.modifiers.new("W", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    wn.mode = "FACE_AREA"

def crisp(n, loc, sz, m, bv=0.04, segs=4, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = n
    o.dimensions = sz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mv(o)
    o.data.materials.append(m)
    _harden(o, min(bv, 0.42 * min(sz)), segs)
    o.rotation_euler = rot
    return o

def crisp_prism(n, pts, thick, loc, m, bv=0.025, segs=4, rot=(0, 0, 0)):
    bm = bmesh.new()
    k = len(pts)
    fv = [bm.verts.new((x, -thick / 2.0, z)) for x, z in pts]
    bv_ = [bm.verts.new((x, thick / 2.0, z)) for x, z in pts]
    bm.faces.new(tuple(reversed(fv)))
    bm.faces.new(tuple(bv_))
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((fv[i], fv[j], bv_[j], bv_[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    _link(o, loc, rot, m)
    _harden(o, min(bv, 0.42 * thick), segs)
    return o

def soft_loft(n, sections, loc, m, sides=24, rot=(0, 0, 0), sub=2):
    bm = bmesh.new()
    rings = []
    for sec in sections:
        if len(sec) == 3:
            z, rx, ry = sec
            cx = 0.0
            cy = 0.0
        else:
            z, cx, cy, rx, ry = sec
        ring = []
        for i in range(sides):
            th = 2.0 * math.pi * i / sides
            ring.append(bm.verts.new((cx + rx * math.cos(th), cy + ry * math.sin(th), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(sides):
            jn = (j + 1) % sides
            bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
    for ring in (rings[0], rings[-1]):
        c = bm.verts.new((sum(v.co.x for v in ring) / sides, sum(v.co.y for v in ring) / sides, ring[0].co.z))
        for j in range(sides):
            jn = (j + 1) % sides
            bm.faces.new((ring[j], ring[jn], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True)

def dome_shell(n, loc, rad, m, sc=(1, 1, 1), rot=(0, 0, 0), seg=24, rings=14, sub=1, cut_bottom=0.0, solidify=0.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=rad)
    if cut_bottom > 0:
        dead = [v for v in bm.verts if v.co.z < -rad * (1.0 - cut_bottom)]
        bmesh.ops.delete(bm, geom=dead, context="VERTS")
    for v in bm.verts:
        v.co.x *= sc[0]
        v.co.y *= sc[1]
        v.co.z *= sc[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True, solidify=solidify)

def smooth_cyl(n, loc, rad, dep, m, sides=24, rot=(0, 0, 0), sub=1):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=rad, radius2=rad, depth=dep)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True)

def sphere(n, loc, rad, m, sc=(1, 1, 1), rot=(0, 0, 0), seg=16, rings=10):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=rad)
    for v in bm.verts:
        v.co.x *= sc[0]
        v.co.y *= sc[1]
        v.co.z *= sc[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=0, smooth=True)

def shield_curve(n, pts, thick, bulge, loc, m, rot=(0, 0, 0), sub=1):
    bm = bmesh.new()
    zc = (max(z for x, z in pts) + min(z for x, z in pts)) / 2.0
    center = bm.verts.new((0.0, -bulge, zc))
    ring = [bm.verts.new((x, 0.0, z)) for x, z in pts]
    k = len(ring)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((center, ring[i], ring[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if bm.faces and bm.faces[0].normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True, solidify=thick)

def cape_mesh(n, w_top, w_bot, h, loc, m, folds=6, amp=0.042, thick=0.022, rot=(0, 0, 0), rows=12, cols=24, sub=1):
    bm = bmesh.new()
    grid = []
    for iz in range(rows + 1):
        fz = iz / rows
        z = h * fz
        w = w_bot + (w_top - w_bot) * fz
        row = []
        for ix in range(cols + 1):
            fx = ix / cols
            x = (fx - 0.5) * w
            fold = math.sin(fx * math.pi * folds) * amp * (1.0 - 0.25 * fz)
            y = 0.04 * math.sin(fz * math.pi) - 0.05 * fz + fold
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iz in range(rows):
        for ix in range(cols):
            bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True, solidify=thick)
