extends Node3D

## WPN-001 Stage 1 inspection scene. Neutral geometry only; no palette or VFX.
@export var auto_rotate: bool = true
@export_range(8.0, 60.0, 1.0) var full_rotation_seconds: float = 24.0

var turntable: Node3D
var model: Node3D
var camera: Camera3D

func _ready() -> void:
	turntable = get_node_or_null("Turntable")
	model = get_node_or_null("Turntable/Model")
	if turntable != null:
		# Begin from the reference-matching muzzle-left / stock-right hero side.
		turntable.rotation.y = PI
	if turntable == null or model == null:
		push_error("WPN001_SHOWCASE_INVALID: missing Turntable or imported Model node")
		return
	_build_studio()
	_build_camera_and_lighting()
	var mesh_count := _count_mesh_instances(model)
	if mesh_count < 4:
		push_error("WPN001_IMPORTED_GLB_INVALID: expected multiple mesh parts; found %d" % mesh_count)
		return
	print("WPN001_IMPORTED_GLB=OK; MESH_PARTS=%d" % mesh_count)

func _process(delta: float) -> void:
	if auto_rotate and is_instance_valid(turntable):
		turntable.rotate_y(TAU * delta / maxf(full_rotation_seconds, 1.0))

func _count_mesh_instances(node: Node) -> int:
	if node == null:
		return 0
	var count := 1 if node is MeshInstance3D else 0
	for child in node.get_children():
		count += _count_mesh_instances(child)
	return count

func _material(color: Color, metallic: float = 0.0, roughness: float = 0.8) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.metallic = metallic
	mat.roughness = roughness
	return mat

func _add_box(parent: Node3D, node_name: String, size: Vector3, pos: Vector3, material: Material) -> MeshInstance3D:
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.name = node_name
	var box := BoxMesh.new()
	box.size = size
	mesh_instance.mesh = box
	mesh_instance.position = pos
	mesh_instance.material_override = material
	parent.add_child(mesh_instance)
	return mesh_instance

func _build_studio() -> void:
	var warm_floor := _material(Color(0.77, 0.72, 0.65))
	var plinth_side := _material(Color(0.72, 0.67, 0.59))
	var tile_top := _material(Color(0.86, 0.81, 0.73))
	var tile_line := _material(Color(0.68, 0.63, 0.56))
	_add_box(self, "StudioFloor", Vector3(200.0, 0.08, 200.0), Vector3(0.0, -0.92, 0.0), warm_floor)
	_add_box(self, "TiledPlinthBase", Vector3(2.65, 0.22, 1.38), Vector3(0.0, -0.76, 0.0), plinth_side)
	_add_box(self, "TiledPlinthTop", Vector3(2.62, 0.035, 1.35), Vector3(0.0, -0.6325, 0.0), tile_top)
	var x := -1.27
	var index := 0
	while x <= 1.27:
		_add_box(self, "TileLineX_%02d" % index, Vector3(0.0025, 0.0015, 1.33), Vector3(x, -0.611, 0.0), tile_line)
		x += 0.075
		index += 1
	var z := -0.64
	index = 0
	while z <= 0.64:
		_add_box(self, "TileLineZ_%02d" % index, Vector3(2.60, 0.0015, 0.0025), Vector3(0.0, -0.610, z), tile_line)
		z += 0.075
		index += 1

func _build_camera_and_lighting() -> void:
	var world_environment := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color(0.82, 0.77, 0.69)
	sky_material.sky_horizon_color = Color(0.93, 0.88, 0.80)
	sky_material.ground_bottom_color = Color(0.77, 0.72, 0.65)
	sky_material.ground_horizon_color = Color(0.91, 0.86, 0.78)
	sky.sky_material = sky_material
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_energy = 0.65
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	world_environment.environment = environment
	add_child(world_environment)

	var key := DirectionalLight3D.new()
	key.name = "WarmKeyLight"
	key.rotation_degrees = Vector3(-52.0, -28.0, 0.0)
	key.light_color = Color(1.0, 0.88, 0.76)
	key.light_energy = 1.5
	key.shadow_enabled = true
	add_child(key)
	var fill := DirectionalLight3D.new()
	fill.name = "CoolFillLight"
	fill.rotation_degrees = Vector3(-32.0, 145.0, 0.0)
	fill.light_color = Color(0.78, 0.85, 1.0)
	fill.light_energy = 0.55
	fill.shadow_enabled = false
	add_child(fill)

	camera = Camera3D.new()
	camera.name = "Stage1HeroCamera"
	camera.position = Vector3(-1.05, 1.05, -1.85)
	camera.fov = 38.0
	add_child(camera)
	camera.look_at(Vector3(0.0, -0.08, 0.0), Vector3.UP)
	camera.current = true
