extends Node3D
## Preview of the Blender-authored animated VFX GLB. Drag to orbit.

var _pivot: Node3D
var _dragging: bool = false

func _ready() -> void:
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("a8a5ad")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("d7d2df")
	environment.ambient_light_energy = 0.50
	environment.glow_enabled = true
	environment.glow_intensity = 0.42
	environment.glow_bloom = 0.025
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)

	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-34.0, -28.0, 0.0)
	key.light_color = Color("d7d8ff")
	key.light_energy = 0.95
	add_child(key)

	# Pale studio floor and subtle square grid, like the reference render.
	var floor := MeshInstance3D.new()
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(14.0, 14.0)
	floor.mesh = floor_mesh
	floor.position = Vector3(0.0, -0.915, 0.0)
	var floor_material := StandardMaterial3D.new()
	floor_material.albedo_color = Color("aaa7af")
	floor_material.roughness = 0.92
	floor.material_override = floor_material
	add_child(floor)

	var grid_material := StandardMaterial3D.new()
	grid_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	grid_material.albedo_color = Color("85818c")
	var grid_mesh := ImmediateMesh.new()
	grid_mesh.surface_begin(Mesh.PRIMITIVE_LINES, grid_material)
	for i in range(-12, 13):
		var line := float(i) * 0.5
		grid_mesh.surface_add_vertex(Vector3(-6.0, -0.908, line))
		grid_mesh.surface_add_vertex(Vector3(6.0, -0.908, line))
		grid_mesh.surface_add_vertex(Vector3(line, -0.908, -6.0))
		grid_mesh.surface_add_vertex(Vector3(line, -0.908, 6.0))
	grid_mesh.surface_end()
	var grid := MeshInstance3D.new()
	grid.mesh = grid_mesh
	add_child(grid)

	_pivot = Node3D.new()
	_pivot.name = "SoldierPivot"
	add_child(_pivot)
	var packed := load("res://issue_10_v18_soldier_vfx.glb") as PackedScene
	if packed == null:
		push_error("Missing Blender VFX GLB.")
		return
	var model := packed.instantiate() as Node3D
	model.name = "V18SoldierWithBlenderVFX"
	_pivot.add_child(model)
	var animation_player := _find_animation_player(model)
	if animation_player != null:
		var animation_names := animation_player.get_animation_list()
		print("VFX_ANIMATION_COUNT=", animation_names.size())
		if not animation_names.is_empty():
			var active_animation := animation_player.get_animation(animation_names[0])
			print("VFX_ANIMATION_DURATION=", active_animation.length)
			animation_player.play(animation_names[0])

	var camera := Camera3D.new()
	# Fill more of the 16:9 showcase frame while keeping the orbital VFX visible.
	camera.position = Vector3(-1.42, 0.86, -3.32)
	camera.fov = 46.0
	camera.current = true
	add_child(camera)
	camera.look_at(Vector3(0.0, 0.12, 0.0), Vector3.UP)

func _find_animation_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node as AnimationPlayer
	for child in node.get_children():
		var found := _find_animation_player(child)
		if found != null:
			return found
	return null

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_dragging = event.pressed
	elif event is InputEventMouseMotion and _dragging and is_instance_valid(_pivot):
		_pivot.rotation.y -= event.relative.x * 0.008
