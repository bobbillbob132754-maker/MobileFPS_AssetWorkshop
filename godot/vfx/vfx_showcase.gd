extends Node3D
## Standalone Godot 4.8 live preview. Drag with the mouse to orbit the soldier.

var _pivot: Node3D
var _dragging: bool = false

func _ready() -> void:
	_setup_environment()
	_setup_model()
	_setup_camera()

func _setup_environment() -> void:
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("090914")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("a7a0c5")
	environment.ambient_light_energy = 0.62
	environment.glow_enabled = true
	environment.glow_intensity = 1.1
	environment.glow_bloom = 0.18
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)

	var key := DirectionalLight3D.new()
	key.name = "CoolStudioKey"
	key.rotation_degrees = Vector3(-34.0, -28.0, 0.0)
	key.light_color = Color("d7d8ff")
	key.light_energy = 1.65
	key.shadow_enabled = true
	add_child(key)

	var rim := OmniLight3D.new()
	rim.name = "MagentaRim"
	rim.position = Vector3(-1.25, 0.75, -0.65)
	rim.light_color = Color("ff36c8")
	rim.light_energy = 1.25
	rim.omni_range = 3.5
	rim.shadow_enabled = false
	add_child(rim)

func _setup_model() -> void:
	_pivot = Node3D.new()
	_pivot.name = "SoldierPivot"
	add_child(_pivot)

	var model_scene := load("res://issue_10_v18_soldier.glb") as PackedScene
	if model_scene == null:
		push_error("Missing res://issue_10_v18_soldier.glb")
		return
	var model := model_scene.instantiate() as Node3D
	model.name = "V18Soldier"
	_pivot.add_child(model)

	var vfx_script := load("res://soldier_energy_vfx.gd") as Script
	if vfx_script == null:
		push_error("Missing res://soldier_energy_vfx.gd")
		return
	var vfx := Node3D.new()
	vfx.name = "AnimatedEnergyVFX"
	vfx.set_script(vfx_script)
	model.add_child(vfx)
	_pivot.rotation.y = deg_to_rad(-12.0)

func _setup_camera() -> void:
	var camera := Camera3D.new()
	camera.name = "ShowcaseCamera"
	camera.position = Vector3(2.05, 1.12, 4.05)
	camera.fov = 38.0
	camera.current = true
	add_child(camera)
	camera.look_at(Vector3(0.0, 0.02, 0.0), Vector3.UP)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_dragging = event.pressed
	elif event is InputEventMouseMotion and _dragging and is_instance_valid(_pivot):
		_pivot.rotation.y -= event.relative.x * 0.008
