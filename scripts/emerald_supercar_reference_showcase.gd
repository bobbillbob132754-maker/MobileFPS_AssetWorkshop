extends Node3D

## Reference-style static presentation scene for the Emerald Circuit Supercar.
## The dedicated drive test remains available from the on-screen button.

const DRIVE_TEST_SCENE := "res://scenes/emerald_supercar_drive_test.tscn"

@onready var vehicle: CharacterBody3D = $Vehicle


func _ready() -> void:
	_build_reference_stage()
	_build_lighting()
	_build_camera()
	_build_hud()


func _build_reference_stage() -> void:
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

	# Dark recessed plinth undercut makes the cream top read as a separate tile slab.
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

	# Fine, subdued grout lines; the grid is geometry, not a noisy procedural texture.
	var grout := StandardMaterial3D.new()
	grout.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	grout.albedo_color = Color(0.48, 0.44, 0.37, 1.0)
	grout.roughness = 1.0
	for x_index in range(-10, 11):
		var vertical_line := MeshInstance3D.new()
		vertical_line.name = "CeramicGroutX"
		var vertical_mesh := BoxMesh.new()
		vertical_mesh.size = Vector3(0.010, 0.004, 10.78)
		vertical_mesh.material = grout
		vertical_line.mesh = vertical_mesh
		vertical_line.position = Vector3(float(x_index) * 0.5, 0.004, 0.0)
		vertical_line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(vertical_line)
	for z_index in range(-10, 11):
		var horizontal_line := MeshInstance3D.new()
		horizontal_line.name = "CeramicGroutZ"
		var horizontal_mesh := BoxMesh.new()
		horizontal_mesh.size = Vector3(10.78, 0.004, 0.010)
		horizontal_mesh.material = grout
		horizontal_line.mesh = horizontal_mesh
		horizontal_line.position = Vector3(0.0, 0.004, float(z_index) * 0.5)
		horizontal_line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(horizontal_line)


func _build_lighting() -> void:
	var world := WorldEnvironment.new()
	world.name = "WarmReferenceWorld"
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.84, 0.80, 0.72, 1.0)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.79, 0.81, 0.76, 1.0)
	environment.ambient_light_energy = 0.86
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environment.glow_enabled = true
	environment.glow_intensity = 1.18
	environment.glow_strength = 0.72
	environment.glow_bloom = 0.045
	environment.glow_hdr_threshold = 1.0
	environment.set_glow_level(1, 0.80)
	environment.set_glow_level(2, 0.52)
	environment.set_glow_level(3, 0.20)
	world.environment = environment
	add_child(world)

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


func _build_camera() -> void:
	var camera := Camera3D.new()
	camera.name = "ReferenceThreeQuarterCamera"
	camera.fov = 30.0
	camera.near = 0.05
	camera.far = 120.0
	add_child(camera)
	camera.position = Vector3(-5.0, 6.2, -5.9)
	camera.look_at(Vector3(0.0, 0.98, 0.0), Vector3.UP)
	camera.current = true


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	layer.name = "ReferenceShowcaseHUD"
	add_child(layer)

	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_PASS
	layer.add_child(root)

	var title := Label.new()
	title.text = "VEH-001  /  EMERALD CIRCUIT"
	title.position = Vector2(26.0, 22.0)
	title.add_theme_font_size_override("font_size", 20)
	title.add_theme_color_override("font_color", Color(0.055, 0.12, 0.10, 1.0))
	root.add_child(title)

	var subtitle := Label.new()
	subtitle.text = "REFERENCE SHOWCASE  •  GODOT 4.8"
	subtitle.position = Vector2(28.0, 51.0)
	subtitle.add_theme_font_size_override("font_size", 11)
	subtitle.add_theme_color_override("font_color", Color(0.20, 0.24, 0.20, 1.0))
	root.add_child(subtitle)

	var drive_button := Button.new()
	drive_button.name = "OpenDriveTest"
	drive_button.text = "OPEN DRIVE TEST"
	drive_button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	drive_button.position = Vector2(-214.0, 22.0)
	drive_button.size = Vector2(188.0, 46.0)
	drive_button.pressed.connect(func() -> void:
		if ResourceLoader.exists(DRIVE_TEST_SCENE):
			get_tree().change_scene_to_file(DRIVE_TEST_SCENE)
	)
	root.add_child(drive_button)
