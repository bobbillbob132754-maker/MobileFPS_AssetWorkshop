import bpy
import bmesh
import math
from v14_lib import mv

def _finish(bm, n, loc, rot, m, sub=1, smooth=True, solidify=0.0):
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    me.validate()
    me.update()
    o = bpy.data.objects.new(n, me)
    bpy.context.scene.collection.objects.link(o)
    mv(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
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

def subd_box(n, loc, sz, m, bv=0.035, segs=3, rot=(0, 0, 0), sub=1, crease=0.0, panel=0.0, recess=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sz[0]
        v.co.y *= sz[1]
        v.co.z *= sz[2]
    off = min(bv, 0.42 * min(sz))
    if off > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=off, offset_type="OFFSET", segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
    if panel > 0:
        front_faces = [f for f in bm.faces if f.normal.y < -0.7]
        if front_faces:
            res = bmesh.ops.inset_region(bm, faces=front_faces, thickness=panel, depth=0.0, use_even_offset=True)
            sel = [f for f in bm.faces if f.normal.y < -0.7]
            if recess != 0 and sel:
                for v in set(v for f in sel for v in f.verts):
                    v.co.y += recess
    if crease > 0:
        try:
            cl = bm.edges.layers.float.new("crease_edge")
            for e in bm.edges:
                e[cl] = crease
        except Exception:
            pass
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True)

def subd_loft(n, sections, loc, m, sides=16, rot=(0, 0, 0), sub=2, cap=True):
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
        r0 = rings[i]
        r1 = rings[i + 1]
        for j in range(sides):
            jn = (j + 1) % sides
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    if cap:
        for ring in (rings[0], rings[-1]):
            center = bm.verts.new((
                sum(v.co.x for v in ring) / sides,
                sum(v.co.y for v in ring) / sides,
                ring[0].co.z
            ))
            for j in range(sides):
                jn = (j + 1) % sides
                bm.faces.new((ring[j], ring[jn], center))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True)

def subd_sphere(n, loc, rad, m, sc=(1, 1, 1), rot=(0, 0, 0), seg=24, rings=14, sub=1, cut_bottom=0.0, solidify=0.0):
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

def subd_cone(n, loc, r1, r2, dep, m, sides=16, rot=(0, 0, 0), sub=1):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r1, radius2=r2, depth=dep)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True)

def subd_cyl(n, loc, rad, dep, m, sides=24, rot=(0, 0, 0), sub=1):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=rad, radius2=rad, depth=dep)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True)

def subd_plate(n, loc, w, h, thick, m, rot=(0, 0, 0), sub=1, bv=0.025):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= thick
        v.co.z *= h
    off = min(bv, 0.42 * thick)
    if off > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=off, offset_type="OFFSET", segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
    return _finish(bm, n, loc, rot, m, sub=sub, smooth=True)
