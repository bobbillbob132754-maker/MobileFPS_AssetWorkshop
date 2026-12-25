extends Node3D

## Standalone cream-studio preview scene for VEH-002 — Voxel Police Interceptor.
## The reusable vehicle itself lives in godot/assets/vehicles/voxel_police_car/.

@export var model_path: String = "res://godot/assets/vehicles/voxel_police_car/voxel_police_car.tscn"


func _ready() -> void:
	_setup_environment()
	_setup_lighting()
	_setup_camera()
	_build_pedestal()
	_load_asset()
	_setup_particles()


func _setup_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.95, 0.91, 0.86)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1.0, 0.96, 0.90)
	env.ambient_light_energy = 0.30
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = true
	env.glow_intensity = 0.6
	env.glow_bloom = 0.12
	env.glow_hdr_threshold = 1.0

	var world_environment := WorldEnvironment.new()
	world_environment.name = "PoliceInterceptorStudioEnvironment"
	world_environment.environment = env
	add_child(world_environment)


func _setup_lighting() -> void:
	var sun := DirectionalLight3D.new()
	sun.name = "WarmKeyLight"
	sun.rotation_degrees = Vector3(-48.0, 38.0, 0.0)
	sun.light_color = Color(1.0, 0.96, 0.89)
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 1.2
	add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.name = "CoolFillLight"
	fill.rotation_degrees = Vector3(-25.0, -135.0, 0.0)
	fill.light_color = Color(0.84, 0.90, 1.0)
	fill.light_energy = 0.25
	fill.shadow_enabled = false
	add_child(fill)


func _setup_camera() -> void:
	var camera := Camera3D.new()
	camera.name = "PoliceInterceptorCamera"
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 5.6
	camera.position = Vector3(-5.2, 4.1, 5.2)
	add_child(camera)
	camera.look_at(Vector3(0.0, 0.65, 0.0), Vector3.UP)
	camera.make_current()


func _build_pedestal() -> void:
	var pedestal := MeshInstance3D.new()
	pedestal.name = "CreamStudioPedestal"
	var pedestal_mesh := BoxMesh.new()
	pedestal_mesh.size = Vector3(6.8, 0.25, 4.8)
	pedestal.mesh = pedestal_mesh
	pedestal.position = Vector3(0.0, -0.125, 0.0)

	var pedestal_material := StandardMaterial3D.new()
	pedestal_material.albedo_color = Color(0.94, 0.89, 0.82)
	pedestal_material.roughness = 0.92
	pedestal.material_override = pedestal_material
	add_child(pedestal)

	var grid_mesh := ImmediateMesh.new()
	var grid_instance := MeshInstance3D.new()
	grid_instance.name = "PedestalGrid"
	grid_instance.mesh = grid_mesh

	var line_material := StandardMaterial3D.new()
	line_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	line_material.albedo_color = Color(0.82, 0.76, 0.69)
	grid_instance.material_override = line_material

	grid_mesh.surface_begin(Mesh.PRIMITIVE_LINES)
	var half_x := 3.4
	var half_z := 2.4
	var step := 0.4
	var x := -half_x
	while x <= half_x + 0.001:
		grid_mesh.surface_add_vertex(Vector3(x, 0.002, -half_z))
		grid_mesh.surface_add_vertex(Vector3(x, 0.002, half_z))
		x += step
	var z := -half_z
	while z <= half_z + 0.001:
		grid_mesh.surface_add_vertex(Vector3(-half_x, 0.002, z))
		grid_mesh.surface_add_vertex(Vector3(half_x, 0.002, z))
		z += step
	grid_mesh.surface_end()
	add_child(grid_instance)


func _load_asset() -> void:
	if not ResourceLoader.exists(model_path):
		push_error("Police interceptor scene not found: " + model_path)
		return

	var packed_scene := load(model_path) as PackedScene
	if packed_scene == null:
		push_error("Police interceptor resource is not a PackedScene: " + model_path)
		return

	var vehicle := packed_scene.instantiate()
	vehicle.name = "VoxelPoliceCar"
	add_child(vehicle)


func _setup_particles() -> void:
	# Small blue and red embers sit beside the rear quarter / wing.
	_add_ember_emitter(Vector3(1.1, 0.75, -0.55), Color(0.15, 0.62, 1.0))
	_add_ember_emitter(Vector3(1.1, 0.75, 0.55), Color(1.0, 0.16, 0.16))


func _add_ember_emitter(position_value: Vector3, emission_color: Color) -> void:
	var particles := GPUParticles3D.new()
	particles.position = position_value
	particles.amount = 18
	particles.lifetime = 2.2

	var process_material := ParticleProcessMaterial.new()
	process_material.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process_material.emission_box_extents = Vector3(0.9, 0.35, 0.35)
	process_material.gravity = Vector3(0.0, 0.16, 0.0)
	process_material.initial_velocity_min = 0.05
	process_material.initial_velocity_max = 0.15
	process_material.scale_min = 0.025
	process_material.scale_max = 0.05
	particles.process_material = process_material

	var particle_mesh := BoxMesh.new()
	particle_mesh.size = Vector3.ONE
	var glow_material := StandardMaterial3D.new()
	glow_material.albedo_color = emission_color
	glow_material.emission_enabled = true
	glow_material.emission = emission_color
	glow_material.emission_energy_multiplier = 2.4
	particle_mesh.material = glow_material
	particles.draw_pass_1 = particle_mesh

	add_child(particles)
