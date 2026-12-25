extends CharacterBody3D

## Procedural, reusable Emerald Circuit Supercar.
## Geometry is generated from native Godot meshes: no external model files are required.

@export var drive_enabled: bool = false
@export var showroom_wheel_idle: bool = false
@export var effects_enabled: bool = true
@export_range(0, 3, 1) var effects_quality: int = 3
@export var prefer_imported_model: bool = false

const MAX_SPEED := 24.0
const REVERSE_SPEED := 7.0
const ACCELERATION := 12.0
const BRAKING := 25.0
const GRAVITY := 9.8
const IMPORTED_MODEL_PATH := "res://assets/vehicles/emerald_circuit_supercar/emerald_circuit_supercar_model.glb"

var _materials: Dictionary = {}
var _wheel_pivots: Array[Node3D] = []
var _speed := 0.0
var _steering := 0.0
var _wheel_spin := 0.0
var _idle_clock := 0.0
var _fx_root: Node3D
var _core_rotor: Node3D
var _core_light: OmniLight3D
var _orbit_rings: Array[Node3D] = []
var _energy_columns: Array[Node3D] = []
var _side_pulse_nodes: Array[MeshInstance3D] = []
var _hood_pulse_nodes: Array[MeshInstance3D] = []
var _ambient_sparks: Array[MeshInstance3D] = []
var _ambient_spark_origins: Array[Vector3] = []
var _exhaust_nodes: Array[MeshInstance3D] = []
var _boost_particles: Array[MeshInstance3D] = []
var _boost_particle_velocities: Array[Vector3] = []
var _boost_particle_lifetimes: Array[float] = []
var _boost_shockwave: MeshInstance3D
var _boost_light: OmniLight3D
var _fx_clock := 0.0
var _boost_time_left := 0.0
var _boost_charge_left := 0.0
var _boost_cooldown_left := 0.0


func _ready() -> void:
	_create_materials()
	_create_chassis_collision()
	_build_vehicle()
	_build_vehicle_fx()
	if drive_enabled:
		_configure_input()
	set_physics_process(drive_enabled)


func _process(delta: float) -> void:
	_update_vehicle_fx(delta)
	if showroom_wheel_idle and not drive_enabled:
		_idle_clock += delta
		_update_wheel_spin(0.10 * delta)


func _physics_process(delta: float) -> void:
	if not drive_enabled:
		return
	if Input.is_action_just_pressed("vehicle_boost"):
		activate_boost()
	var throttle := Input.get_axis("vehicle_reverse", "vehicle_accelerate")
	var steer_input := Input.get_axis("vehicle_steer_left", "vehicle_steer_right")
	var braking := Input.is_action_pressed("vehicle_brake")
	var target_speed := 0.0
	var response := 2.2
	if braking:
		response = BRAKING
	elif absf(throttle) > 0.02:
		var forward_limit := MAX_SPEED + (8.0 if _boost_time_left > 0.0 else 0.0)
		target_speed = forward_limit * throttle if throttle > 0.0 else REVERSE_SPEED * throttle
		response = ACCELERATION * (1.45 if _boost_time_left > 0.0 else 1.0)
	_speed = move_toward(_speed, target_speed, response * delta)
	_steering = move_toward(_steering, steer_input, 5.0 * delta)
	if absf(_speed) > 0.08:
		var speed_factor := clampf(absf(_speed) / MAX_SPEED, 0.0, 1.0)
		rotation.y += deg_to_rad(28.0) * _steering * speed_factor * signf(_speed) * delta * 2.0
	var forward := -global_transform.basis.z
	velocity.x = forward.x * _speed
	velocity.z = forward.z * _speed
	if is_on_floor():
		velocity.y = -0.08
	else:
		velocity.y -= GRAVITY * delta
	move_and_slide()
	_update_wheel_spin(-(_speed / 0.55) * delta)
	_steer_front_wheels()




func _build_vehicle_fx() -> void:
	if not effects_enabled:
		return
	_fx_root = Node3D.new()
	_fx_root.name = "VehicleEnergyEffects"
	add_child(_fx_root)

	# A layered rear power cassette: block-built core, rotating vanes and two
	# segmented orbital tracks. No screen-space post effects are required.
	_box(_fx_root, "PowerCassetteLowerArmour", Vector3(1.32, 0.13, 0.82), Vector3(0.0, 1.48, 1.86), "carbon")
	_box(_fx_root, "PowerCassetteAlloyCollar", Vector3(0.98, 0.07, 0.60), Vector3(0.0, 1.57, 1.86), "alloy")
	_box(_fx_root, "ReactorCoreHousing", Vector3(0.48, 0.31, 0.48), Vector3(0.0, 1.70, 1.86), "gunmetal")
	_box(_fx_root, "ReactorCoreCrystal", Vector3(0.28, 0.20, 0.31), Vector3(0.0, 1.72, 1.86), "mint")

	_core_rotor = Node3D.new()
	_core_rotor.name = "RotatingCoreVanes"
	_core_rotor.position = Vector3(0.0, 1.72, 1.86)
	_fx_root.add_child(_core_rotor)
	for vane_index in range(8):
		var vane_angle := TAU * float(vane_index) / 8.0
		var vane_position := Vector3(cos(vane_angle) * 0.39, 0.0, sin(vane_angle) * 0.39)
		_box(_core_rotor, "CoreRotorVane", Vector3(0.11, 0.045, 0.22), vane_position, "emerald", Vector3(0.0, -vane_angle, 0.0))

	_orbit_rings.append(_create_segmented_orbit("OuterPowerOrbit", 0.78, 16, "mint", false))
	_orbit_rings[0].position = Vector3(0.0, 1.64, 1.86)
	_orbit_rings.append(_create_segmented_orbit("VerticalPowerOrbit", 0.53, 16, "emerald", true))
	_orbit_rings[1].position = Vector3(0.0, 1.72, 1.86)
	_orbit_rings.append(_create_segmented_orbit("AngledPowerOrbit", 0.67, 20, "alloy", true))
	_orbit_rings[2].position = Vector3(0.0, 1.70, 1.86)
	_orbit_rings[2].rotation.x = deg_to_rad(54.0)
	_energy_columns.append(_create_energy_column("LeftEnergyColumn", Vector3(-0.68, 1.88, 1.86), 0.25, "mint"))
	_energy_columns.append(_create_energy_column("RightEnergyColumn", Vector3(0.68, 1.88, 1.86), 0.25, "emerald"))

	_core_light = OmniLight3D.new()
	_core_light.name = "PowerCoreGlow"
	_core_light.position = Vector3(0.0, 1.78, 1.86)
	_core_light.light_color = Color(0.08, 1.0, 0.58, 1.0)
	_core_light.light_energy = 0.8
	_core_light.omni_range = 5.5
	_fx_root.add_child(_core_light)

	# Twin turbine outlets are layered with a dark casing, an emissive throat,
	# a bright rim and block vanes so the rear reads as a mechanical power unit.
	for side in [-1.0, 1.0]:
		var nozzle_position := Vector3(side * 0.55, 1.37, 2.53)
		var nozzle := _cylinder(_fx_root, "ThrustNozzleCasing", 0.235, 0.28, nozzle_position, "carbon")
		nozzle.rotation.x = PI * 0.5
		var nozzle_inner := _cylinder(_fx_root, "ThrustNozzleInner", 0.155, 0.10, nozzle_position + Vector3(0.0, 0.0, 0.16), "emerald")
		nozzle_inner.rotation.x = PI * 0.5
		var nozzle_lip := _torus(_fx_root, "ThrustNozzleAlloyRim", 0.205, 0.026, nozzle_position + Vector3(0.0, 0.0, 0.18), "alloy")
		nozzle_lip.rotation.x = PI * 0.5
		for blade_index in range(6):
			var blade_angle := TAU * float(blade_index) / 6.0
			var blade_position := nozzle_position + Vector3(cos(blade_angle) * 0.095, sin(blade_angle) * 0.095, 0.225)
			_box(_fx_root, "TurbineOutletBlade", Vector3(0.045, 0.13, 0.045), blade_position, "mint", Vector3(0.0, 0.0, blade_angle))

	# Hood and roof pulses bring the energy network across the entire vehicle.
	for side in [-1.0, 1.0]:
		for pulse_index in range(4):
			var hood_pulse := _box(_fx_root, "HoodCircuitPulse", Vector3(0.055, 0.035, 0.15), Vector3(side * 0.48, 1.295, -2.10 + float(pulse_index) * 0.25), "mint")
			_hood_pulse_nodes.append(hood_pulse)

	# Travelling rectangular pulses break the long side conduits into animated
	# circuit segments rather than relying on one continuous glow strip.
	for side in [-1.0, 1.0]:
		for pulse_index in range(5):
			var pulse_position := Vector3(side * 1.275, 0.56, -0.68 + float(pulse_index) * 0.43)
			var pulse_node := _box(_fx_root, "SideCircuitPulse", Vector3(0.052, 0.055, 0.18), pulse_position, "mint")
			_side_pulse_nodes.append(pulse_node)

	# Small low-count cube sparks float around the cassette at idle.
	var spark_origins := [
		Vector3(-0.84, 1.34, 1.82), Vector3(0.84, 1.34, 1.82),
		Vector3(-0.72, 1.92, 2.02), Vector3(0.72, 1.92, 2.02),
		Vector3(-0.96, 1.58, 2.38), Vector3(0.96, 1.58, 2.38),
		Vector3(-0.42, 2.05, 1.58), Vector3(0.42, 2.05, 1.58)
	]
	for spark_index in range(spark_origins.size()):
		var spark := _box(_fx_root, "AmbientEnergySpark", Vector3(0.065, 0.065, 0.065), spark_origins[spark_index], "mint")
		_ambient_sparks.append(spark)
		_ambient_spark_origins.append(spark_origins[spark_index])
	if effects_quality >= 3:
		for spark_index in range(16):
			var angle := TAU * float(spark_index) / 16.0
			var spark_origin := Vector3(cos(angle) * 0.96, 1.56 + sin(angle * 2.0) * 0.22, 1.86 + sin(angle) * 0.58)
			var spark := _box(_fx_root, "HighDetailOrbitSpark", Vector3(0.055, 0.055, 0.055), spark_origin, "mint")
			_ambient_sparks.append(spark)
			_ambient_spark_origins.append(spark_origin)

	# Short segmented exhaust ribbons are only shown during a boost burst.
	for side in [-1.0, 1.0]:
		for segment_index in range(8):
			var taper := 1.0 - float(segment_index) * 0.075
			var segment_size := Vector3(0.30 * taper, 0.22 * taper, 0.38)
			var segment_position := Vector3(side * 0.55, 1.37, 2.86 + float(segment_index) * 0.34)
			var exhaust_material := "mint" if segment_index < 2 else "emerald"
			var exhaust_segment := _box(_fx_root, "SegmentedBoostExhaust", segment_size, segment_position, exhaust_material)
			exhaust_segment.visible = false
			_exhaust_nodes.append(exhaust_segment)

	# A single expanding ground ring and a compact spark burst keep the effect
	# readable and mobile-friendly without a heavy particle simulation.
	var shockwave_mesh := TorusMesh.new()
	shockwave_mesh.inner_radius = 1.12
	shockwave_mesh.outer_radius = 1.19
	shockwave_mesh.rings = 28
	shockwave_mesh.ring_segments = 8
	var shockwave_material := StandardMaterial3D.new()
	shockwave_material.albedo_color = Color(0.10, 1.0, 0.64, 0.42)
	shockwave_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	shockwave_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shockwave_material.emission_enabled = true
	shockwave_material.emission = Color(0.10, 1.0, 0.64, 1.0)
	shockwave_material.emission_energy_multiplier = 2.2
	shockwave_mesh.material = shockwave_material
	_boost_shockwave = MeshInstance3D.new()
	_boost_shockwave.name = "BoostGroundShockwave"
	_boost_shockwave.mesh = shockwave_mesh
	_boost_shockwave.position = Vector3(0.0, 0.20, 0.0)
	_boost_shockwave.visible = false
	_fx_root.add_child(_boost_shockwave)

	_boost_light = OmniLight3D.new()
	_boost_light.name = "BoostFlashLight"
	_boost_light.position = Vector3(0.0, 1.35, 1.95)
	_boost_light.light_color = Color(0.12, 1.0, 0.62, 1.0)
	_boost_light.light_energy = 0.0
	_boost_light.omni_range = 7.0
	_fx_root.add_child(_boost_light)

	var particle_count := 32 if effects_quality >= 3 else (18 if effects_quality == 2 else (10 if effects_quality == 1 else 0))
	for particle_index in range(particle_count):
		var particle_material := "mint" if particle_index % 3 == 0 else "emerald"
		var particle := _box(_fx_root, "BoostBurstCube", Vector3(0.12, 0.12, 0.12), Vector3.ZERO, particle_material)
		particle.visible = false
		_boost_particles.append(particle)
		_boost_particle_velocities.append(Vector3.ZERO)
		_boost_particle_lifetimes.append(0.0)

	# FX meshes are emissive and camera-facing; they do not need to cast
	# dozens of tiny moving shadows across the car and track.
	_disable_fx_shadows(_fx_root)


func _disable_fx_shadows(parent: Node) -> void:
	for child in parent.get_children():
		if child is GeometryInstance3D:
			child.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_disable_fx_shadows(child)


func _create_segmented_orbit(node_name: String, radius: float, segment_count: int, material_key: String, vertical_plane: bool) -> Node3D:
	var orbit := Node3D.new()
	orbit.name = node_name
	_fx_root.add_child(orbit)
	for segment_index in range(segment_count):
		var angle := TAU * float(segment_index) / float(segment_count)
		var segment_position := Vector3(cos(angle) * radius, sin(angle) * radius, 0.0) if vertical_plane else Vector3(cos(angle) * radius, 0.0, sin(angle) * radius)
		var segment_rotation := Vector3(0.0, 0.0, angle) if vertical_plane else Vector3(0.0, -angle, 0.0)
		_box(orbit, "OrbitSegment", Vector3(0.16, 0.045, 0.09), segment_position, material_key, segment_rotation)
	return orbit


func _create_energy_column(node_name: String, center: Vector3, radius: float, material_key: String) -> Node3D:
	var column := Node3D.new()
	column.name = node_name
	column.position = center
	_fx_root.add_child(column)
	# Six rising tiers of offset, tapered blocks create a taller animated helix.
	# Alternating emissive colours make the twist legible instead of reading as
	# one solid stack of cubes when viewed from the driving camera.
	for level in range(6):
		var tier_radius := radius * (1.0 - float(level) * 0.045)
		for segment_index in range(10):
			var angle := TAU * float(segment_index) / 10.0 + float(level) * 0.40
			var segment_position := Vector3(cos(angle) * tier_radius, (float(level) - 2.5) * 0.23, sin(angle) * tier_radius)
			var segment_material := material_key if (level + segment_index) % 2 == 0 else "emerald"
			var segment_size := Vector3(0.085, 0.17, 0.095)
			var segment := _box(column, "HelixEnergySegment", segment_size, segment_position, segment_material, Vector3(0.0, -angle, 0.0))
			segment.scale = Vector3(1.0, 0.92, 1.0)
	return column


func activate_boost() -> void:
	if _boost_cooldown_left > 0.0 or _boost_charge_left > 0.0 or _boost_time_left > 0.0:
		return
	# A short energy wind-up makes the burst feel deliberate instead of instant.
	_boost_charge_left = 0.34
	_boost_cooldown_left = 3.8


func _start_boost_burst() -> void:
	_boost_time_left = 1.15
	for particle_index in range(_boost_particles.size()):
		var angle := TAU * float(particle_index) / float(maxi(1, _boost_particles.size()))
		var side := -1.0 if particle_index % 2 == 0 else 1.0
		_boost_particles[particle_index].position = Vector3(side * 0.52 + cos(angle) * 0.12, 1.36 + sin(angle) * 0.15, 2.66)
		_boost_particles[particle_index].scale = Vector3.ONE
		_boost_particles[particle_index].visible = true
		_boost_particle_velocities[particle_index] = Vector3(cos(angle) * 1.65, sin(angle) * 1.9, 3.8 + float(particle_index % 3) * 0.55)
		_boost_particle_lifetimes[particle_index] = 0.58 + float(particle_index % 4) * 0.06


func set_effects_enabled(enabled: bool) -> void:
	effects_enabled = enabled
	if is_instance_valid(_fx_root):
		_fx_root.visible = enabled


func _update_vehicle_fx(delta: float) -> void:
	if not is_instance_valid(_fx_root):
		return
	_fx_clock += delta
	_boost_time_left = maxf(0.0, _boost_time_left - delta)
	_boost_cooldown_left = maxf(0.0, _boost_cooldown_left - delta)
	if _boost_charge_left > 0.0:
		_boost_charge_left = maxf(0.0, _boost_charge_left - delta)
		if _boost_charge_left == 0.0:
			_start_boost_burst()
	if not effects_enabled:
		_fx_root.visible = false
		_boost_light.light_energy = 0.0
		return
	_fx_root.visible = true

	var boost_intensity := clampf(_boost_time_left / 1.15, 0.0, 1.0)
	var charge_intensity := 1.0 - clampf(_boost_charge_left / 0.34, 0.0, 1.0)
	var energy_intensity := maxf(boost_intensity, charge_intensity * 0.82)
	var idle_pulse := 0.5 + 0.5 * sin(_fx_clock * 3.1)
	_core_rotor.rotation.y += delta * (0.7 + energy_intensity * 7.0)
	_orbit_rings[0].rotation.y += delta * (0.42 + energy_intensity * 4.2)
	_orbit_rings[1].rotation.z -= delta * (0.58 + energy_intensity * 5.0)
	_orbit_rings[2].rotation.y += delta * (0.28 + energy_intensity * 3.2)
	for column_index in range(_energy_columns.size()):
		var direction := 1.0 if column_index == 0 else -1.0
		var column := _energy_columns[column_index]
		column.rotation.y += delta * direction * (0.72 + energy_intensity * 4.8)
		column.scale.y = 0.92 + energy_intensity * (0.24 if _boost_charge_left > 0.0 else 0.42)
	_core_light.light_energy = 0.65 + idle_pulse * 0.75 + energy_intensity * 4.6
	_boost_light.light_energy = boost_intensity * 4.8 + charge_intensity * 1.1
	var emerald_material := _materials["emerald"] as StandardMaterial3D
	var mint_material := _materials["mint"] as StandardMaterial3D
	emerald_material.emission_energy_multiplier = 2.8 + energy_intensity * 2.2
	mint_material.emission_energy_multiplier = 3.6 + energy_intensity * 2.8

	for pulse_index in range(_side_pulse_nodes.size()):
		var pulse_phase := _fx_clock * 5.0 - float(pulse_index) * 0.82
		var pulse_value := 0.5 + 0.5 * sin(pulse_phase)
		_side_pulse_nodes[pulse_index].scale.y = 0.65 + pulse_value * (0.75 + energy_intensity * 0.55)
	for pulse_index in range(_hood_pulse_nodes.size()):
		var hood_phase := _fx_clock * 4.2 - float(pulse_index) * 0.9
		var hood_value := 0.5 + 0.5 * sin(hood_phase)
		_hood_pulse_nodes[pulse_index].scale.z = 0.65 + hood_value * 0.72

	for spark_index in range(_ambient_sparks.size()):
		var phase := _fx_clock * (1.35 + float(spark_index % 3) * 0.18) + float(spark_index) * 0.9
		var origin := _ambient_spark_origins[spark_index]
		_ambient_sparks[spark_index].position = origin + Vector3(sin(phase) * 0.12, cos(phase * 1.3) * 0.10, sin(phase * 0.7) * 0.11)
		var spark_scale := 0.65 + 0.45 * (0.5 + 0.5 * sin(phase * 2.0))
		_ambient_sparks[spark_index].scale = Vector3.ONE * spark_scale

	for exhaust_index in range(_exhaust_nodes.size()):
		var exhaust := _exhaust_nodes[exhaust_index]
		exhaust.visible = boost_intensity > 0.02
		if exhaust.visible:
			var exhaust_phase := _fx_clock * 18.0 - float(exhaust_index) * 0.8
			exhaust.scale.y = 0.72 + 0.55 * (0.5 + 0.5 * sin(exhaust_phase))
			exhaust.scale.z = 0.68 + boost_intensity * 0.8

	_boost_shockwave.visible = boost_intensity > 0.02
	if _boost_shockwave.visible:
		var shockwave_scale := 0.55 + (1.0 - boost_intensity) * 1.35
		_boost_shockwave.scale = Vector3(shockwave_scale, 1.0, shockwave_scale)

	for particle_index in range(_boost_particles.size()):
		var remaining := _boost_particle_lifetimes[particle_index]
		if remaining <= 0.0:
			_boost_particles[particle_index].visible = false
			continue
		_boost_particles[particle_index].position += _boost_particle_velocities[particle_index] * delta
		remaining = maxf(0.0, remaining - delta)
		_boost_particle_lifetimes[particle_index] = remaining
		_boost_particles[particle_index].scale = Vector3.ONE * (0.08 + remaining * 0.16)
		_boost_particles[particle_index].visible = remaining > 0.0


func _create_chassis_collision() -> void:
	var collider := CollisionShape3D.new()
	collider.name = "ChassisCollision"
	var shape := BoxShape3D.new()
	# Match the imported GLB bounds: X +/-1.57, Y -0.0075..2.2025, Z -3.08..2.81.
	shape.size = Vector3(3.14, 2.70, 6.15)
	collider.shape = shape
	collider.position = Vector3(0.0, 1.34, -0.006)
	add_child(collider)


func _create_materials() -> void:
	_materials["graphite"] = _make_material(Color(0.035, 0.046, 0.052), 0.72, 0.30)
	_materials["raised"] = _make_material(Color(0.075, 0.092, 0.099), 0.72, 0.27)
	_materials["gunmetal"] = _make_material(Color(0.16, 0.19, 0.20), 0.88, 0.24)
	_materials["alloy"] = _make_material(Color(0.43, 0.49, 0.51), 0.92, 0.22)
	_materials["carbon"] = _make_material(Color(0.018, 0.024, 0.028), 0.16, 0.82)
	_materials["rubber"] = _make_material(Color(0.012, 0.016, 0.018), 0.02, 0.91)
	_materials["glass"] = _make_material(Color(0.025, 0.105, 0.092), 0.38, 0.13)
	_materials["emerald"] = _make_material(Color(0.08, 0.86, 0.55), 0.18, 0.24, Color(0.04, 1.0, 0.55), 2.8)
	_materials["mint"] = _make_material(Color(0.43, 1.0, 0.80), 0.08, 0.18, Color(0.17, 1.0, 0.72), 3.6)
	_materials["gold"] = _make_material(Color(0.72, 0.48, 0.19), 0.86, 0.23)
	_materials["red"] = _make_material(Color(0.95, 0.12, 0.055), 0.12, 0.23, Color(1.0, 0.035, 0.015), 2.0)


func _make_material(color: Color, metallic: float, roughness: float, emission: Color = Color.BLACK, emission_power: float = 0.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.metallic = metallic
	material.roughness = roughness
	material.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	if emission_power > 0.0:
		material.emission_enabled = true
		material.emission = emission
		material.emission_energy_multiplier = emission_power
	return material


func _box(parent: Node3D, node_name: String, size: Vector3, position: Vector3, material_key: String, rotation_value: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = _materials[material_key]
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.position = position
	instance.rotation = rotation_value
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(instance)
	return instance


func _cylinder(parent: Node3D, node_name: String, radius: float, height: float, position: Vector3, material_key: String, axle_x: bool = false) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = 28
	mesh.rings = 2
	mesh.material = _materials[material_key]
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.position = position
	if axle_x:
		instance.rotation.z = PI * 0.5
	parent.add_child(instance)
	return instance


func _torus(parent: Node3D, node_name: String, radius: float, tube: float, position: Vector3, material_key: String, axle_x: bool = false) -> MeshInstance3D:
	var mesh := TorusMesh.new()
	mesh.inner_radius = maxf(0.01, radius - tube)
	mesh.outer_radius = radius + tube
	mesh.rings = 28
	mesh.ring_segments = 10
	mesh.material = _materials[material_key]
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.position = position
	if axle_x:
		instance.rotation.z = PI * 0.5
	parent.add_child(instance)
	return instance


func _build_vehicle() -> void:
	# The root scene statically instances the GLB so Godot tracks it as a
	# project dependency for Android exports. Runtime loading remains as a
	# fallback for scripts instanced outside the packaged asset scene.
	var imported_model := get_node_or_null("ImportedVoxelVehicle") as Node3D
	if imported_model == null and prefer_imported_model:
		imported_model = _load_imported_vehicle_model()
	if imported_model != null:
		if imported_model.get_parent() != self:
			imported_model.name = "ImportedVoxelVehicle"
			add_child(imported_model)
		_collect_wheel_pivots(imported_model)
		if _wheel_pivots.size() != 4:
			push_warning("Imported vehicle model should expose four named wheel pivots; found %d." % _wheel_pivots.size())
		return

	var visual := Node3D.new()
	visual.name = "VehicleVisuals"
	add_child(visual)

	# Low, broad lower hull and stepped graphite shell.
	_box(visual, "CarbonUndertray", Vector3(2.22, 0.24, 5.20), Vector3(0, 0.43, 0), "carbon")
	_box(visual, "MainGraphiteChassis", Vector3(2.34, 0.48, 5.16), Vector3(0, 0.72, 0), "graphite")
	_box(visual, "UpperShoulderShell", Vector3(2.28, 0.25, 4.50), Vector3(0, 0.99, 0.12), "raised")
	_box(visual, "FrontNose", Vector3(2.12, 0.25, 0.72), Vector3(0, 0.77, -2.38), "graphite")
	_box(visual, "FrontSplitter", Vector3(2.52, 0.10, 0.60), Vector3(0, 0.31, -2.62), "carbon")
	_box(visual, "SplitterAlloyEdge", Vector3(2.42, 0.035, 0.055), Vector3(0, 0.34, -2.86), "alloy")

	# Hood, raised armour panels and inset vents.
	_box(visual, "HoodMainPanel", Vector3(1.94, 0.15, 1.36), Vector3(0, 1.105, -1.72), "raised")
	_box(visual, "HoodCentralSpine", Vector3(0.42, 0.085, 1.20), Vector3(0, 1.21, -1.72), "gunmetal")
	_box(visual, "HoodCircuitChannel", Vector3(0.075, 0.025, 1.05), Vector3(0, 1.26, -1.72), "emerald")
	for side in [-1.0, 1.0]:
		_box(visual, "HoodSideArmour", Vector3(0.42, 0.075, 0.96), Vector3(side * 0.73, 1.20, -1.76), "graphite")
		_box(visual, "HoodVentBed", Vector3(0.28, 0.035, 0.46), Vector3(side * 0.73, 1.255, -1.70), "carbon")
		for vent in range(4):
			_box(visual, "HoodVentSlat", Vector3(0.20, 0.026, 0.055), Vector3(side * 0.73, 1.28, -1.88 + float(vent) * 0.12), "alloy")
		_box(visual, "FrontCircuitBranch", Vector3(0.045, 0.028, 0.56), Vector3(side * 0.91, 1.14, -2.08), "emerald")

	# Smoked cockpit, angular glass and raised roof module.
	_box(visual, "CockpitLowerFrame", Vector3(1.65, 0.22, 1.92), Vector3(0, 1.29, -0.34), "gunmetal")
	_box(visual, "SmokedCanopy", Vector3(1.48, 0.48, 1.68), Vector3(0, 1.56, -0.34), "glass", Vector3(deg_to_rad(-4.0), 0, 0))
	_box(visual, "CanopyRoofArmour", Vector3(1.31, 0.12, 0.92), Vector3(0, 1.84, -0.20), "graphite")
	_box(visual, "RoofEnergySpine", Vector3(0.23, 0.045, 0.78), Vector3(0, 1.925, -0.20), "emerald")
	for side in [-1.0, 1.0]:
		_box(visual, "CanopySideFrame", Vector3(0.095, 0.48, 1.52), Vector3(side * 0.79, 1.55, -0.30), "gunmetal")
		_box(visual, "DoorArmourPlate", Vector3(0.11, 0.35, 1.36), Vector3(side * 1.13, 0.98, 0.25), "raised")
		_box(visual, "DoorCircuitLine", Vector3(0.035, 0.05, 1.22), Vector3(side * 1.195, 1.01, 0.20), "emerald")
		_box(visual, "SideIntake", Vector3(0.05, 0.20, 0.64), Vector3(side * 1.20, 0.76, 1.03), "carbon")
		for vent in range(3):
			_box(visual, "SideIntakeFin", Vector3(0.045, 0.035, 0.14), Vector3(side * 1.235, 0.78 + float(vent) * 0.055, 0.84 + float(vent) * 0.17), "alloy")

	# Rear deck, layered power cassette and block-built aero wing.
	_box(visual, "RearDeckArmour", Vector3(2.06, 0.22, 1.22), Vector3(0, 1.02, 1.76), "graphite")
	_box(visual, "RearEnergyCassette", Vector3(1.48, 0.36, 0.72), Vector3(0, 1.31, 1.86), "gunmetal")
	for side in [-1.0, 1.0]:
		_box(visual, "CassetteSideGlow", Vector3(0.055, 0.22, 0.54), Vector3(side * 0.77, 1.32, 1.86), "emerald")
		for fin in range(5):
			_box(visual, "CassetteCoolingFin", Vector3(0.20, 0.045, 0.42), Vector3(side * (0.27 + float(fin % 2) * 0.14), 1.54, 1.86), "alloy")
	_box(visual, "RearWingMain", Vector3(2.50, 0.13, 0.34), Vector3(0, 1.91, 2.45), "raised")
	_box(visual, "RearWingEmeraldEdge", Vector3(2.40, 0.035, 0.045), Vector3(0, 1.985, 2.45), "emerald")
	for side in [-1.0, 1.0]:
		_box(visual, "RearWingSupport", Vector3(0.12, 0.48, 0.12), Vector3(side * 0.76, 1.68, 2.32), "alloy")
		_box(visual, "RearWingSupportGlow", Vector3(0.035, 0.34, 0.04), Vector3(side * 0.76, 1.69, 2.25), "emerald")
	_box(visual, "RearDiffuser", Vector3(2.18, 0.25, 0.34), Vector3(0, 0.48, 2.58), "carbon")
	for fin in range(7):
		_box(visual, "DiffuserFin", Vector3(0.045, 0.16, 0.32), Vector3(-0.88 + float(fin) * 0.293, 0.39, 2.60), "alloy")

	# Continuous pixel-like light bars, side energy traces and signature lamps.
	for side in [-1.0, 1.0]:
		_box(visual, "FrontHeadlamp", Vector3(0.64, 0.075, 0.07), Vector3(side * 0.70, 0.94, -2.76), "mint")
		_box(visual, "HeadlampHousing", Vector3(0.76, 0.14, 0.12), Vector3(side * 0.70, 0.94, -2.70), "gunmetal")
		_box(visual, "FrontCornerGlow", Vector3(0.07, 0.19, 0.08), Vector3(side * 1.12, 0.83, -2.63), "emerald")
		_box(visual, "SideSillAlloy", Vector3(0.09, 0.10, 2.75), Vector3(side * 1.20, 0.48, 0.15), "alloy")
		_box(visual, "SideSillEnergy", Vector3(0.045, 0.045, 2.14), Vector3(side * 1.255, 0.53, 0.17), "emerald")
		_box(visual, "RearSignal", Vector3(0.72, 0.08, 0.07), Vector3(side * 0.65, 0.96, 2.66), "red")
		for pixel in range(5):
			_box(visual, "PixelEnergyMark", Vector3(0.075, 0.055, 0.075), Vector3(side * (0.95 + float(pixel % 2) * 0.12), 1.18, -0.72 + float(pixel) * 0.19), "mint")

	# Wheel arches, four separate steer/spin pivots and block tread details.
	for side in [-1.0, 1.0]:
		for z in [-1.70, 1.70]:
			_box(visual, "WheelArchShoulder", Vector3(0.22, 0.22, 1.32), Vector3(side * 1.13, 1.17, z), "raised")
			_box(visual, "WheelArchHighlight", Vector3(0.055, 0.075, 1.10), Vector3(side * 1.245, 1.245, z), "gunmetal")
			_add_wheel(Vector3(side * 1.20, 0.57, z), "Front" if z < 0.0 else "Rear", "Left" if side < 0.0 else "Right")

	# A few inset service plates, fasteners and micro vents finish the surfaces.
	for side in [-1.0, 1.0]:
		for index in range(4):
			_box(visual, "LowerServicePlate", Vector3(0.20, 0.055, 0.30), Vector3(side * 0.91, 0.69, -0.45 + float(index) * 0.42), "gunmetal")
			_box(visual, "ServicePlateMark", Vector3(0.11, 0.025, 0.035), Vector3(side * 0.91, 0.725, -0.45 + float(index) * 0.42), "gold")




func _load_imported_vehicle_model() -> Node3D:
	if not FileAccess.file_exists(IMPORTED_MODEL_PATH):
		push_warning("Imported supercar GLB is missing; using procedural fallback.")
		return null
	var gltf_document := GLTFDocument.new()
	var gltf_state := GLTFState.new()
	var import_error := gltf_document.append_from_file(IMPORTED_MODEL_PATH, gltf_state)
	if import_error != OK:
		push_warning("Supercar GLB import failed: %s" % error_string(import_error))
		return null
	return gltf_document.generate_scene(gltf_state) as Node3D

func _collect_wheel_pivots(parent: Node) -> void:
	for child in parent.get_children():
		if child is Node3D and str(child.name).ends_with("WheelPivot"):
			_wheel_pivots.append(child as Node3D)
		_collect_wheel_pivots(child)


func _add_wheel(position_value: Vector3, axle_name: String, side_name: String) -> void:
	var pivot := Node3D.new()
	pivot.name = axle_name + side_name + "WheelPivot"
	pivot.position = position_value
	add_child(pivot)
	_wheel_pivots.append(pivot)

	var outboard_sign := -1.0 if side_name == "Left" else 1.0
	_cylinder(pivot, "CarbonRubberTire", 0.55, 0.48, Vector3.ZERO, "rubber", true)
	_cylinder(pivot, "AlloyOuterRim", 0.355, 0.085, Vector3.ZERO, "alloy", true)
	_torus(pivot, "EmeraldHubRing", 0.285, 0.026, Vector3(outboard_sign * 0.255, 0.0, 0.0), "emerald", true)
	_torus(pivot, "OuterMachinedRing", 0.39, 0.025, Vector3(outboard_sign * 0.252, 0.0, 0.0), "gunmetal", true)
	_cylinder(pivot, "HubCap", 0.19, 0.11, Vector3(outboard_sign * 0.29, 0.0, 0.0), "graphite", true)
	_cylinder(pivot, "HubCore", 0.095, 0.12, Vector3(outboard_sign * 0.35, 0.0, 0.0), "mint", true)
	for spoke in range(6):
		var angle := TAU * float(spoke) / 6.0
		_box(pivot, "RimSpoke", Vector3(0.075, 0.34, 0.075), Vector3(0.285, cos(angle) * 0.17, sin(angle) * 0.17), "gunmetal", Vector3(angle, 0.0, 0.0))
	for tread in range(18):
		var angle := TAU * float(tread) / 18.0
		_box(pivot, "TreadBlock", Vector3(0.50, 0.105, 0.115), Vector3(0.0, cos(angle) * 0.535, sin(angle) * 0.535), "rubber", Vector3(angle, 0.0, 0.0))


func _update_wheel_spin(amount: float) -> void:
	for pivot in _wheel_pivots:
		pivot.rotation.x += amount


func _steer_front_wheels() -> void:
	for pivot in _wheel_pivots:
		if pivot.name.begins_with("Front"):
			pivot.rotation.y = _steering * deg_to_rad(26.0)


func _configure_input() -> void:
	_add_key("vehicle_accelerate", KEY_W)
	_add_key("vehicle_accelerate", KEY_UP)
	_add_key("vehicle_reverse", KEY_S)
	_add_key("vehicle_reverse", KEY_DOWN)
	_add_key("vehicle_steer_left", KEY_A)
	_add_key("vehicle_steer_left", KEY_LEFT)
	_add_key("vehicle_steer_right", KEY_D)
	_add_key("vehicle_steer_right", KEY_RIGHT)
	_add_key("vehicle_brake", KEY_SPACE)
	_add_key("vehicle_boost", KEY_SHIFT)


func _add_key(action: StringName, key_code: Key) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	var event := InputEventKey.new()
	event.keycode = key_code
	if not InputMap.action_has_event(action, event):
		InputMap.action_add_event(action, event)
