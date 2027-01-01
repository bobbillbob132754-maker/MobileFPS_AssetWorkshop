import bpy, os

source = os.path.abspath("build-output/issue-16-blue-purple-voxel-car.blend")
output = os.path.abspath("src/issue16-car.glb")
if not os.path.isfile(source):
    raise RuntimeError("The saved Issue 16 Blender file was not downloaded.")

bpy.ops.wm.open_mainfile(filepath=source)

# Export only the car meshes. Exclude the large studio floor, camera and lights;
# the browser viewer supplies its own phone-friendly lighting and ground.
for obj in bpy.context.scene.objects:
    obj.select_set(False)
selected = [obj for obj in bpy.context.scene.objects if obj.type in {"MESH", "CURVE"} and obj.name != "Ground" and not obj.hide_render]
if not selected:
    raise RuntimeError("No car mesh objects were found in the Blender file.")
for obj in selected:
    obj.select_set(True)
bpy.context.view_layer.objects.active = selected[0]

os.makedirs(os.path.dirname(output), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=output,
    export_format="GLB",
    use_selection=True,
    export_apply=True
)
if not os.path.isfile(output) or os.path.getsize(output) < 10000:
    raise RuntimeError("GLB export is missing or unexpectedly small.")
print("ISSUE16_GLB_EXPORT_COMPLETE:", output, os.path.getsize(output), "bytes")
