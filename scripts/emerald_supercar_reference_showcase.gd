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
	if "--capture-vfx-review" in OS.get_cmdline_user_args():
		call_deferred("_capture_vfx_review")


func _build_reference_stage() -> void:
	var plinth := MeshInstance3D.new()
	plinth.name = "CeramicDisplayPlinth"
	var plinth_mesh := BoxMesh.new()
	plinth_mesh.size = Vector3(24.0, 0.56, 24.0)
	var ceramic := StandardMaterial3D.new()
	ceramic.albedo_color = Color(0.035, 0.050, 0.095, 1.0)
	ceramic.roughness = 0.32
	ceramic.metallic = 0.28
	plinth_mesh.material = ceramic
	plinth.mesh = plinth_mesh
	plinth.position.y = -0.28
	plinth.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(plinth)

	# Dark recessed undercut separates the reflective navy top from the stage base.
	var undercut := MeshInstance3D.new()
	undercut.name = "PlinthShadowReveal"
	var undercut_mesh := BoxMesh.new()
	undercut_mesh.size = Vector3(24.18, 0.16, 24.18)
	var undercut_material := StandardMaterial3D.new()
	undercut_material.albedo_color = Color(0.008, 0.012, 0.030, 1.0)
	undercut_material.metallic = 0.30
	undercut_material.roughness = 0.38
	undercut_mesh.material = undercut_material
	undercut.mesh = undercut_mesh
	undercut.position.y = -0.58
	undercut.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(undercut)

	# Fine, subdued grout lines; the grid is geometry, not a noisy procedural texture.
	var grout := StandardMaterial3D.new()
	grout.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	grout.albedo_color = Color(0.075, 0.105, 0.18, 1.0)
	grout.roughness = 1.0
	for x_index in range(-24, 25):
		var vertical_line := MeshInstance3D.new()
		vertical_line.name = "CeramicGroutX"
		var vertical_mesh := BoxMesh.new()
		vertical_mesh.size = Vector3(0.010, 0.004, 23.8)
		vertical_mesh.material = grout
		vertical_line.mesh = vertical_mesh
		vertical_line.position = Vector3(float(x_index) * 0.5, 0.004, 0.0)
		vertical_line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(vertical_line)
	for z_index in range(-24, 25):
		var horizontal_line := MeshInstance3D.new()
		horizontal_line.name = "CeramicGroutZ"
		var horizontal_mesh := BoxMesh.new()
		horizontal_mesh.size = Vector3(23.8, 0.004, 0.010)
		horizontal_mesh.material = grout
		horizontal_line.mesh = horizontal_mesh
		horizontal_line.position = Vector3(0.0, 0.004, float(z_index) * 0.5)
		horizontal_line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(horizontal_line)


func _build_lighting() -> void:
	var world := WorldEnvironment.new()
	world.name = "CoolNeonReferenceWorld"
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.018, 0.026, 0.065, 1.0)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.18, 0.24, 0.42, 1.0)
	environment.ambient_light_energy = 0.52
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environment.tonemap_exposure = 0.90
	environment.glow_enabled = true
	environment.glow_intensity = 0.32
	environment.glow_strength = 0.22
	environment.glow_bloom = 0.004
	environment.glow_hdr_threshold = 1.60
	environment.set_glow_level(1, 0.22)
	environment.set_glow_level(2, 0.11)
	environment.set_glow_level(3, 0.035)
	world.environment = environment
	add_child(world)

	var key := DirectionalLight3D.new()
	key.name = "LargeSoftKey"
	key.rotation_degrees = Vector3(-48.0, -32.0, 0.0)
	key.light_color = Color(0.48, 0.64, 1.0, 1.0)
	key.light_energy = 1.10
	key.shadow_enabled = true
	key.directional_shadow_max_distance = 32.0
	add_child(key)

	var fill := OmniLight3D.new()
	fill.name = "CoolFrontFill"
	fill.position = Vector3(-4.5, 4.2, -3.5)
	fill.light_color = Color(0.22, 0.78, 1.0, 1.0)
	fill.light_energy = 0.82
	fill.omni_range = 9.0
	fill.shadow_enabled = false
	add_child(fill)

	var rear_rim := OmniLight3D.new()
	rear_rim.name = "MagentaRearRim"
	rear_rim.position = Vector3(3.8, 3.2, 3.5)
	rear_rim.light_color = Color(0.78, 0.20, 1.0, 1.0)
	rear_rim.light_energy = 0.72
	rear_rim.omni_range = 10.0
	rear_rim.shadow_enabled = false
	add_child(rear_rim)


func _build_camera() -> void:
	var camera := Camera3D.new()
	camera.name = "ReferenceThreeQuarterCamera"
	camera.fov = 31.0
	camera.near = 0.05
	camera.far = 120.0
	add_child(camera)
	camera.position = Vector3(-5.2, 3.35, -5.7)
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
	title.add_theme_color_override("font_color", Color(0.78, 0.87, 1.0, 1.0))
	root.add_child(title)

	var subtitle := Label.new()
	subtitle.text = "REFERENCE SHOWCASE  •  GODOT 4.8"
	subtitle.position = Vector2(28.0, 51.0)
	subtitle.add_theme_font_size_override("font_size", 11)
	subtitle.add_theme_color_override("font_color", Color(0.42, 0.57, 0.75, 1.0))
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

func _capture_vfx_review() -> void:
	var camera := get_node_or_null("ReferenceThreeQuarterCamera") as Camera3D
	if camera == null:
		push_error("VFX review camera was not created.")
		get_tree().quit(2)
		return

	get_window().size = Vector2i(1280, 853)
	camera.fov = 31.0
	var target := Vector3(0.0, 0.98, 0.0)
	var hud_layer := get_node_or_null("ReferenceShowcaseHUD") as CanvasLayer
	if is_instance_valid(hud_layer):
		hud_layer.visible = false
	var reference_views := [
		{"name": "00_reference_front", "position": Vector3(0.0, 2.90, -7.10)},
		{"name": "00_reference_front_three_quarter", "position": Vector3(-5.25, 3.15, -5.45)},
		{"name": "00_reference_rear_left_three_quarter", "position": Vector3(-5.25, 3.15, 5.45)},
		{"name": "00_reference_rear_right_three_quarter", "position": Vector3(5.25, 3.15, 5.45)},
		{"name": "00_reference_left_side_profile", "position": Vector3(-8.8, 2.65, 0.0)}
	]
	for view in reference_views:
		camera.position = view["position"]
		camera.look_at(target, Vector3.UP)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		if not _save_vfx_review_frame(view["name"]):
			get_tree().quit(2)
			return

	# Add explicit top and close-up views for the roof, wheel, side surfacing and rear.
	camera.fov = 55.0
	camera.position = Vector3(0.0, 8.2, 0.0)
	camera.look_at(target, Vector3(0.0, 0.0, -1.0))
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	if not _save_vfx_review_frame("00_reference_top_roof"):
		get_tree().quit(2)
		return

	camera.fov = 40.0
	camera.position = Vector3(-3.35, 1.55, -3.12)
	camera.look_at(Vector3(-1.22, 0.58, -1.72), Vector3.UP)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	if not _save_vfx_review_frame("00_reference_front_left_wheel_detail"):
		get_tree().quit(2)
		return

	camera.fov = 46.0
	camera.position = Vector3(-4.25, 1.78, 0.15)
	camera.look_at(Vector3(-1.36, 1.06, 0.28), Vector3.UP)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	if not _save_vfx_review_frame("00_reference_side_body_detail"):
		get_tree().quit(2)
		return

	camera.fov = 40.0
	camera.position = Vector3(0.0, 1.78, 4.82)
	camera.look_at(Vector3(0.0, 0.84, 2.74), Vector3.UP)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	if not _save_vfx_review_frame("00_reference_rear_detail"):
		get_tree().quit(2)
		return

	# Keep all boost-state captures on the reference's rear three-quarter side.
	camera.fov = 31.0
	camera.position = Vector3(5.25, 3.15, 5.45)
	camera.fov = 31.0
	camera.look_at(target, Vector3.UP)
	# The controller reparents the VFX scene beneath the imported GLB root.
	# Search recursively so the showcase can trigger the real integrated child.
	var effect := vehicle.find_child("EmeraldReactorVFX", true, false)
	if effect == null:
		push_error("Integrated EmeraldReactorVFX child is missing from the vehicle.")
		get_tree().quit(2)
		return
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	effect.call("trigger_boost")
	await get_tree().create_timer(0.12).timeout
	await RenderingServer.frame_post_draw
	if not _save_vfx_review_frame("01_charge"):
		get_tree().quit(2)
		return
	await get_tree().create_timer(0.27).timeout
	await RenderingServer.frame_post_draw
	if not _save_vfx_review_frame("02_ignition"):
		get_tree().quit(2)
		return
	await get_tree().create_timer(0.36).timeout
	await RenderingServer.frame_post_draw
	if not _save_vfx_review_frame("03_peak_boost"):
		get_tree().quit(2)
		return
	await get_tree().create_timer(0.62).timeout
	await RenderingServer.frame_post_draw
	if not _save_vfx_review_frame("04_decay"):
		get_tree().quit(2)
		return
	print("VFX_REVIEW_CAPTURE_COMPLETE: nine body-reference/detail views and four boost states saved.")
	get_tree().quit()

func _save_vfx_review_frame(frame_name: String) -> bool:
	var output_dir := ProjectSettings.globalize_path("res://artifacts/vfx-review")
	var make_dir_error := DirAccess.make_dir_recursive_absolute(output_dir)
	if make_dir_error != OK and make_dir_error != ERR_ALREADY_EXISTS:
		push_error("Could not create VFX review output directory: %s" % error_string(make_dir_error))
		return false
	var image := get_viewport().get_texture().get_image()
	if image.is_empty():
		push_error("VFX review capture returned an empty viewport image.")
		return false
	var output_path := output_dir.path_join(frame_name + ".png")
	var save_error := image.save_png(output_path)
	if save_error != OK:
		push_error("Could not save VFX review frame %s: %s" % [frame_name, error_string(save_error)])
		return false
	print("VFX_REVIEW_FRAME: %s (%dx%d)" % [output_path, image.get_width(), image.get_height()])
	return true
