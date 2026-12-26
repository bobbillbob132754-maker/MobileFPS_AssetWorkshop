extends Node3D
## Neutral stage-1 showcase for the Issue #6 V2 geometry-only checkpoint.
## Godot Movie Maker records this scene; no colour or VFX is enabled here.

const V2_SCENE_PATH := "res://assets/vehicles/emerald_circuit_supercar_v2/emerald_circuit_supercar_v2.tscn"
const RECORD_DURATION_SECONDS := 30.0

var _vehicle: CharacterBody3D
var _camera: Camera3D
var _elapsed := 0.0
var _status_label: Label
var _look_target_current := Vector3.ZERO
var _camera_look_initialised := false


func _ready() -> void:
	_setup_environment()
	_setup_stage()
	_setup_vehicle()
	_setup_camera()
	_setup_title_card()


func _process(delta: float) -> void:
	_elapsed += delta
	if not is_instance_valid(_vehicle) or not is_instance_valid(_camera):
		return

	var t := minf(_elapsed, RECORD_DURATION_SECONDS)
	var target_position := _vehicle.global_position
	var camera_position := Vector3.ZERO
	var look_target := target_position + Vector3.UP * 0.95

	# 0–10s: one complete 360-degree orbit around the full silhouette.
	if t < 10.0:
		var angle := TAU * t / 10.0
		camera_position = target_position + Vector3(cos(angle) * 10.0, 3.45, sin(angle) * 10.0)
	# 10–13s: elevated three-quarter view to show roof and rear-deck footprint.
	elif t < 13.0:
		camera_position = target_position + Vector3(7.8, 7.3, -7.2)
	# 13–16s: low front-quarter view to inspect stance and wheel-arch clearance.
	elif t < 16.0:
		camera_position = target_position + Vector3(7.0, 1.75, -7.8)
		look_target = target_position + Vector3.UP * 0.72
	# 16–20s: close-up of the pointed front and sloped windscreen.
	elif t < 20.0:
		camera_position = _vehicle.to_global(Vector3(0.8, 2.05, -5.25))
		look_target = _vehicle.to_global(Vector3(0.0, 1.05, -1.85))
	# 20–24s: close-up of the front wheel and thick stepped fender arch.
	elif t < 24.0:
		camera_position = _vehicle.to_global(Vector3(3.15, 1.55, -2.65))
		look_target = _vehicle.to_global(Vector3(1.40, 0.77, -1.90))
	# 24–27s: rear deck and wing close-up.
	elif t < 27.0:
		camera_position = _vehicle.to_global(Vector3(0.9, 2.1, 5.05))
		look_target = _vehicle.to_global(Vector3(0.0, 1.55, 2.45))
	# 27–30s: pull back to a rear three-quarter hold. Stage 1 has no effects.
	else:
		camera_position = target_position + Vector3(7.5, 3.0, 7.7)
		look_target = target_position + Vector3(0.0, 1.0, 0.45)

	var position_blend := 1.0 - exp(-4.8 * delta)
	var look_blend := 1.0 - exp(-5.8 * delta)
	_camera.global_position = _camera.global_position.lerp(camera_position, position_blend)
	if not _camera_look_initialised:
		_look_target_current = look_target
		_camera_look_initialised = true
	else:
		_look_target_current = _look_target_current.lerp(look_target, look_blend)
	_camera.look_at(_look_target_current, Vector3.UP)

	if _elapsed >= RECORD_DURATION_SECONDS + 0.2:
		get_tree().quit()


func _setup_environment() -> void:
	var world_environment := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.10, 0.115, 0.14, 1.0)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.74, 0.77, 0.82, 1.0)
	environment.ambient_light_energy = 0.82
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environment.glow_enabled = false
	world_environment.environment = environment
	add_child(world_environment)


func _setup_stage() -> void:
	var floor_material := StandardMaterial3D.new()
	floor_material.albedo_color = Color(0.36, 0.39, 0.44, 1.0)
	floor_material.roughness = 0.86
	var floor := MeshInstance3D.new()
	floor.name = "V2_Neutral_Tiled_Showroom_Floor"
	var plane := PlaneMesh.new()
	plane.size = Vector2(42.0, 42.0)
	floor.mesh = plane
	floor.material_override = floor_material
	floor.position.y = -0.065
	add_child(floor)

	var line_material := StandardMaterial3D.new()
	line_material.albedo_color = Color(0.27, 0.30, 0.35, 1.0)
	line_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for index in range(-18, 19):
		var coordinate := float(index)
		_add_floor_line(line_material, Vector3(coordinate, -0.052, 0.0), Vector3(0.012, 0.006, 36.0))
		_add_floor_line(line_material, Vector3(0.0, -0.052, coordinate), Vector3(36.0, 0.006, 0.012))


func _add_floor_line(material: Material, position: Vector3, size: Vector3) -> void:
	var line := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	line.mesh = mesh
	line.material_override = material
	line.position = position
	add_child(line)


func _setup_vehicle() -> void:
	var packed := load(V2_SCENE_PATH) as PackedScene
	if packed == null:
		push_error("Could not load Issue #6 V2 vehicle scene: " + V2_SCENE_PATH)
		return
	_vehicle = packed.instantiate() as CharacterBody3D
	if _vehicle == null:
		push_error("Issue #6 V2 vehicle scene did not instantiate as CharacterBody3D.")
		return
	_vehicle.name = "Issue6V2_PlainShape"
	_vehicle.drive_enabled = false
	_vehicle.effects_enabled = false
	add_child(_vehicle)
	var pivot_count := _count_wheel_pivots(_vehicle)
	if pivot_count != 4:
		push_error("Issue #6 V2 must expose exactly four wheel pivots; found %d." % pivot_count)
	else:
		print("ISSUE6_V2_IMPORTED_GLB=OK; WHEEL_PIVOTS=4")


func _count_wheel_pivots(parent: Node) -> int:
	var count := 1 if parent is Node3D and parent.name.ends_with("WheelPivot") else 0
	for child in parent.get_children():
		count += _count_wheel_pivots(child)
	return count


func _setup_camera() -> void:
	_camera = Camera3D.new()
	_camera.name = "Issue6_V2_MovieMaker_Camera"
	_camera.current = true
	_camera.fov = 48.0
	_camera.near = 0.05
	_camera.far = 180.0
	_camera.position = Vector3(8.0, 4.0, -9.0)
	add_child(_camera)
	_camera.look_at(Vector3(0.0, 1.0, 0.0), Vector3.UP)


func _setup_title_card() -> void:
	var canvas := CanvasLayer.new()
	canvas.layer = 20
	add_child(canvas)
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	canvas.add_child(root)
	_status_label = Label.new()
	_status_label.text = "ISSUE #6 V2  •  PLAIN BLOCK SHAPE  •  COLOUR AND EFFECTS AFTER APPROVAL"
	_status_label.anchor_left = 0.5
	_status_label.anchor_top = 0.025
	_status_label.anchor_right = 0.5
	_status_label.offset_left = -360.0
	_status_label.offset_top = 0.0
	_status_label.offset_right = 360.0
	_status_label.offset_bottom = 40.0
	_status_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_status_label.add_theme_font_size_override("font_size", 18)
	_status_label.add_theme_color_override("font_color", Color(0.9, 0.93, 0.97, 0.94))
	root.add_child(_status_label)
