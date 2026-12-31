#!/usr/bin/env python3
"""Build a watertight exposed-face voxel surface, export GLB and render six views."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector

def args_after_double_dash():
    a=sys.argv
    return a[a.index("--")+1:] if "--" in a else []

args=args_after_double_dash()
if len(args)<2:
    raise SystemExit("Usage: blender -b --python render_soldier_blender.py -- input.npz output_dir")
npz_path=os.path.abspath(args[0]); out=os.path.abspath(args[1])
os.makedirs(out,exist_ok=True)
data=np.load(npz_path)
vox=data["voxels"].astype(bool)
ny,nz,nx=vox.shape
# Voxel coordinates are height, depth, width. Convert to Blender X=width, Y=depth, Z=height.
verts=[]; faces=[]; vmap={}
def vertex(p):
    key=tuple(p)
    if key not in vmap:
        vmap[key]=len(verts); verts.append(key)
    return vmap[key]
# Face corner order is outward-facing for each of the six directions.
face_defs=[
 ((-1,0,0),[(0,0,0),(0,0,1),(0,1,1),(0,1,0)]),
 ((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),
 ((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),
 ((0,1,0),[(0,1,0),(0,1,1),(1,1,1),(1,1,0)]),
 ((0,0,-1),[(0,0,0),(0,1,0),(1,1,0),(1,0,0)]),
 ((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),
]
occupied=np.argwhere(vox)
for yi,zi,xi in occupied:
    x=int(xi); y=int(zi); z=int(ny-1-yi)
    for (dx,dy,dz),corners in face_defs:
        xx=x+dx; yy=y+dy; zz=yi-dz
        # Neighbour test in source array coordinates.
        sy=yi-dz; sz=zi+dy; sx=xi+dx
        inside=0<=sy<ny and 0<=sz<nz and 0<=sx<nx
        if inside and vox[sy,sz,sx]:
            continue
        quad=[vertex((x+cx,y+cy,z+cz)) for cx,cy,cz in corners]
        faces.append(quad)
mesh=bpy.data.meshes.new("SoldierVoxelSurface")
mesh.from_pydata(verts,[],faces); mesh.update()
obj=bpy.data.objects.new("Soldier_Surface",mesh); bpy.context.collection.objects.link(obj)
mat=bpy.data.materials.new("Neutral voxel preview"); mat.diffuse_color=(0.42,0.46,0.52,1)
mat.use_nodes=True
bs=mat.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value=(0.34,0.39,0.47,1)
bs.inputs["Metallic"].default_value=0.12
bs.inputs["Roughness"].default_value=0.72
obj.data.materials.append(mat)
# Flat faces preserve the block-built armour look.
for poly in mesh.polygons: poly.use_smooth=False
# Centre model around origin.
obj.location=(-nx/2,-nz/2,-ny/2)
bpy.context.view_layer.objects.active=obj; obj.select_set(True)
# Export the actual surface mesh.
bpy.ops.export_scene.gltf(filepath=os.path.join(out,"soldier_surface.glb"),
                          export_format="GLB", use_selection=True)
# Render setup.
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT" if hasattr(scene,"eevee") is False else "BLENDER_EEVEE"
scene.render.resolution_x=840; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.film_transparent=False
scene.world.color=(0.16,0.16,0.16)
scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"
# Remove default camera/lights, add broad studio lights.
for o in list(bpy.data.objects):
    if o.type in {"CAMERA","LIGHT"}: bpy.data.objects.remove(o,do_unlink=True)
def area(name,loc,power,size):
    ld=bpy.data.lights.new(name,"AREA"); ld.energy=power; ld.shape="DISK"; ld.size=size
    lo=bpy.data.objects.new(name,ld); scene.collection.objects.link(lo); lo.location=loc
    lo.rotation_euler=(Vector((0,0,0))-lo.location).to_track_quat("-Z","Y").to_euler()
area("Key", (220,-260,300), 1800, 180)
area("Fill",(-240,-120,170), 1100, 220)
area("Rim",(40,260,230), 1500, 160)
camd=bpy.data.cameras.new("PreviewCamera"); cam=bpy.data.objects.new("PreviewCamera",camd)
scene.collection.objects.link(cam); scene.camera=cam
camd.type="ORTHO"; camd.ortho_scale=max(nx,nz,ny)*1.32
target=Vector((0,0,0))
views={
 "voxel_front":Vector((0,-1,0.10)),
 "voxel_side":Vector((1,0,0.10)),
 "voxel_back":Vector((0,1,0.10)),
 "voxel_top":Vector((0,0,1)),
 "voxel_front_corner":Vector((1,-1,0.72)),
 "voxel_back_corner":Vector((-1,1,0.65)),
}
# Portrait orthographic framing, camera distance is irrelevant for ortho but kept clear.
for name,direction in views.items():
    direction.normalize()
    cam.location=target+direction*420
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    camd.ortho_scale=max(nx,nz,ny)*1.22
    scene.render.filepath=os.path.join(out,name+".png")
    bpy.ops.render.render(write_still=True)
print("BLENDER_EXPORT_OK",os.path.join(out,"soldier_surface.glb"))
print("BLENDER_VIEWS_OK",",".join(views.keys()))
