"""Issue #6 Supercar V2 — neutral, grid-built geometry-only source of truth."""
from __future__ import annotations

import bpy
import json
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "assets/vehicles/emerald_circuit_supercar_v2"
PREVIEW_DIR = ROOT / "previews/emerald_circuit_supercar_v2"
BLEND_PATH = MODEL_DIR / "emerald_circuit_supercar_v2.blend"
GLB_PATH = MODEL_DIR / "emerald_circuit_supercar_v2_model.glb"
AUDIT_PATH = PREVIEW_DIR / "emerald_circuit_supercar_v2_audit.json"

# All vehicle geometry is centred on one 0.10 m lattice. Front is -Z.
GRID_SIZE = 0.10
RENDER_SIZE = (1280, 720)
RENDER_SAMPLES = 48
WHEEL_CENTRES = {
    "FrontLeft_WheelPivot": (-1.40, 0.62, -1.90),
    "FrontRight_WheelPivot": (1.40, 0.62, -1.90),
    "RearLeft_WheelPivot": (-1.40, 0.62, 1.80),
    "RearRight_WheelPivot": (1.40, 0.62, 1.80),
}
WHEEL_WELL_Z = (-1.90, 1.80)
WHEEL_WELL_Y = 0.62
WHEEL_WELL_RADIUS = 0.76
WHEEL_OUTER_RADIUS = 0.68
WHEEL_INNER_RADIUS = 0.47
BODY_STATIONS = [
    (-3.20, 0.16, 0.34, 0.72), (-3.00, 0.34, 0.32, 0.82),
    (-2.80, 0.60, 0.32, 0.92), (-2.50, 0.92, 0.32, 1.02),
    (-2.20, 1.22, 0.32, 1.10), (-1.80, 1.50, 0.32, 1.18),
    (-1.15, 1.60, 0.32, 1.22), (-0.45, 1.60, 0.32, 1.24),
    (0.45, 1.60, 0.32, 1.26), (1.20, 1.62, 0.32, 1.30),
    (1.80, 1.65, 0.32, 1.30), (2.30, 1.55, 0.32, 1.22),
    (2.70, 1.38, 0.32, 1.08), (3.00, 1.18, 0.32, 0.92),
    (3.20, 0.88, 0.32, 0.82),
]
COCKPIT_STATIONS = [
    (-1.20, 0.92, 1.12, 1.28), (-0.92, 0.91, 1.13, 1.52),
    (-0.62, 0.86, 1.14, 1.78), (-0.25, 0.78, 1.15, 1.90),
    (0.42, 0.76, 1.15, 1.90), (0.78, 0.80, 1.15, 1.84),
    (1.10, 0.90, 1.14, 1.60), (1.42, 1.00, 1.12, 1.34),
]
NEUTRAL = (0.52, 0.52, 0.52, 1.0)

# Outward-facing square corners; internal faces are omitted during emission.
FACES = (
    ((1,0,0), ((.5,-.5,-.5),(.5,.5,-.5),(.5,.5,.5),(.5,-.5,.5))),
    ((-1,0,0), ((-.5,-.5,.5),(-.5,.5,.5),(-.5,.5,-.5),(-.5,-.5,-.5))),
    ((0,1,0), ((-.5,.5,-.5),(-.5,.5,.5),(.5,.5,.5),(.5,.5,-.5))),
    ((0,-1,0), ((-.5,-.5,.5),(-.5,-.5,-.5),(.5,-.5,-.5),(.5,-.5,.5))),
    ((0,0,1), ((-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5))),
    ((0,0,-1), ((-.5,.5,-.5),(.5,.5,-.5),(.5,-.5,-.5),(-.5,-.5,-.5))),
)


def gi(value: float) -> int:
    return int(round(value / GRID_SIZE))


def cell(x: float, y: float, z: float) -> tuple[int, int, int]:
    return gi(x), gi(y), gi(z)


def add_box(cells: set[tuple[int, int, int]], lo: tuple[float,float,float], hi: tuple[float,float,float]) -> None:
    a, b = [gi(v) for v in lo], [gi(v) for v in hi]
    for x in range(min(a[0],b[0]), max(a[0],b[0])+1):
        for y in range(min(a[1],b[1]), max(a[1],b[1])+1):
            for z in range(min(a[2],b[2]), max(a[2],b[2])+1):
                cells.add((x,y,z))


def interpolate(profile: list[tuple[float,...]], z: float) -> tuple[float,...]:
    if z <= profile[0][0]: return profile[0][1:]
    if z >= profile[-1][0]: return profile[-1][1:]
    for a,b in zip(profile, profile[1:]):
        if a[0] <= z <= b[0]:
            t=(z-a[0])/(b[0]-a[0])
            return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    raise RuntimeError(f"No profile interval for {z}")


def build_body() -> set[tuple[int,int,int]]:
    cells=set()
    for iz in range(gi(-3.2), gi(3.2)+1):
        z=iz*GRID_SIZE
        half_width, lower, upper=interpolate(BODY_STATIONS,z)
        for ix in range(-gi(half_width), gi(half_width)+1):
            x=ix*GRID_SIZE
            for iy in range(gi(lower), gi(upper)+1):
                y=iy*GRID_SIZE
                inside=any((y-WHEEL_WELL_Y)**2+(z-wz)**2 < WHEEL_WELL_RADIUS**2 for wz in WHEEL_WELL_Z)
                if abs(x)>=0.90 and inside and y < WHEEL_WELL_Y+WHEEL_WELL_RADIUS:
                    continue
                cells.add((ix,iy,iz))
    return cells


def build_nose(cells: set[tuple[int,int,int]]) -> None:
    add_box(cells,(-1.38,.22,-2.96),(1.38,.32,-2.76))
    add_box(cells,(-1.18,.30,-3.08),(1.18,.40,-2.90))
    for side in (-1,1):
        add_box(cells,(side*1.38-.10,.34,-2.74),(side*1.38+.10,.52,-2.42))


def build_wheel_arches(cells: set[tuple[int,int,int]]) -> None:
    for side in (-1,1):
        for wz in WHEEL_WELL_Z:
            for x_layer in (1.48,1.58,1.68):
                for sample in range(17):
                    angle=-math.pi/2+math.pi*sample/16
                    for radius in (.76,.86):
                        cells.add(cell(side*x_layer, WHEEL_WELL_Y+math.cos(angle)*radius, wz+math.sin(angle)*radius))


def build_cockpit() -> set[tuple[int,int,int]]:
    cells=set()
    for iz in range(gi(COCKPIT_STATIONS[0][0]), gi(COCKPIT_STATIONS[-1][0])+1):
        z=iz*GRID_SIZE
        half_width,lower,upper=interpolate(COCKPIT_STATIONS,z)
        for ix in range(-gi(half_width),gi(half_width)+1):
            for iy in range(gi(lower),gi(upper)+1):
                cells.add((ix,iy,iz))
    return cells


def build_side_sills(cells: set[tuple[int,int,int]]) -> None:
    for side in (-1,1):
        x0,x1=side*1.50-.10,side*1.50+.10
        add_box(cells,(x0,.42,-.95),(x1,.62,.95))
        add_box(cells,(x0,.42,-2.85),(x1,.62,-2.72))
        add_box(cells,(x0,.42,2.62),(x1,.62,2.82))


def build_wing(cells: set[tuple[int,int,int]]) -> None:
    add_box(cells,(-1.60,1.91,2.60),(1.60,2.10,2.90))
    add_box(cells,(-1.48,2.10,2.60),(1.48,2.18,2.90))
    for side in (-1,1):
        add_box(cells,(side*1.52-.08,1.64,2.56),(side*1.52+.08,2.17,2.94))
        add_box(cells,(side*.78-.08,1.40,2.22),(side*.78+.08,1.94,2.38))
        add_box(cells,(side*.78-.18,1.36,2.18),(side*.78+.18,1.46,2.48))


def build_lights(cells: set[tuple[int,int,int]]) -> None:
    # Stage 1 deliberately has no light geometry; Stage 2 edits this function.
    return


def build_wheel_cells() -> set[tuple[int,int,int]]:
    cells=set()
    for ix in range(-3,4):
        for iy in range(-7,8):
            for iz in range(-7,8):
                radius=math.hypot(iy*GRID_SIZE, iz*GRID_SIZE)
                if WHEEL_INNER_RADIUS <= radius <= WHEEL_OUTER_RADIUS:
                    cells.add((ix,iy,iz))
                if abs(ix) in (2,3) and .28 <= radius <= .43:
                    cells.add((ix,iy,iz))
                if abs(ix)<=1 and radius<=.18:
                    cells.add((ix,iy,iz))
    return cells


def neutral_material() -> bpy.types.Material:
    material=bpy.data.materials.new("V2_Plain_Block_Neutral_Grey")
    material.diffuse_color=NEUTRAL
    material.use_nodes=True
    bsdf=material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value=NEUTRAL
    bsdf.inputs["Metallic"].default_value=.12
    bsdf.inputs["Roughness"].default_value=.48
    return material


def emit_grid_mesh(name: str, cells: set[tuple[int,int,int]], material: bpy.types.Material, parent: bpy.types.Object|None=None) -> tuple[bpy.types.Object,int,int]:
    vertices=[]; faces=[]
    for ix,iy,iz in sorted(cells):
        center=(ix*GRID_SIZE,iy*GRID_SIZE,iz*GRID_SIZE)
        for normal,corners in FACES:
            nx,ny,nz=normal
            if (ix+nx,iy+ny,iz+nz) in cells:
                continue
            start=len(vertices)
            vertices.extend(tuple(center[i]+corner[i]*GRID_SIZE for i in range(3)) for corner in corners)
            faces.append((start,start+1,start+2,start+3))
    mesh=bpy.data.meshes.new(name+"_GridMesh")
    mesh.from_pydata(vertices,[],faces); mesh.materials.append(material); mesh.update()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    if parent is not None: obj.parent=parent
    obj["grid_size_m"]=GRID_SIZE; obj["occupied_cells"]=len(cells); obj["exposed_square_faces"]=len(faces)
    return obj,len(vertices),len(faces)


def build_wheels(material: bpy.types.Material, root: bpy.types.Object) -> tuple[list,list,list,dict]:
    wheel_cells=build_wheel_cells(); pivots=[]; meshes=[]; exposed=0
    for name,position in WHEEL_CENTRES.items():
        pivot=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(pivot)
        pivot.parent=root; pivot.empty_display_type="CIRCLE"; pivot.empty_display_size=.12; pivot.location=position
        pivot["wheel_pivot_contract"]="Vehicle controller spins X and steers front Y"
        wheel,_,faces=emit_grid_mesh(name.replace("Pivot","VoxelWheel"),wheel_cells,material,pivot)
        exposed+=faces; pivots.append(pivot); meshes.append(wheel)
    return pivots,meshes,wheel_cells,{"exposed_faces":exposed}


def create_stage() -> None:
    # Blender is Z-up. The car is authored in an internal (X=width, Y=height,
    # Z=length) frame, then the V2 root rotates it upright for Blender.
    floor_mat=bpy.data.materials.new("Studio_Grey_Floor"); floor_mat.diffuse_color=(.36,.39,.44,1); floor_mat.use_nodes=True
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.36,.39,.44,1)
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.82
    line_mat=bpy.data.materials.new("Studio_Tile_Grid"); line_mat.diffuse_color=(.28,.31,.36,1); line_mat.use_nodes=True
    line_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.28,.31,.36,1)
    line_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.9
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.06)); floor=bpy.context.object; floor.name="Studio_Grey_Tiled_Floor"; floor.data.materials.append(floor_mat)
    for offset in range(-16,17):
        lines=(("Tile_Line_X",(0,float(offset),-.045),(32,.012,.008)),("Tile_Line_Y",(float(offset),0,-.045),(.012,32,.008)))
        for name,location,scale in lines:
            bpy.ops.mesh.primitive_cube_add(size=1,location=location); line=bpy.context.object; line.name=name; line.dimensions=scale
            bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); line.data.materials.append(line_mat)


def aim(obj: bpy.types.Object,target: tuple[float,float,float],up="Z") -> None:
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z",up).to_euler()


def camera(name: str, location: tuple[float,float,float],target: tuple[float,float,float],ortho=True,scale=8.6,up="Y") -> bpy.types.Object:
    data=bpy.data.cameras.new(name+"_Data"); obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj)
    obj.location=location; data.type="ORTHO" if ortho else "PERSP"; data.ortho_scale=scale; data.lens=58; data.clip_end=150; aim(obj,target,up)
    return obj


def setup_render() -> None:
    scene=bpy.context.scene
    items={item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in items else "BLENDER_EEVEE"
    scene.eevee.taa_render_samples=RENDER_SAMPLES
    scene.render.resolution_x,scene.render.resolution_y=RENDER_SIZE; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGBA"; scene.render.image_settings.color_depth="8"
    scene.render.film_transparent=False; scene.view_settings.view_transform="AgX"; scene.view_settings.look="AgX - Medium High Contrast"
    world=bpy.data.worlds.new("Issue6_Grey_Studio_World") if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world=world; world.use_nodes=True; world.node_tree.nodes["Background"].inputs["Color"].default_value=(.075,.09,.12,1); world.node_tree.nodes["Background"].inputs["Strength"].default_value=.45
    for name,loc,energy,size in (("Studio_Key_Area",(3,5,7),1750,7),("Studio_Fill_Area",(-6,-2,4.8),950,6),("Studio_Rim_Area",(2,-5,6),1150,5)):
        data=bpy.data.lights.new(name+"_Data","AREA"); obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj)
        obj.location=loc; data.energy=energy; data.shape="DISK"; data.size=size; aim(obj,(0,0,.8))


def render_views() -> dict:
    # Blender world axes: +Z up; +Y is the vehicle nose after rotating
    # the internal Y-up car frame by +90 degrees around X.
    specs={
        "front":((0,11.5,2.3),(0,0,.96),True,5.8,"Z"),
        "side":((11.5,0,2.3),(0,0,.96),True,8.8,"Z"),
        "rear":((0,-11.5,2.35),(0,0,.95),True,5.8,"Z"),
        "top":((0,0,13),(0,0,0),True,8.2,"Y"),
        "front_three_quarter":((7.5,8.8,4.6),(0,0,1.0),False,5.8,"Z"),
        "rear_three_quarter":((7.8,-8.4,4.4),(0,0,1.25),False,5.8,"Z"),
    }
    rendered={}
    for name,(loc,target,is_ortho,scale,up) in specs.items():
        cam=camera("Issue6_Fixed_Camera_"+name,loc,target,is_ortho,scale,up); bpy.context.scene.camera=cam
        path=PREVIEW_DIR/f"v2_{name}.png"; bpy.context.scene.render.filepath=str(path); bpy.ops.render.render(write_still=True)
        rendered[name]=str(path.relative_to(ROOT))
    return rendered


def main() -> None:
    MODEL_DIR.mkdir(parents=True,exist_ok=True); PREVIEW_DIR.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    for group in (bpy.data.meshes,bpy.data.curves,bpy.data.cameras,bpy.data.lights,bpy.data.materials):
        for datablock in list(group):
            if datablock.users==0: group.remove(datablock)
    material=neutral_material(); body=build_body(); build_nose(body); build_wheel_arches(body)
    body.update(build_cockpit()); build_side_sills(body); build_wing(body); build_lights(body)
    root=bpy.data.objects.new("V2_VehicleRoot",None); bpy.context.collection.objects.link(root)
    # Internal car axes are X=width, Y=up, Z=length. Convert to Blender's
    # native X=width, Y=depth, Z=up frame; glTF export converts back to Y-up.
    root.rotation_euler[0]=math.radians(90.0)
    body_obj,body_vertices,body_faces=emit_grid_mesh("V2_Grid_Body",body,material,root)
    pivots,wheel_meshes,wheel_cells,wheel_audit=build_wheels(material,root)
    create_stage(); setup_render(); views=render_views()
    bpy.context.scene.camera=camera("V2_Showcase_Camera",(7.5,8.8,4.6),(0,0,1),False,5.8)
    bpy.context.view_layer.update()
    # Audit dimensions stay in the car's semantic internal axes even though
    # the root is rotated into Blender Z-up coordinates for rendering/export.
    root_inverse=root.matrix_world.inverted_safe()
    car_meshes=[body_obj]+wheel_meshes; points=[]
    for obj in car_meshes:
        points.extend(tuple(root_inverse @ (obj.matrix_world @ v.co)) for v in obj.data.vertices)
    points.extend(tuple(root_inverse @ p.matrix_world.translation) for p in pivots)
    minimum=[min(p[i] for p in points) for i in range(3)]; maximum=[max(p[i] for p in points) for i in range(3)]
    dimensions=[round(maximum[i]-minimum[i],4) for i in range(3)]
    audit={
        "asset":"VEH-001 V2 — Issue #6 plain grid-block shape","stage":1,"source_script":"blender/build_emerald_supercar_v2.py",
        "grid_size_m":GRID_SIZE,"body_occupied_cells":len(body),"body_exposed_faces":body_faces,"body_vertices":body_vertices,
        "wheel_occupied_cells_each":len(wheel_cells),"wheel_exposed_faces_total":wheel_audit["exposed_faces"],
        "static_material_batches":1,"static_body_material":material.name,"all_car_parts_neutral_grey":True,
        "remesh_or_voxel_filter_modifiers":0,"hidden_body_faces_emitted":0,"wheel_pivots":[p.name for p in pivots],
        "dimensions_xyz_m":dimensions,"bounds_xyz_m":{"min":minimum,"max":maximum},"render_size":list(RENDER_SIZE),"fixed_views":views,
        "side_view_reference":"inferred from Issue #6 top-right three-quarter panel; no true side view",
        "top_view_reference":"inferred from Issue #6 top-right three-quarter panel; no true top view",
        "front_three_quarter_reference":"Issue #6 top-right panel is the tie-breaker",
        "notes":["Grid-aligned 0.10 m cubes built from scratch; no old vehicle body or police geometry is imported.","Body, nose, arches, cockpit, sills and wing are one exposed-face mesh batch.","Four wheel meshes remain independently attached to the exact controller pivot names.","Stage 1 has no paint, lights, emissives, particles, holograms or boost effects."]
    }
    AUDIT_PATH.write_text(json.dumps(audit,indent=2),encoding="utf-8")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in [root,body_obj]+pivots+wheel_meshes: obj.select_set(True)
    bpy.context.view_layer.objects.active=root
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    bpy.ops.export_scene.gltf(filepath=str(GLB_PATH),export_format="GLB",use_selection=True,export_apply=True,export_yup=True)
    print("V2_BUILD_AUDIT="+json.dumps(audit,sort_keys=True))
    print(f"V2_BUILD_COMPLETE grid={GRID_SIZE:.3f} body_cells={len(body)} body_faces={body_faces} bounds={dimensions}")

if __name__=="__main__": main()
