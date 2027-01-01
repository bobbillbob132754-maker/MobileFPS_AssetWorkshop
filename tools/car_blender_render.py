import os
import bpy
from mathutils import Vector

# Non-destructive inspection: source mesh, materials and geometry are never edited.
output_dir = os.path.join(os.getcwd(), 'render-output')
os.makedirs(output_dir, exist_ok=True)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath='f2fe6126-ab0f-4373-a9e3-ed0a7c429f6e.glb')
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
if not meshes:
    raise RuntimeError('No mesh found in source GLB')

bpy.context.view_layer.update()
points = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
mins = Vector(tuple(min(p[i] for p in points) for i in range(3)))
maxs = Vector(tuple(max(p[i] for p in points) for i in range(3)))
center = (mins + maxs) * 0.5
size = maxs - mins
span = max(size)
print('INSPECTION_ONLY_SOURCE_UNCHANGED')
print('MODEL_BOUNDS_MIN', tuple(mins))
print('MODEL_BOUNDS_MAX', tuple(maxs))
print('MODEL_SIZE_X_Y_Z', tuple(size))
print('LIKELY_LONG_AXIS', 'X' if size.x == max(size) else ('Y' if size.y == max(size) else 'Z'))
print('LIKELY_UP_AXIS', 'Z (Blender world up)')

for obj in meshes:
    print('SOURCE_OBJECT', obj.name, 'VERTS', len(obj.data.vertices), 'FACES', len(obj.data.polygons))
    print('SOURCE_MATERIALS', [slot.material.name if slot.material else None for slot in obj.material_slots])
    material_faces = {}
    for poly in obj.data.polygons:
        material_faces[poly.material_index] = material_faces.get(poly.material_index, 0) + 1
    print('SOURCE_MATERIAL_FACE_COUNTS', material_faces)

    # Count connected vertex islands without changing topology.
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
        lo = Vector(tuple(min(p[k] for p in coords) for k in range(3)))
        hi = Vector(tuple(max(p[k] for p in coords) for k in range(3)))
        print('SOURCE_ISLAND', island_id, 'VERTS', len(island), 'CENTER', tuple((lo + hi) * 0.5), 'SIZE', tuple(hi - lo))
        island_id += 1

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 900
scene.render.resolution_y = 650
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.render.image_settings.color_mode = 'RGBA'

# Add only lights and a camera. Do not replace or edit source materials.
scene.world.color = (0.08, 0.08, 0.08)

# Render-only clay override: keeps imported source materials untouched.
clay = bpy.data.materials.new('TEMP_RENDER_ONLY_NEUTRAL_GREY')
clay.diffuse_color = (0.42, 0.44, 0.47, 1.0)
clay.use_nodes = True
bsdf = clay.node_tree.nodes.get('Principled BSDF')
if bsdf:
    bsdf.inputs['Base Color'].default_value = (0.42, 0.44, 0.47, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.72
scene.view_layers[0].material_override = clay
print('RENDER_ONLY_GREY_OVERRIDE_SOURCE_MATERIALS_UNCHANGED')

def add_area(name, offset, power, area_size):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = area_size
    lamp = bpy.data.objects.new(name, data)
    scene.collection.objects.link(lamp)
    lamp.location = center + Vector(offset) * span
    lamp.rotation_euler = (center - lamp.location).to_track_quat('-Z', 'Y').to_euler()

add_area('Inspection key', (1.4, -1.8, 1.6), 1400, span * 1.4)
add_area('Inspection fill', (-1.5, 1.4, 0.8), 900, span * 1.5)
add_area('Inspection rim', (0.2, 0.8, -1.5), 1000, span * 1.2)

cam_data = bpy.data.cameras.new('Inspection camera')
cam = bpy.data.objects.new('Inspection camera', cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.type = 'ORTHO'

# Measured bounds show X is the long axis, Y is width and Z is height.
# Therefore front/rear look along X, side along Y, and top along Z.
views = [
    ('front', Vector((1, 0, 0)), Vector((0, 0, 1))),
    ('side', Vector((0, 1, 0)), Vector((0, 0, 1))),
    ('rear', Vector((-1, 0, 0)), Vector((0, 0, 1))),
    ('top', Vector((0, 0, 1)), Vector((1, 0, 0))),
]
aspect = scene.render.resolution_x / scene.render.resolution_y
for name, direction, up in views:
    cam.location = center + direction * span * 2.8
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    horizontal = size.y if name in ('front', 'rear') else (size.x if name == 'side' else size.x)
    vertical = size.z if name != 'top' else size.y
    cam_data.ortho_scale = max(horizontal, vertical * aspect) * 1.35
    scene.render.filepath = os.path.join(output_dir, f'render-{name}.png')
    bpy.ops.render.render(write_still=True)

print('CAR_GEOMETRY_INSPECTION_COMPLETE')
