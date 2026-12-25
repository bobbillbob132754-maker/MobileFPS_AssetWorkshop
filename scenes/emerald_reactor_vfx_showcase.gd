extends Node3D

## Minimal warm-studio preview scene for the reusable Emerald Reactor VFX.

const VFX_SCENE := "res://assets/vfx/emerald_reactor/emerald_reactor_vfx.tscn"


func _ready() -> void:
	_build_environment()
	_build_platform()
	_build_camera()
	_build_instruction()


func _build_environment() -> void:
	var world := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.84, 0.80, 0.71, 1.0)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.78, 0.80, 0.73, 1.0)
	environment.ambient_light_energy = 0.88
	environment.glow_enabled = true
	environment.glow_intensity = 1.12
	environment.glow_strength = 0.68
	environment.glow_bloom = 0.035
	environment.glow_hdr_threshold = 1.05
	environment.set_glow_level(1, 0.78)
	environment.set_glow_level(2, 0.46)
	environment.set_glow_level(3, 0.22)
	world.environment = environment
	add_child(world)

	var key := DirectionalLight3D.new()
	key.name = "StudioKeyLight"
	key.rotation_degrees = Vector3(-48.0, -32.0, 0.0)
	key.light_color = Color(1.0, 0.94, 0.82)
	key.light_energy = 1.22
	key.shadow_enabled = true
	add_child(key)


func _build_platform() -> void:
	var platform := MeshInstance3D.new()
	platform.name = "WarmIvoryVFXPlatform"
	var platform_mesh := BoxMesh.new()
	platform_mesh.size = Vector3(5.2, 0.18, 5.2)
	var platform_material := StandardMaterial3D.new()
	platform_material.albedo_color = Color(0.78, 0.73, 0.64, 1.0)
	platform_material.roughness = 0.92
	platform_mesh.material = platform_material
	platform.mesh = platform_mesh
	platform.position.y = -0.09
	add_child(platform)

	var grid_material := StandardMaterial3D.new()
	grid_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	grid_material.albedo_color = Color(0.53, 0.48, 0.39, 0.52)
	grid_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	for index in range(-10, 11):
		var line_a := MeshInstance3D.new()
		var mesh_a := BoxMesh.new()
		mesh_a.size = Vector3(0.012, 0.004, 5.2)
		mesh_a.material = grid_material
		line_a.mesh = mesh_a
		line_a.position = Vector3(float(index) * 0.25, 0.004, 0.0)
		add_child(line_a)
		var line_b := MeshInstance3D.new()
		var mesh_b := BoxMesh.new()
		mesh_b.size = Vector3(5.2, 0.004, 0.012)
		mesh_b.material = grid_material
		line_b.mesh = mesh_b
		line_b.position = Vector3(0.0, 0.004, float(index) * 0.25)
		add_child(line_b)


func _build_camera() -> void:
	var camera := Camera3D.new()
	camera.name = "VFXShowcaseCamera"
	camera.position = Vector3(4.2, 2.65, 5.8)
	camera.fov = 48.0
	camera.near = 0.05
	camera.far = 80.0
	add_child(camera)
	camera.current = true
	camera.look_at(Vector3(0.0, 1.10, 0.0), Vector3.UP)


func _build_instruction() -> void:
	var layer := CanvasLayer.new()
	var label := Label.new()
	label.text = "EMERALD REACTOR  /  AUTO-CYCLING BOOST   •   PRESS SPACE TO TRIGGER"
	label.position = Vector2(22.0, 20.0)
	label.add_theme_font_size_override("font_size", 15)
	label.add_theme_color_override("font_color", Color(0.04, 0.18, 0.13))
	layer.add_child(label)
	add_child(layer)
