import os
import bpy
from mathutils import Vector

output_dir = os.path.join(os.getcwd(), 'render-output')
os.makedirs(output_dir, exist_ok=True)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath='f2fe6126-ab0f-4373-a9e3-ed0a7c429f6e.glb')
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
# Diagnostic pass: inspect source parts and material assignments before any remesh/material changes.
for obj in meshes:
    print('SOURCE_OBJECT', obj.name, 'VERTS', len(obj.data.vertices), 'FACES', len(obj.data.polygons))
    print('SOURCE_MATERIALS', obj.name, [slot.material.name if slot.material else None for slot in obj.material_slots])
    counts = {}
    for poly in obj.data.polygons:
        counts[poly.material_index] = counts.get(poly.material_index, 0) + 1
    print('SOURCE_MATERIAL_FACE_COUNTS', obj.name, counts)
    adjacency = [[] for _ in obj.data.vertices]
    for edge in obj.data.edges:
        a, b = edge.vertices
        adjacency[a].append(b)
        adjacency[b].append(a)
    unseen = set(range(len(obj.data.vertices)))
    island_id = 0
    while unseen:
        seed = unseen.pop()
        stack = [seed]
        island = [seed]
        while stack:
            current = stack.pop()
            for neighbour in adjacency[current]:
                if neighbour in unseen:
                    unseen.remove(neighbour)
                    stack.append(neighbour)
                    island.append(neighbour)
        coords = [obj.matrix_world @ obj.data.vertices[i].co for i in island]
        lo = Vector((min(p.x for p in coords), min(p.y for p in coords), min(p.z for p in coords)))
        hi = Vector((max(p.x for p in coords), max(p.y for p in coords), max(p.z for p in coords)))
        print('SOURCE_ISLAND', obj.name, island_id, 'VERTS', len(island), 'CENTER', tuple((lo + hi) * 0.5), 'SIZE', tuple(hi - lo))
        island_id += 1
if not meshes:
    raise RuntimeError('No mesh found in source GLB')

bpy.context.view_layer.update()
points = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
mins = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
maxs = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
center = (mins + maxs) * 0.5
span = max(maxs.x-mins.x, maxs.y-mins.y, maxs.z-mins.z)
if span <= 0:
    raise RuntimeError('Invalid source model bounds')

for obj in meshes:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    obj.data.remesh_mode = 'VOXEL'
    obj.data.remesh_voxel_size = span / 80.0
    obj.data.remesh_voxel_adaptivity = 0.0
    bpy.ops.object.voxel_remesh()
    obj.select_set(False)

mat = bpy.data.materials.new('Emerald metallic render approximation')
mat.diffuse_color = (0.015, 0.36, 0.17, 1.0)
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.012, 0.30, 0.12, 1.0)
bsdf.inputs['Metallic'].default_value = 0.92
bsdf.inputs['Roughness'].default_value = 0.12
for obj in meshes:
    obj.data.materials.clear()
    obj.data.materials.append(mat)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 900
scene.render.resolution_y = 650
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.world.color = (0.12, 0.15, 0.20)
scene.view_settings.view_transform = 'AgX'

def area(name, loc, power, size, colour):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = size
    data.color = colour
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector(center) - obj.location).to_track_quat('-Z', 'Y').to_euler()

area('Large cool key', center + Vector((span*1.4, span*1.8, span*1.2)), 1800, span*1.3, (0.78,0.88,1.0))
area('Long white reflection', center + Vector((-span*1.4, span*0.8, -span*0.5)), 2200, span*1.5, (1.0,1.0,1.0))
area('Mint rim', center + Vector((span*0.2, span*0.6, -span*1.8)), 1300, span*1.0, (0.55,1.0,0.82))

cam_data = bpy.data.cameras.new('Preview camera')
cam = bpy.data.objects.new('Preview camera', cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.type = 'ORTHO'
cam_data.ortho_scale = span * 1.65
views = [
    ('front', Vector((0, span*0.35, span*2.4))),
    ('side', Vector((span*2.4, span*0.35, 0))),
    ('rear', Vector((0, span*0.35, -span*2.4))),
    ('top', Vector((0, span*2.5, 0))),
]
for name, offset in views:
    cam.location = center + offset
    up = Vector((0,0,-1)) if name == 'top' else Vector((0,1,0))
    cam.rotation_euler = (Vector(center) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(output_dir, f'render-{name}.png')
    bpy.ops.render.render(write_still=True)
print('CAR_BLENDER_RENDER_COMPLETE')
