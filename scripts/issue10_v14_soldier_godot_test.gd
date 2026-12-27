extends Node3D

## Headless Godot 4.8 import and orientation sanity check for the V14 soldier.

func _ready() -> void:
	call_deferred("_validate_soldier")


func _validate_soldier() -> void:
	var soldier := get_node_or_null("Soldier")
	if soldier == null:
		push_error("ISSUE10_V14_GODOT_FAIL: soldier scene instance is missing.")
		get_tree().quit(1)
		return

	var mesh_nodes := soldier.find_children("*", "MeshInstance3D", true, false)
	var bounds := AABB()
	var first_point := true
	var mesh_count := 0

	for node in mesh_nodes:
		var mesh_instance := node as MeshInstance3D
		if mesh_instance == null or mesh_instance.mesh == null:
			continue
		mesh_count += 1
		var local_bounds := mesh_instance.get_aabb()
		for corner_index in range(8):
			var corner := Vector3(
				local_bounds.position.x + (local_bounds.size.x if (corner_index & 1) != 0 else 0.0),
				local_bounds.position.y + (local_bounds.size.y if (corner_index & 2) != 0 else 0.0),
				local_bounds.position.z + (local_bounds.size.z if (corner_index & 4) != 0 else 0.0)
			)
			var world_point := mesh_instance.global_transform * corner
			if first_point:
				bounds = AABB(world_point, Vector3.ZERO)
				first_point = false
			else:
				bounds = bounds.expand(world_point)

	if mesh_count < 1 or first_point:
		push_error("ISSUE10_V14_GODOT_FAIL: GLB imported no visible mesh instances.")
		get_tree().quit(1)
		return

	var dimensions := bounds.size
	if dimensions.y <= dimensions.x or dimensions.y <= dimensions.z:
		push_error("ISSUE10_V14_AXIS_FAIL: expected upright Y-up character, got " + str(dimensions))
		get_tree().quit(1)
		return

	print("ISSUE10_V14_GODOT_PASS mesh_nodes=", mesh_count, " bounds=", dimensions)
	get_tree().quit(0)
