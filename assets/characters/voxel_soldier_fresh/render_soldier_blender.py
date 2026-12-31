#!/usr/bin/env python3
"""Build a solid exposed-face voxel surface, export GLB and render six views.
Uses only Blender's bundled Python modules; no NumPy install is needed.
"""
import bpy, sys, os, ast, zipfile, struct
from mathutils import Vector

def args_after_double_dash():
    a=sys.argv
    return a[a.index("--")+1:] if "--" in a else []

def read_bool_npy_from_npz(path, member="voxels.npy"):
    with zipfile.ZipFile(path,"r") as zf: raw=zf.read(member)
    if raw[:6] != b"\x93NUMPY": raise RuntimeError("Invalid NPY array in voxel archive.")
    major=raw[6]
    if major==1: hlen=struct.unpack("<H",raw[8:10])[0]; start=10
    else: hlen=struct.unpack("<I",raw[8:12])[0]; start=12
    header=ast.literal_eval(raw[start:start+hlen].decode("latin1").strip())
    if header.get("descr") not in ("|b1","?"):
        raise RuntimeError("Expected boolean voxel array, found "+str(header.get("descr")))
    shape=header["shape"]; payload=raw[start+hlen:]
    expected=shape[0]*shape[1]*shape[2]
    if len(payload)!=expected: raise RuntimeError(f"Voxel data size mismatch: {len(payload)} vs {expected}.")
    return payload,shape

args=args_after_double_dash()
if len(args)<2: raise SystemExit("Usage: blender -b --python render_soldier_blender.py -- input.npz output_dir")
npz_path=os.path.abspath(args[0]); out=os.path.abspath(args[1]); os.makedirs(out,exist_ok=True)
vox,(ny,nz,nx)=read_bool_npy_from_npz(npz_path)
def occupied(yi,zi,xi):
    if yi<0 or yi>=ny or zi<0 or zi>=nz or xi<0 or xi>=nx: return False
    return vox[(yi*nz+zi)*nx+xi] != 0

verts=[]; faces=[]; vmap={}
def vertex(p):
    key=tuple(p)
    if key not in vmap: vmap[key]=len(verts); verts.append(key)
    return vmap[key]
face_defs=[
 ((-1,0,0),[(0,0,0),(0,0,1),(0,1,1),(0,1,0)]),
 ((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),
 ((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),
 ((0,1,0),[(0,1,0),(0,1,1),(1,1,1),(1,1,0)]),
 ((0,0,-1),[(0,0,0),(0,1,0),(1,1,0),(1,0,0)]),
 ((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),
]
for yi in range(ny):
  for zi in range(nz):
    for xi in range(nx):
      if not occupied(yi,zi,xi): continue
      x=xi; y=zi; z=ny-1-yi
      for (dx,dy,dz),corners in face_defs:
        if occupied(yi-dz,zi+dy,xi+dx): continue
        faces.append([vertex((x+cx,y+cy,z+cz)) for cx,cy,cz in corners])
mesh=bpy.data.meshes.new("SoldierVoxelSurface"); mesh.from_pydata(verts,[],faces); mesh.update()
obj=bpy.data.objects.new("Soldier_Surface",mesh); bpy.context.collection.objects.link(obj)
mat=bpy.data.materials.new("Neutral voxel preview"); mat.diffuse_color=(0.42,0.46,0.52,1); mat.use_nodes=True
bs=mat.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value=(0.34,0.39,0.47,1)
bs.inputs["Metallic"].default_value=0.12; bs.inputs["Roughness"].default_value=0.72
obj.data.materials.append(mat)
for poly in mesh.polygons: poly.use_smooth=False
obj.location=(-nx/2,-nz/2,-ny/2)
bpy.context.view_layer.objects.active=obj; obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(out,"soldier_surface.glb"),export_format="GLB",use_selection=True)
scene=bpy.context.scene; scene.render.engine="BLENDER_EEVEE_NEXT"
scene.render.resolution_x=840; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
scene.view_settings.view_transform="Standard"; scene.view_settings.look="Medium High Contrast"
if scene.world is None: scene.world=bpy.data.worlds.new("World")
scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.16,0.16,0.16,1)
for o in list(bpy.data.objects):
    if o.type in {"CAMERA","LIGHT"}: bpy.data.objects.remove(o,do_unlink=True)
def area(name,loc,power,size):
    ld=bpy.data.lights.new(name,"AREA"); ld.energy=power; ld.shape="DISK"; ld.size=size
    lo=bpy.data.objects.new(name,ld); scene.collection.objects.link(lo); lo.location=loc
    lo.rotation_euler=(Vector((0,0,0))-lo.location).to_track_quat("-Z","Y").to_euler()
area("Key",(220,-260,300),1800,180); area("Fill",(-240,-120,170),1100,220); area("Rim",(40,260,230),1500,160)
camd=bpy.data.cameras.new("PreviewCamera"); cam=bpy.data.objects.new("PreviewCamera",camd)
scene.collection.objects.link(cam); scene.camera=cam; camd.type="ORTHO"; target=Vector((0,0,0))
views={
 "voxel_front":Vector((0,-1,0.10)), "voxel_side":Vector((1,0,0.10)),
 "voxel_back":Vector((0,1,0.10)), "voxel_top":Vector((0,0,1)),
 "voxel_front_corner":Vector((1,-1,0.72)), "voxel_back_corner":Vector((-1,1,0.65))}
for name,direction in views.items():
    direction.normalize(); cam.location=target+direction*420
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    camd.ortho_scale=max(nx,nz,ny)*1.22
    scene.render.filepath=os.path.join(out,name+".png"); bpy.ops.render.render(write_still=True)
print("BLENDER_EXPORT_OK",os.path.join(out,"soldier_surface.glb"))
print("BLENDER_VIEWS_OK",",".join(views.keys()))
