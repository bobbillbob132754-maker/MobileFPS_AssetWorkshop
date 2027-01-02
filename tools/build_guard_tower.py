import bpy
import os

# Standalone chunky military guard tower.
# Blender units are metres. Run in a fresh scene for a clean export.

OUTPUT = "build-output/forest_guard_tower.glb"
COLLECTION_NAME = "03_buildings_guard_tower"
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

# Reuse the named collection if it already exists; do not create .001 copies.
collection = bpy.data.collections.get(COLLECTION_NAME)
if collection is None:
    collection = bpy.data.collections.new(COLLECTION_NAME)
if bpy.context.scene.collection.children.get(COLLECTION_NAME) is None:
    bpy.context.scene.collection.children.link(collection)


def make_material(name, colour, metallic=0.0, roughness=0.6, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    if emission:
        shader.inputs["Emission Color"].default_value = (*colour, 1)
        shader.inputs["Emission Strength"].default_value = emission
    return mat


metal = make_material("Dark grey military metal", (0.105, 0.125, 0.145), 0.75)
trim = make_material("Reinforced dark trim", (0.045, 0.055, 0.065), 0.8)
blue = make_material("Subtle blue technology", (0.015, 0.20, 0.48), 0.35, 0.3, 1.2)


def block(name, location, size, mat, bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    for old_collection in list(obj.users_collection):
        old_collection.objects.unlink(obj)
    collection.objects.link(obj)
    obj.data.materials.append(mat)

    if bevel:
        edge = obj.modifiers.new("Clean edge bevel", "BEVEL")
        edge.width = bevel
        edge.segments = 1
        edge.use_clamp_overlap = True
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj


# Four support legs and cross-bracing.
for x in (-1.25, 1.25):
    for y in (-1.15, 1.15):
        block("Reinforced support leg", (x, y, 2.0), (0.28, 0.28, 4.0), trim, 0.04)

for x in (-1.25, 1.25):
    block("Side support brace", (x, 0, 1.25), (0.22, 2.5, 0.22), metal, 0.035)
for y in (-1.15, 1.15):
    block("Front support brace", (0, y, 1.25), (2.5, 0.22, 0.22), metal, 0.035)

# Raised floor.
block("Main floor", (0, 0, 4.0), (3.4, 3.2, 0.28), trim)
block("Floor top", (0, 0, 4.16), (3.25, 3.05, 0.08), metal)

# Front and rear cabin walls, with large open window spaces.
for y in (-1.45, 1.45):
    block("Cabin lower wall", (0, y, 4.62), (3.0, 0.18, 0.85), metal)
    block("Cabin upper lintel", (0, y, 5.85), (3.0, 0.18, 0.35), trim)
    for x in (-1.35, 1.35):
        block("Cabin window post", (x, y, 5.25), (0.25, 0.22, 1.0), trim)

# Side walls and matching window openings.
for x in (-1.5, 1.5):
    block("Cabin lower side wall", (x, 0, 4.65), (0.18, 2.7, 0.85), metal)
    block("Cabin upper side lintel", (x, 0, 5.85), (0.18, 2.7, 0.35), trim)
    for y in (-1.2, 1.2):
        block("Side window post", (x, y, 5.25), (0.22, 0.25, 1.0), trim)

# Roof slabs.
block("Cabin roof", (0, 0, 6.15), (3.5, 3.4, 0.28), trim)
block("Roof top panel", (0, 0, 6.31), (3.25, 3.15, 0.08), metal)

# Small blue lights under the windows and at the platform edge.
for y in (-1.57, 1.57):
    block("Blue cabin light", (0, y, 4.95), (1.0, 0.035, 0.055), blue, 0.015)
for x in (-1.35, 1.35):
    block("Blue support light", (x, -1.65, 4.0), (0.12, 0.035, 0.08), blue, 0.015)

# Select only this tower, apply its modifiers and export a GLB.
bpy.ops.object.select_all(action="DESELECT")
for obj in collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = next(iter(collection.objects), None)
bpy.ops.object.convert(target="MESH")

triangles = 0
for obj in collection.objects:
    if obj.type == "MESH":
        obj.data.calc_loop_triangles()
        triangles += len(obj.data.loop_triangles)

if triangles >= 3000:
    raise RuntimeError(f"Triangle budget exceeded: {triangles}")

bpy.ops.export_scene.gltf(
    filepath=OUTPUT,
    export_format="GLB",
    use_selection=True,
)
if not os.path.isfile(OUTPUT) or os.path.getsize(OUTPUT) == 0:
    raise RuntimeError("GLB export missing or empty")

print(f"FINAL_TRIANGLE_COUNT={triangles}")
print(f"GLB_PATH={OUTPUT}")
print(f"GLB_BYTES={os.path.getsize(OUTPUT)}")
