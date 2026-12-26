extends Node3D

## VEH-002 reference showcase.
## Presentation follows the Emerald Circuit Supercar's approved warm ceramic studio:
## large gridded tile platform, recessed undercut, filmic warm/cool lighting,
## and a perspective three-quarter camera.

@export var model_path: String = "res://godot/assets/voxel_police_car.glb"


func _ready() -> void:
	_setup_environment()
	_setup_lighting()
	_setup_camera()
	_build_pedestal()
	_load_asset()
	_setup_particles()
	_setup_return_button()


func _setup_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.84, 0.80, 0.72, 1.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.79, 0.81, 0.76, 1.0)
	env.ambient_light_energy = 0.86
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 1.18
	env.glow_strength = 0.72
	env.glow_bloom = 0.045
	env.glow_hdr_threshold = 1.0
	env.set_glow_level(1, 0.80)
	env.set_glow_level(2, 0.52)
	env.set_glow_level(3, 0.20)

	var world := WorldEnvironment.new()
	world.name = "WarmReferenceWorld"
	world.environment = env
	add_child(world)


func _setup_lighting() -> void:
	var key := DirectionalLight3D.new()
	key.name = "LargeSoftKey"
	key.rotation_degrees = Vector3(-48.0, -32.0, 0.0)
	key.light_color = Color(1.0, 0.94, 0.83, 1.0)
	key.light_energy = 1.48
	key.shadow_enabled = true
	key.directional_shadow_max_distance = 32.0
	add_child(key)

	var fill := OmniLight3D.new()
	fill.name = "CoolFrontFill"
	fill.position = Vector3(-4.5, 4.2, -3.5)
	fill.light_color = Color(0.66, 0.88, 0.82, 1.0)
	fill.light_energy = 1.6
	fill.omni_range = 9.0
	fill.shadow_enabled = false
	add_child(fill)

	var rim := OmniLight3D.new()
	rim.name = "SoftRearRim"
	rim.position = Vector3(3.4, 3.0, 4.5)
	rim.light_color = Color(0.78, 0.90, 1.0, 1.0)
	rim.light_energy = 0.72
	rim.omni_range = 8.0
	rim.shadow_enabled = false
	add_child(rim)


func _setup_camera() -> void:
	var camera := Camera3D.new()
	camera.name = "ReferenceThreeQuarterCamera"
	camera.fov = 30.0
	camera.near = 0.05
	camera.far = 120.0
	add_child(camera)
	camera.position = Vector3(-5.0, 6.2, -5.9)
	camera.look_at(Vector3(0.0, 0.98, 0.0), Vector3.UP)
	camera.current = true


func _build_pedestal() -> void:
	var plinth := MeshInstance3D.new()
	plinth.name = "CeramicDisplayPlinth"
	var plinth_mesh := BoxMesh.new()
	plinth_mesh.size = Vector3(10.8, 0.56, 10.8)
	var ceramic := StandardMaterial3D.new()
	ceramic.albedo_color = Color(0.72, 0.68, 0.59, 1.0)
	ceramic.roughness = 0.88
	ceramic.metallic = 0.035
	plinth_mesh.material = ceramic
	plinth.mesh = plinth_mesh
	plinth.position.y = -0.28
	plinth.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(plinth)

	var undercut := MeshInstance3D.new()
	undercut.name = "PlinthShadowReveal"
	var undercut_mesh := BoxMesh.new()
	undercut_mesh.size = Vector3(10.98, 0.16, 10.98)
	var undercut_material := StandardMaterial3D.new()
	undercut_material.albedo_color = Color(0.16, 0.15, 0.13, 1.0)
	undercut_material.metallic = 0.20
	undercut_material.roughness = 0.52
	undercut_mesh.material = undercut_material
	undercut.mesh = undercut_mesh
	undercut.position.y = -0.58
	undercut.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(undercut)

	var grout := StandardMaterial3D.new()
	grout.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	grout.albedo_color = Color(0.48, 0.44, 0.37, 1.0)
	grout.roughness = 1.0

	var grid := ImmediateMesh.new()
	var grid_instance := MeshInstance3D.new()
	grid_instance.name = "CeramicGroutGrid"
	grid_instance.mesh = grid
	grid_instance.material_override = grout
	grid.surface_begin(Mesh.PRIMITIVE_LINES)
	for index in range(-10, 11):
		var offset := float(index) * 0.5
		grid.surface_add_vertex(Vector3(offset, 0.004, -5.39))
		grid.surface_add_vertex(Vector3(offset, 0.004, 5.39))
		grid.surface_add_vertex(Vector3(-5.39, 0.004, offset))
		grid.surface_add_vertex(Vector3(5.39, 0.004, offset))
	grid.surface_end()
	grid_instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(grid_instance)


func _load_asset() -> void:
	# Load the checked-in GLB directly. This avoids depending on a generated
	# .godot/imported cache when the project is opened headlessly or freshly copied.
	if not FileAccess.file_exists(model_path):
		push_error("Police interceptor GLB not found: " + model_path)
		return

	var gltf_document := GLTFDocument.new()
	var gltf_state := GLTFState.new()
	var import_error := gltf_document.append_from_file(model_path, gltf_state)
	if import_error != OK:
		push_error("Police interceptor GLB could not be parsed: %s (%s)" % [model_path, error_string(import_error)])
		return

	var vehicle := gltf_document.generate_scene(gltf_state) as Node3D
	if vehicle == null:
		push_error("Police interceptor GLB did not generate a Node3D scene: " + model_path)
		return
	vehicle.name = "VoxelPoliceCar"
	add_child(vehicle)


func _setup_particles() -> void:
	_add_ember_emitter(Vector3(-1.30, 0.88, 0.60), Color(0.15, 0.62, 1.0))
	_add_ember_emitter(Vector3(1.30, 0.88, 0.60), Color(1.0, 0.16, 0.16))


func _add_ember_emitter(position_value: Vector3, emission_color: Color) -> void:
	var particles := GPUParticles3D.new()
	particles.position = position_value
	particles.amount = 18
	particles.lifetime = 2.2

	var process_material := ParticleProcessMaterial.new()
	process_material.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process_material.emission_box_extents = Vector3(0.9, 0.35, 0.35)
	process_material.gravity = Vector3(0.0, 0.16, 0.0)
	process_material.initial_velocity_min = 0.05
	process_material.initial_velocity_max = 0.15
	process_material.scale_min = 0.025
	process_material.scale_max = 0.05
	particles.process_material = process_material

	var particle_mesh := BoxMesh.new()
	particle_mesh.size = Vector3.ONE
	var glow_material := StandardMaterial3D.new()
	glow_material.albedo_color = emission_color
	glow_material.emission_enabled = true
	glow_material.emission = emission_color
	glow_material.emission_energy_multiplier = 2.4
	particle_mesh.material = glow_material
	particles.draw_pass_1 = particle_mesh

	add_child(particles)

func _setup_return_button() -> void:
	var canvas := CanvasLayer.new()
	canvas.name = "StageNavigation"
	canvas.layer = 10
	add_child(canvas)

	var root := Control.new()
	root.name = "NavigationRoot"
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_PASS
	canvas.add_child(root)

	var back := Button.new()
	back.name = "BackToProjectButton"
	back.text = "BACK TO PROJECT"
	back.anchor_left = 0.025
	back.anchor_top = 0.025
	back.offset_left = 0.0
	back.offset_top = 0.0
	back.offset_right = 244.0
	back.offset_bottom = 66.0
	back.custom_minimum_size = Vector2(224.0, 60.0)
	back.focus_mode = Control.FOCUS_NONE
	back.add_theme_font_size_override("font_size", 16)
	back.add_theme_color_override("font_color", Color(0.88, 0.97, 1.0, 1.0))
	var normal_style := StyleBoxFlat.new()
	normal_style.bg_color = Color(0.015, 0.045, 0.075, 0.94)
	normal_style.border_color = Color(0.22, 0.66, 0.88, 1.0)
	normal_style.set_border_width_all(2)
	normal_style.set_corner_radius_all(12)
	back.add_theme_stylebox_override("normal", normal_style)
	var hover_style := normal_style.duplicate() as StyleBoxFlat
	hover_style.bg_color = Color(0.035, 0.11, 0.16, 0.98)
	back.add_theme_stylebox_override("hover", hover_style)
	var pressed_style := normal_style.duplicate() as StyleBoxFlat
	pressed_style.bg_color = Color(0.06, 0.18, 0.24, 1.0)
	back.add_theme_stylebox_override("pressed", pressed_style)
	back.pressed.connect(_return_to_project)
	root.add_child(back)


func _return_to_project() -> void:
	var main_scene := str(ProjectSettings.get_setting("application/run/main_scene", ""))
	var current_scene_path := get_tree().current_scene.scene_file_path if get_tree().current_scene != null else ""
	if main_scene.is_empty() or main_scene == current_scene_path:
		main_scene = "res://scenes/asset_showroom.tscn"
	if not ResourceLoader.exists(main_scene):
		push_error("Configured project scene could not be found: " + main_scene)
		return
	var change_error := get_tree().change_scene_to_file(main_scene)
	if change_error != OK:
		push_error("Could not return to project scene: " + error_string(change_error))
