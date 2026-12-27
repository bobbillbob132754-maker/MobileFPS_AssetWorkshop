extends Node3D

## WPN-002 reference-matched showcase. Keeps final emerald materials readable in Godot Mobile.
@export var auto_rotate: bool = true
@export_range(8.0, 60.0, 1.0) var full_rotation_seconds: float = 24.0
@export_range(0.0, 0.2, 0.005) var energy_pulse_amount: float = 0.06

var turntable: Node3D
var model: Node3D
var camera: Camera3D
var energy_materials: Array[Dictionary] = []
var animation_clock: float = 0.0
var chrono_rotor: Node3D
var chrono_hands: Node3D
var chrono_holo_ring: Node3D
var chrono_holo_ticks: Node3D
var chrono_vortex: Node3D
var chrono_sparks: Node3D
@export_range(0.0, 3.0, 0.05) var chrono_rotor_speed: float = 0.9
@export_range(0.0, 1.0, 0.01) var chrono_hands_speed: float = 0.10
@export_range(-1.0, 1.0, 0.01) var chrono_holo_speed: float = -0.22
@export_range(-1.0, 1.0, 0.01) var chrono_vortex_speed: float = 0.34
@export_range(-1.0, 1.0, 0.01) var chrono_sparks_speed: float = -0.46

func _ready() -> void:
	turntable = get_node_or_null("Turntable")
	model = get_node_or_null("Turntable/Model")
	if turntable != null:
		# Muzzle-left / stock-right presentation, matching the supplied hero reference.
		turntable.rotation.y = PI
	if turntable == null or model == null:
		push_error("WPN002_SHOWCASE_INVALID: missing Turntable or imported Model node")
		return
	_build_studio()
	_build_camera_and_lighting()
	var mesh_count := _count_mesh_instances(model)
	if mesh_count < 16:
		push_error("WPN002_IMPORTED_GLB_INVALID: expected layered final-art mesh batches; found %d" % mesh_count)
		return
	_collect_energy_materials(model)
	chrono_rotor = _find_named_node(model, "ChronoRotor") as Node3D
	chrono_hands = _find_named_node(model, "ChronoHands") as Node3D
	chrono_holo_ring = _find_named_node(model, "ChronoHoloRing") as Node3D
	chrono_vortex = _find_named_node(model, "ChronoVortexArcs") as Node3D
	chrono_sparks = _find_named_node(model, "ChronoEnergySparks") as Node3D
	chrono_holo_ticks = _find_named_node(model, "ChronoHoloTicks") as Node3D
	if chrono_rotor == null:
		push_warning("WPN002_CHRONO_ROTOR_MISSING: imported GLB did not expose ChronoRotor by name")
	if chrono_hands == null:
		push_warning("WPN002_CHRONO_HANDS_MISSING: imported GLB did not expose ChronoHands by name")
	if chrono_holo_ring == null:
		push_warning("WPN002_CHRONO_HOLO_RING_MISSING: imported GLB did not expose ChronoHoloRing by name")
	if chrono_vortex == null:
		push_warning("WPN002_CHRONO_VORTEX_MISSING: imported GLB did not expose ChronoVortexArcs by name")
	if chrono_sparks == null:
		push_warning("WPN002_CHRONO_SPARKS_MISSING: imported GLB did not expose ChronoEnergySparks by name")
	if chrono_holo_ticks == null:
		push_warning("WPN002_CHRONO_TICKS_MISSING: imported GLB did not expose ChronoHoloTicks by name")
	print("WPN002_IMPORTED_GLB=OK; MESH_PARTS=%d; EMISSIVE_MATERIALS=%d; CHRONO_ROTOR=%s; CHRONO_HANDS=%s; CHRONO_HOLO_RING=%s; CHRONO_VORTEX=%s; CHRONO_SPARKS=%s; CHRONO_TICKS=%s" % [mesh_count, energy_materials.size(), str(chrono_rotor != null), str(chrono_hands != null), str(chrono_holo_ring != null), str(chrono_vortex != null), str(chrono_sparks != null), str(chrono_holo_ticks != null)])

func _process(delta: float) -> void:
	animation_clock += delta
	if auto_rotate and is_instance_valid(turntable):
		turntable.rotate_y(TAU * delta / maxf(full_rotation_seconds, 1.0))
	if is_instance_valid(chrono_rotor):
		chrono_rotor.rotate_y(delta * chrono_rotor_speed)
	if is_instance_valid(chrono_hands):
		chrono_hands.rotate_y(delta * chrono_hands_speed)
	if is_instance_valid(chrono_holo_ring):
		chrono_holo_ring.rotate_y(delta * chrono_holo_speed)
	if is_instance_valid(chrono_holo_ticks):
		chrono_holo_ticks.rotate_y(delta * chrono_holo_speed)
	if is_instance_valid(chrono_vortex):
		chrono_vortex.rotate_y(delta * chrono_vortex_speed)
	if is_instance_valid(chrono_sparks):
		chrono_sparks.rotate_y(delta * chrono_sparks_speed)
	for entry in energy_materials:
		var material := entry["material"] as StandardMaterial3D
		var base_energy: float = float(entry["base"])
		var phase: float = float(entry["phase"])
		if is_instance_valid(material):
			material.emission_energy_multiplier = base_energy * (1.0 - energy_pulse_amount * 0.5 + energy_pulse_amount * 0.5 * sin(animation_clock * 2.2 + phase))

func _collect_energy_materials(node: Node) -> void:
	if node is MeshInstance3D:
		var mesh_instance := node as MeshInstance3D
		if mesh_instance.mesh != null:
			for surface in range(mesh_instance.mesh.get_surface_count()):
				var source: Material = mesh_instance.get_surface_override_material(surface)
				if source == null:
					source = mesh_instance.mesh.surface_get_material(surface)
				if source is StandardMaterial3D:
					var standard := source as StandardMaterial3D
					if standard.emission_enabled:
						var runtime_material := standard.duplicate() as StandardMaterial3D
						mesh_instance.set_surface_override_material(surface, runtime_material)
						energy_materials.append({
							"material": runtime_material,
							"base": runtime_material.emission_energy_multiplier,
							"phase": float(energy_materials.size()) * 0.73
						})
	for child in node.get_children():
		_collect_energy_materials(child)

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
	_add_box(self, "TiledPlinthBase", Vector3(3.30, 0.22, 2.30), Vector3(0.0, -0.76, 0.0), plinth_side)
	_add_box(self, "TiledPlinthTop", Vector3(3.27, 0.035, 2.27), Vector3(0.0, -0.6325, 0.0), tile_top)
	var x := -1.60
	var index := 0
	while x <= 1.60:
		_add_box(self, "TileLineX_%03d" % index, Vector3(0.0025, 0.0015, 2.24), Vector3(x, -0.611, 0.0), tile_line)
		x += 0.075
		index += 1
	var z := -1.10
	index = 0
	while z <= 1.10:
		_add_box(self, "TileLineZ_%03d" % index, Vector3(3.22, 0.0015, 0.0025), Vector3(0.0, -0.611, z), tile_line)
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
	environment.ambient_light_energy = 0.72
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environment.glow_enabled = true
	environment.glow_intensity = 0.26
	environment.glow_bloom = 0.035
	environment.glow_hdr_threshold = 1.30
	world_environment.environment = environment
	add_child(world_environment)

	var key := DirectionalLight3D.new()
	key.name = "WarmKeyLight"
	key.rotation_degrees = Vector3(-52.0, -28.0, 0.0)
	key.light_color = Color(1.0, 0.88, 0.80)
	key.light_energy = 1.5
	key.shadow_enabled = true
	add_child(key)
	var fill := DirectionalLight3D.new()
	fill.name = "CoolFillLight"
	fill.rotation_degrees = Vector3(-32.0, 145.0, 0.0)
	fill.light_color = Color(0.68, 0.92, 0.80)
	fill.light_energy = 0.55
	fill.shadow_enabled = false
	add_child(fill)

	camera = Camera3D.new()
	camera.name = "ReferenceHeroCamera"
	camera.position = Vector3(-1.05, 1.05, -1.85)
	camera.fov = 36.0
	add_child(camera)
	camera.look_at(Vector3(0.0, -0.08, 0.0), Vector3.UP)
	camera.rotate_object_local(Vector3.FORWARD, deg_to_rad(-3.9))
	camera.current = true

func _find_named_node(node: Node, wanted_name: String) -> Node:
	if node.name == wanted_name:
		return node
	for child in node.get_children():
		var found := _find_named_node(child, wanted_name)
		if found != null:
			return found
	return null
