extends Node3D

## Standalone playable test track for the Emerald Circuit Supercar.

@onready var vehicle: CharacterBody3D = $Vehicle
var _camera: Camera3D
var _touch_layer: CanvasLayer


func _ready() -> void:
	_build_camera()
	_build_lighting()
	_build_hud()


func _process(delta: float) -> void:
	if not is_instance_valid(vehicle) or not is_instance_valid(_camera):
		return
	var target_position := vehicle.global_position + Vector3(0.0, 3.7, 6.6)
	_camera.global_position = _camera.global_position.lerp(target_position, minf(1.0, delta * 5.5))
	_camera.look_at(vehicle.global_position + Vector3(0.0, 0.85, 0.0), Vector3.UP)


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
	environment.background_color = Color(0.012, 0.020, 0.024, 1.0)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.28, 0.38, 0.34, 1.0)
	environment.ambient_light_energy = 0.62
	# Mobile renderer has a lower HDR range; lower the glow threshold and
	# raise intensity so the car's emerald emission blooms without washing out.
	environment.glow_enabled = true
	environment.glow_intensity = 1.32
	environment.glow_strength = 0.76
	environment.glow_bloom = 0.055
	environment.glow_hdr_threshold = 0.88
	environment.set_glow_level(1, 0.82)
	environment.set_glow_level(2, 0.54)
	environment.set_glow_level(3, 0.24)
	environment_node.environment = environment
	add_child(environment_node)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48.0, -30.0, 0.0)
	sun.light_color = Color(1.0, 0.94, 0.82, 1.0)
	sun.light_energy = 1.05
	sun.shadow_enabled = true
	add_child(sun)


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
		if not main_scene.is_empty() and ResourceLoader.exists(main_scene):
			get_tree().change_scene_to_file(main_scene)
	)
	root.add_child(back)

	if DisplayServer.is_touchscreen_available():
		var button_size := Vector2(86.0, 78.0)
		var screen_size := get_viewport().get_visible_rect().size
		_make_hold_button(root, "LEFT", Vector2(24.0, screen_size.y - 106.0), button_size, "vehicle_steer_left")
		_make_hold_button(root, "RIGHT", Vector2(120.0, screen_size.y - 106.0), button_size, "vehicle_steer_right")
		_make_hold_button(root, "REVERSE", Vector2(screen_size.x - 286.0, screen_size.y - 106.0), button_size, "vehicle_reverse")
		_make_hold_button(root, "DRIVE", Vector2(screen_size.x - 190.0, screen_size.y - 106.0), button_size, "vehicle_accelerate")
		_make_hold_button(root, "BRAKE", Vector2(screen_size.x - 94.0, screen_size.y - 106.0), button_size, "vehicle_brake")
		_make_hold_button(root, "BOOST", Vector2(screen_size.x * 0.5 - 43.0, screen_size.y - 106.0), Vector2(86.0, 78.0), "vehicle_boost")


func _make_hold_button(parent: Control, caption: String, position_value: Vector2, size_value: Vector2, action: StringName) -> void:
	var button := Button.new()
	button.text = caption
	button.position = position_value
	button.size = size_value
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size", 15)
	button.button_down.connect(_press_action.bind(action))
	button.button_up.connect(_release_action.bind(action))
	parent.add_child(button)


func _press_action(action: StringName) -> void:
	Input.action_press(action)


func _release_action(action: StringName) -> void:
	Input.action_release(action)
