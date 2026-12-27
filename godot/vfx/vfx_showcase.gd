extends Node3D
## Preview of the Blender-authored animated VFX GLB. Drag to orbit.

var _pivot: Node3D
var _dragging: bool = false

func _ready() -> void:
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
	key.rotation_degrees = Vector3(-34.0, -28.0, 0.0)
	key.light_color = Color("d7d8ff")
	key.light_energy = 1.65
	add_child(key)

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
	if animation_player != null and animation_player.get_animation_list().size() > 0:
		animation_player.play(animation_player.get_animation_list()[0])

	var camera := Camera3D.new()
	camera.position = Vector3(2.05, 1.12, 4.05)
	camera.fov = 38.0
	camera.current = true
	add_child(camera)
	camera.look_at(Vector3(0.0, 0.02, 0.0), Vector3.UP)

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
