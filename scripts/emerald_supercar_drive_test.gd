extends Node3D

## Standalone playable test track for the Emerald Circuit Supercar.

@onready var vehicle: CharacterBody3D = $Vehicle
var _camera: Camera3D
var _touch_layer: CanvasLayer
var _touch_controls_root: Control
var _touch_buttons: Array[Dictionary] = []
var _touch_button_rects: Array[Dictionary] = []
var _touch_action_by_index: Dictionary = {}
var _touch_action_counts: Dictionary = {}
var _camera_look_target := Vector3.ZERO
var _camera_initialised := false


func _ready() -> void:
	_build_camera()
	_build_lighting()
	_build_reference_grid()
	_build_hud()


func _process(delta: float) -> void:
	if not is_instance_valid(vehicle) or not is_instance_valid(_camera):
		return
	# The vehicle drives along local -Z, so local +Z is behind its heading.
	# Flatten the direction to keep the chase distance stable on slopes/leans.
	var behind := vehicle.global_transform.basis.z
	behind.y = 0.0
	if behind.length_squared() < 0.0001:
		behind = Vector3(0.0, 0.0, 1.0)
	behind = behind.normalized()
	var target_position := vehicle.global_position + behind * 7.2 + Vector3.UP * 3.9
	var look_target := vehicle.global_position + Vector3.UP * 0.85
	var camera_blend := 1.0 - exp(-5.5 * delta)
	var look_blend := 1.0 - exp(-8.0 * delta)
	_camera.global_position = _camera.global_position.lerp(target_position, camera_blend)
	if not _camera_initialised:
		_camera_look_target = look_target
		_camera_initialised = true
	else:
		_camera_look_target = _camera_look_target.lerp(look_target, look_blend)
	_camera.look_at(_camera_look_target, Vector3.UP)


func _build_camera() -> void:
	_camera = Camera3D.new()
	_camera.name = "DriveTestCamera"
	_camera.position = Vector3(0.0, 3.9, 7.2)
	_camera.fov = 54.0
	_camera.near = 0.05
	_camera.far = 180.0
	add_child(_camera)
	_camera.current = true
	_camera.look_at(Vector3(0.0, 0.8, 0.0), Vector3.UP)


func _build_lighting() -> void:
	var environment_node := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.82, 0.78, 0.68, 1.0)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.72, 0.76, 0.70, 1.0)
	environment.ambient_light_energy = 0.78
	# Mobile renderer has a lower HDR range; lower the glow threshold and
	# raise intensity so the car's emerald emission blooms without washing out.
	environment.glow_enabled = true
	environment.glow_intensity = 0.76
	environment.glow_strength = 0.48
	environment.glow_bloom = 0.016
	environment.glow_hdr_threshold = 1.05
	environment.set_glow_level(1, 0.68)
	environment.set_glow_level(2, 0.42)
	environment.set_glow_level(3, 0.14)
	environment_node.environment = environment
	add_child(environment_node)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48.0, -30.0, 0.0)
	sun.light_color = Color(1.0, 0.93, 0.80, 1.0)
	sun.light_energy = 1.28
	sun.shadow_enabled = true
	add_child(sun)



func _build_reference_grid() -> void:
	# Warm ceramic presentation floor and restrained one-metre tile lines,
	# matching the reference plinth without introducing hundreds of tile meshes.
	var grid_root := Node3D.new()
	grid_root.name = "ReferenceTileGrid"
	add_child(grid_root)
	var line_material := StandardMaterial3D.new()
	line_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	line_material.albedo_color = Color(0.47, 0.42, 0.34, 1.0)
	line_material.roughness = 1.0
	for index in range(-10, 11):
		var x_line := MeshInstance3D.new()
		var x_mesh := BoxMesh.new()
		x_mesh.size = Vector3(0.012, 0.006, 20.0)
		x_mesh.material = line_material
		x_line.mesh = x_mesh
		x_line.position = Vector3(float(index), 0.006, 0.0)
		grid_root.add_child(x_line)
		var z_line := MeshInstance3D.new()
		var z_mesh := BoxMesh.new()
		z_mesh.size = Vector3(20.0, 0.006, 0.012)
		z_mesh.material = line_material
		z_line.mesh = z_mesh
		z_line.position = Vector3(0.0, 0.006, float(index))
		grid_root.add_child(z_line)
	# Raised-looking platform border, with a narrow dark underside reveal.
	var border_material := StandardMaterial3D.new()
	border_material.albedo_color = Color(0.28, 0.25, 0.21, 1.0)
	border_material.metallic = 0.16
	border_material.roughness = 0.52
	for side in [-1.0, 1.0]:
		var edge := MeshInstance3D.new()
		var edge_mesh := BoxMesh.new()
		edge_mesh.size = Vector3(20.18, 0.045, 0.10)
		edge_mesh.material = border_material
		edge.mesh = edge_mesh
		edge.position = Vector3(0.0, -0.015, side * 10.05)
		grid_root.add_child(edge)


func _build_hud() -> void:
	_touch_layer = CanvasLayer.new()
	_touch_layer.name = "DriveTestHUD"
	add_child(_touch_layer)
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_PASS
	_touch_layer.add_child(root)

	var title := Label.new()
	title.text = "EMERALD CIRCUIT  /  VEHICLE TEST"
	title.position = Vector2(24.0, 20.0)
	title.add_theme_font_size_override("font_size", 20)
	title.add_theme_color_override("font_color", Color(0.03, 0.16, 0.12, 1.0))
	root.add_child(title)

	var help := Label.new()
	help.text = "W / ↑ DRIVE     S / ↓ REVERSE     A D / ← → STEER     SPACE BRAKE     SHIFT BOOST"
	help.position = Vector2(24.0, 52.0)
	help.add_theme_font_size_override("font_size", 13)
	help.add_theme_color_override("font_color", Color(0.10, 0.20, 0.18, 1.0))
	root.add_child(help)

	var back := Button.new()
	back.text = "BACK TO SHOWROOM"
	back.position = Vector2(24.0, 92.0)
	back.size = Vector2(190.0, 46.0)
	back.text = "BACK TO PROJECT"
	back.pressed.connect(func() -> void:
		var main_scene := str(ProjectSettings.get_setting("application/run/main_scene", ""))
		if main_scene == get_tree().current_scene.scene_file_path:
			main_scene = "res://scenes/asset_showroom.tscn"
		if not main_scene.is_empty() and ResourceLoader.exists(main_scene):
			get_tree().change_scene_to_file(main_scene)
	)
	root.add_child(back)

	if DisplayServer.is_touchscreen_available():
		_touch_controls_root = root
		_make_hold_button(root, "LEFT", &"vehicle_steer_left")
		_make_hold_button(root, "RIGHT", &"vehicle_steer_right")
		_make_hold_button(root, "REVERSE", &"vehicle_reverse")
		_make_hold_button(root, "DRIVE", &"vehicle_accelerate")
		_make_hold_button(root, "BRAKE", &"vehicle_brake")
		_make_hold_button(root, "BOOST", &"vehicle_boost")
		get_viewport().size_changed.connect(_layout_touch_controls)
		_layout_touch_controls()


func _make_hold_button(parent: Control, caption: String, action: StringName) -> void:
	# These Controls are visual labels only on touch devices. InputEventScreenTouch
	# is routed by finger index below, so several controls can be held together.
	var button := Button.new()
	button.name = caption.replace(" ", "") + "TouchVisual"
	button.text = caption
	button.focus_mode = Control.FOCUS_NONE
	button.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_theme_font_size_override("font_size", 14)
	button.add_theme_color_override("font_color", Color(0.86, 0.97, 1.0, 1.0))
	var normal_style := StyleBoxFlat.new()
	normal_style.bg_color = Color(0.015, 0.045, 0.075, 0.88)
	normal_style.border_color = Color(0.20, 0.58, 0.78, 0.95)
	normal_style.set_border_width_all(2)
	normal_style.set_corner_radius_all(12)
	normal_style.content_margin_left = 5.0
	normal_style.content_margin_right = 5.0
	button.add_theme_stylebox_override("normal", normal_style)
	button.add_theme_stylebox_override("hover", normal_style)
	button.add_theme_stylebox_override("pressed", normal_style)
	parent.add_child(button)
	_touch_buttons.append({"button": button, "action": action})


func _layout_touch_controls() -> void:
	if not is_instance_valid(_touch_controls_root):
		return
	var viewport_size := get_viewport().get_visible_rect().size
	var button_width := clampf(viewport_size.x * 0.065, 70.0, 102.0)
	var button_height := clampf(viewport_size.y * 0.15, 72.0, 92.0)
	var button_size := Vector2(button_width, button_height)
	var gap := maxf(8.0, viewport_size.x * 0.012)
	var margin := maxf(16.0, viewport_size.x * 0.025)
	var bottom_margin := maxf(16.0, viewport_size.y * 0.035)
	var row_y := maxf(0.0, viewport_size.y - bottom_margin - button_height)
	var right_start := viewport_size.x - margin - (button_width * 3.0 + gap * 2.0)
	var positions: Dictionary = {
		&"vehicle_steer_left": Vector2(margin, row_y),
		&"vehicle_steer_right": Vector2(margin + button_width + gap, row_y),
		&"vehicle_reverse": Vector2(right_start, row_y),
		&"vehicle_accelerate": Vector2(right_start + button_width + gap, row_y),
		&"vehicle_brake": Vector2(right_start + (button_width + gap) * 2.0, row_y),
		&"vehicle_boost": Vector2(viewport_size.x * 0.5 - button_width * 0.5, row_y)
	}
	_touch_button_rects.clear()
	for entry in _touch_buttons:
		var button := entry["button"] as Button
		var action: StringName = entry["action"]
		var position_value: Vector2 = positions[action]
		button.position = position_value
		button.size = button_size
		_touch_button_rects.append({"rect": Rect2(position_value, button_size), "action": action})


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed:
			# Replace a duplicate press safely before assigning this finger.
			_release_touch_action_for_index(touch.index)
			_update_touch_action_for_index(touch.index, touch.position)
		else:
			_release_touch_action_for_index(touch.index)
	elif event is InputEventScreenDrag:
		var drag := event as InputEventScreenDrag
		# Fingers can move between controls; each finger owns one action at a time.
		_update_touch_action_for_index(drag.index, drag.position)


func _update_touch_action_for_index(index: int, screen_position: Vector2) -> void:
	var next_action := _touch_action_at_position(screen_position)
	var previous_action: StringName = _touch_action_by_index.get(index, &"")
	if previous_action == next_action:
		return
	_release_touch_action_for_index(index)
	if next_action.is_empty():
		return
	_touch_action_by_index[index] = next_action
	var active_count := int(_touch_action_counts.get(next_action, 0))
	_touch_action_counts[next_action] = active_count + 1
	if active_count == 0:
		Input.action_press(next_action)
		_set_touch_button_highlight(next_action, true)


func _touch_action_at_position(screen_position: Vector2) -> StringName:
	for entry in _touch_button_rects:
		var button_rect: Rect2 = entry["rect"]
		if button_rect.has_point(screen_position):
			return entry["action"] as StringName
	return &""


func _release_touch_action_for_index(index: int) -> void:
	if not _touch_action_by_index.has(index):
		return
	var action: StringName = _touch_action_by_index[index]
	_touch_action_by_index.erase(index)
	var remaining := maxi(0, int(_touch_action_counts.get(action, 0)) - 1)
	if remaining == 0:
		_touch_action_counts.erase(action)
		Input.action_release(action)
		_set_touch_button_highlight(action, false)
	else:
		_touch_action_counts[action] = remaining


func _set_touch_button_highlight(action: StringName, active: bool) -> void:
	for entry in _touch_buttons:
		if entry["action"] == action:
			var button := entry["button"] as Button
			button.modulate = Color(0.62, 0.92, 1.0, 1.0) if active else Color.WHITE


func _exit_tree() -> void:
	# Do not leave a held action behind if the test scene is closed mid-gesture.
	for action in _touch_action_counts.keys():
		Input.action_release(action as StringName)
	_touch_action_counts.clear()
	_touch_action_by_index.clear()
