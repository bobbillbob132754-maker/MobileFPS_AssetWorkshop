extends Node3D
## Glow viewer. Copy this folder to res://<asset name>/ and run viewer.tscn. Drag to turn.

var _pivot := Node3D.new()

func _ready() -> void:
	var dir: String = get_script().resource_path.get_base_dir()
	var model := (load(dir.path_join(dir.get_file() + ".glb")) as PackedScene).instantiate() as Node3D
	add_child(model)
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var mat := mi.mesh.surface_get_material(i) as StandardMaterial3D
			if mat != null and mat.emission_enabled:
				mat.emission_energy_multiplier = 2.0
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("e8dccc")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("fff2ea")
	env.ambient_light_energy = 0.55
	env.glow_enabled = true
	env.glow_intensity = 0.7
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -60, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var camera := Camera3D.new()
	camera.position = Vector3(0, 0.45, 2.0)
	camera.fov = 36.0
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	add_child(_pivot)
	_pivot.add_child(camera)
	camera.look_at(Vector3.ZERO)
	_pivot.rotation.y = -PI / 3.0

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_pivot.rotation.y -= event.relative.x * 0.008
