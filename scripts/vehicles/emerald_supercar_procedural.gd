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

# V1 defaults remain unchanged. The independent Issue #6 V2 scene overrides
# these properties to load its own GLB and matching chassis collision bounds.
@export_file("*.glb") var imported_model_path: String = IMPORTED_MODEL_PATH
@export var chassis_collision_size := Vector3(3.58, 2.18, 6.15)
@export var chassis_collision_position := Vector3(0.0, 1.08, -0.02)

var _materials: Dictionary = {}
var _static_voxel_batches: Dictionary = {}
var _wheel_pivots: Array[Node3D] = []
var _wheel_rest_positions: Dictionary = {}
var _wheel_rest_rotations: Dictionary = {}
var _vehicle_visual_root: Node3D
var _visual_rest_rotation := Vector3.ZERO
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
	if is_instance_valid(_vehicle_visual_root):
		_visual_rest_rotation = _vehicle_visual_root.rotation
		_reparent_attached_visual_effects()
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
	var previous_speed := _speed
	_speed = move_toward(_speed, target_speed, response * delta)
	var longitudinal_acceleration := (_speed - previous_speed) / maxf(delta, 0.0001)
	_steering = move_toward(_steering, steer_input, 5.0 * delta)
	if absf(_speed) > 0.08:
		var speed_factor := clampf(absf(_speed) / MAX_SPEED, 0.0, 1.0)
		# Input axis is negative for left. Subtracting it turns the forward -Z
		# vector left (towards -X), rather than steering opposite to the input.
		rotation.y -= deg_to_rad(28.0) * _steering * speed_factor * signf(_speed) * delta * 2.0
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
	_update_cornering_dynamics(delta, longitudinal_acceleration)



func _build_vehicle_fx() -> void:
	if not effects_enabled:
		return
	_fx_root = Node3D.new()
	_fx_root.name = "VehicleEnergyEffects"
	if is_instance_valid(_vehicle_visual_root):
		_vehicle_visual_root.add_child(_fx_root)
	else:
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
	# Match the Blender-audited body bounds with a small clearance for suspension travel.
	shape.size = chassis_collision_size
	collider.shape = shape
	collider.position = chassis_collision_position
	add_child(collider)


func _create_materials() -> void:
	_materials["graphite"] = _make_material(Color(0.082, 0.096, 0.108), 0.74, 0.29)
	_materials["raised"] = _make_material(Color(0.145, 0.172, 0.166), 0.78, 0.26)
	_materials["gunmetal"] = _make_material(Color(0.285, 0.325, 0.305), 0.88, 0.24)
	_materials["alloy"] = _make_material(Color(0.57, 0.63, 0.59), 0.91, 0.22)
	_materials["carbon"] = _make_material(Color(0.018, 0.024, 0.028), 0.20, 0.80)
	_materials["rubber"] = _make_material(Color(0.012, 0.016, 0.018), 0.02, 0.91)
	_materials["glass"] = _make_material(Color(0.038, 0.105, 0.098), 0.48, 0.14)
	_materials["emerald"] = _make_material(Color(0.055, 0.70, 0.43), 0.18, 0.24, Color(0.025, 0.82, 0.43), 1.95)
	_materials["mint"] = _make_material(Color(0.24, 0.88, 0.60), 0.08, 0.19, Color(0.09, 0.80, 0.48), 2.10)
	_materials["gold"] = _make_material(Color(0.46, 0.51, 0.46), 0.86, 0.25)
	_materials["red"] = _make_material(Color(0.035, 0.48, 0.28), 0.12, 0.23, Color(0.08, 0.90, 0.48), 2.3)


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


func _body_box(parent: Node3D, _node_name: String, size: Vector3, position: Vector3, material_key: String, rotation_value: Vector3 = Vector3.ZERO) -> void:
	# Static body pixels share one unit cube and are grouped by material and
	# shadow tier. Each instance retains its own size, location and rotation.
	var casts_shadow := size.x * size.y * size.z >= 0.012
	var batch_key := material_key + ("|shadow" if casts_shadow else "|no_shadow")
	if not _static_voxel_batches.has(batch_key):
		_static_voxel_batches[batch_key] = []
	var basis := Basis.from_euler(rotation_value) * Basis.from_scale(size)
	var transform := Transform3D(basis, position)
	var transforms: Array = _static_voxel_batches[batch_key]
	transforms.append(transform)


func _flush_body_batches(parent: Node3D) -> void:
	var unit_box := BoxMesh.new()
	unit_box.size = Vector3.ONE
	for batch_key_variant in _static_voxel_batches.keys():
		var batch_key := str(batch_key_variant)
		var key_parts := batch_key.split("|")
		var material_key := key_parts[0]
		var casts_shadow := key_parts[1] == "shadow"
		var transforms: Array = _static_voxel_batches[batch_key]
		var multimesh := MultiMesh.new()
		multimesh.transform_format = MultiMesh.TRANSFORM_3D
		multimesh.mesh = unit_box
		# Godot does not derive useful culling bounds for arbitrarily transformed
		# MultiMesh instances. Cover the complete chassis, including wing, fenders
		# and splitter, so the body batches remain visible from all showcase views.
		multimesh.custom_aabb = AABB(Vector3(-2.0, 0.0, -3.25), Vector3(4.0, 2.3, 6.5))
		multimesh.instance_count = transforms.size()
		for index in range(transforms.size()):
			multimesh.set_instance_transform(index, transforms[index])
		var instance := MultiMeshInstance3D.new()
		instance.name = "VehicleVoxelBatch_" + material_key + ("_Shadow" if casts_shadow else "_NoShadow")
		instance.multimesh = multimesh
		instance.material_override = _materials[material_key]
		instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if casts_shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(instance)
	_static_voxel_batches.clear()


func _box(parent: Node3D, node_name: String, size: Vector3, position: Vector3, material_key: String, rotation_value: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = _materials[material_key]
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.position = position
	instance.rotation = rotation_value
	# Keep major armour panels and structural pieces in the shadow pass,
	# but skip tiny pixel/rim/vent details to keep the dense voxel shell
	# practical under mobile and software-rendered showcase pipelines.
	var voxel_detail_volume := size.x * size.y * size.z
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if voxel_detail_volume < 0.012 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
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
	# Front is -Z. The shell is composed as connected stepped voxel panels.
	var imported_model := get_node_or_null("ImportedVoxelVehicle") as Node3D
	if imported_model == null and prefer_imported_model:
		imported_model = _load_imported_vehicle_model()
		if imported_model == null:
			push_error("Blender-authored Emerald Circuit Supercar GLB could not be loaded.")
			return
	if imported_model != null:
		if imported_model.get_parent() != self:
			imported_model.name = "ImportedVoxelVehicle"
			add_child(imported_model)
		_vehicle_visual_root = imported_model
		_collect_wheel_pivots(imported_model)
		if _wheel_pivots.size() != 4:
			push_error("Imported Blender model must expose exactly four named wheel pivots; found %d." % _wheel_pivots.size())
		else:
			print("IMPORTED_EMERALD_GLB=OK; WHEEL_PIVOTS=4")
		return

	var visual := Node3D.new()
	visual.name = "VehicleVisuals"
	add_child(visual)
	_vehicle_visual_root = visual

	# Low carbon floor and broad central tub.
	_body_box(visual, "FullLengthCarbonUndertray", Vector3(2.55, 0.18, 5.55), Vector3(0.0, 0.36, -0.02), "carbon")
	_body_box(visual, "LowerGraphiteMonocoque", Vector3(2.84, 0.30, 5.25), Vector3(0.0, 0.60, 0.0), "graphite")
	_body_box(visual, "CentralArmourSpine", Vector3(1.76, 0.22, 4.58), Vector3(0.0, 0.84, 0.05), "raised")
	_body_box(visual, "CabinAndDeckShoulder", Vector3(2.10, 0.18, 3.72), Vector3(0.0, 1.02, 0.16), "graphite")

	# Three-tier front splitter and outer canards.
	_body_box(visual, "FrontCarbonSplitter", Vector3(2.78, 0.085, 0.48), Vector3(0.0, 0.30, -2.86), "carbon")
	_body_box(visual, "SplitterUpperBeam", Vector3(2.60, 0.11, 0.34), Vector3(0.0, 0.42, -2.72), "graphite")
	_body_box(visual, "SplitterAlloyKnifeEdge", Vector3(2.68, 0.035, 0.055), Vector3(0.0, 0.355, -3.02), "alloy")
	for side in [-1.0, 1.0]:
		_body_box(visual, "FrontSplitterWinglet", Vector3(0.38, 0.10, 0.42), Vector3(side * 1.14, 0.43, -2.73), "raised", Vector3(0.0, side * deg_to_rad(12.0), deg_to_rad(-8.0)))
		_body_box(visual, "FrontCanardLowerStep", Vector3(0.46, 0.07, 0.23), Vector3(side * 1.16, 0.54, -2.52), "carbon", Vector3(0.0, side * deg_to_rad(8.0), 0.0))

	# Pointed nose, recessed grille and a pixel-built front signature.
	_body_box(visual, "NoseLowerCentre", Vector3(1.78, 0.20, 0.70), Vector3(0.0, 0.68, -2.43), "graphite")
	_body_box(visual, "NoseUpperCrest", Vector3(1.90, 0.15, 0.60), Vector3(0.0, 0.88, -2.31), "raised")
	_body_box(visual, "NoseCentralArmourBridge", Vector3(0.48, 0.10, 0.54), Vector3(0.0, 0.99, -2.15), "gunmetal")
	_body_box(visual, "FrontGrilleRecess", Vector3(1.20, 0.24, 0.075), Vector3(0.0, 0.72, -2.91), "carbon")
	for slat_index in range(8):
		_body_box(visual, "FrontGrilleVoxelSlat", Vector3(1.08, 0.032, 0.045), Vector3(0.0, 0.64 + float(slat_index) * 0.028, -2.965), "alloy")
	_body_box(visual, "FrontCentreEmblemBed", Vector3(0.22, 0.14, 0.045), Vector3(0.0, 0.91, -2.96), "carbon")
	_body_box(visual, "FrontCentreEmeraldEmblem", Vector3(0.105, 0.075, 0.035), Vector3(0.0, 0.92, -2.992), "mint")
	_body_box(visual, "FrontLowerGrilleBeam", Vector3(2.34, 0.10, 0.10), Vector3(0.0, 0.54, -2.94), "carbon")
	_body_box(visual, "FrontLowerAlloyLip", Vector3(2.48, 0.045, 0.08), Vector3(0.0, 0.48, -3.00), "gunmetal")
	_body_box(visual, "FrontGrilleCentreSpine", Vector3(0.085, 0.23, 0.04), Vector3(0.0, 0.70, -3.015), "alloy")
	for side in [-1.0, 1.0]:
		_body_box(visual, "FrontBumperCornerArmour", Vector3(0.34, 0.25, 0.15), Vector3(side * 1.23, 0.73, -2.91), "raised", Vector3(0.0, side * deg_to_rad(6.0), 0.0))
		_body_box(visual, "FrontBumperCornerAlloyStep", Vector3(0.20, 0.055, 0.08), Vector3(side * 1.25, 0.57, -2.99), "alloy")
		for vent_index in range(5):
			_body_box(visual, "FrontCornerVerticalVent", Vector3(0.045, 0.12, 0.035), Vector3(side * (1.13 + float(vent_index) * 0.045), 0.72, -2.99), "gunmetal")
	for side in [-1.0, 1.0]:
		_body_box(visual, "FrontOuterIntakePocket", Vector3(0.30, 0.25, 0.07), Vector3(side * 1.16, 0.70, -2.90), "carbon")
		for intake_pixel in range(4):
			_body_box(visual, "FrontOuterIntakePixel", Vector3(0.055, 0.055, 0.035), Vector3(side * 1.16, 0.61 + float(intake_pixel) * 0.06, -2.95), "alloy")

	for side in [-1.0, 1.0]:
		_body_box(visual, "HeadlampCarbonPocket", Vector3(0.76, 0.16, 0.13), Vector3(side * 0.83, 0.91, -2.77), "carbon", Vector3(0.0, 0.0, side * deg_to_rad(-12.0)))
		_body_box(visual, "HeadlampAlloyBrow", Vector3(0.79, 0.055, 0.12), Vector3(side * 0.83, 1.015, -2.73), "gunmetal", Vector3(0.0, 0.0, side * deg_to_rad(-12.0)))
		for pixel_index in range(7):
			var pixel_x: float = side * (0.55 + float(pixel_index) * 0.09)
			_body_box(visual, "HeadlampEmeraldPixel", Vector3(0.075, 0.065, 0.055), Vector3(pixel_x, 0.92, -2.855), "mint")
		_body_box(visual, "OuterCornerMarker", Vector3(0.10, 0.20, 0.08), Vector3(side * 1.27, 0.78, -2.67), "emerald")
		_body_box(visual, "FrontFenderNoseStep", Vector3(0.36, 0.11, 0.70), Vector3(side * 1.12, 1.02, -2.20), "raised", Vector3(0.0, side * deg_to_rad(8.0), deg_to_rad(-10.0)))

	# Broad stepped hood with the paired V-shaped graphic from the reference.
	_body_box(visual, "HoodMainArmourPanel", Vector3(1.86, 0.13, 1.48), Vector3(0.0, 1.105, -1.66), "raised")
	_body_box(visual, "HoodCentreRaisedRib", Vector3(0.34, 0.095, 1.36), Vector3(0.0, 1.205, -1.66), "gunmetal")
	_body_box(visual, "HoodCentrePixelSpine", Vector3(0.075, 0.035, 1.18), Vector3(0.0, 1.265, -1.67), "emerald")
	for side in [-1.0, 1.0]:
		_body_box(visual, "HoodOuterShoulderPlate", Vector3(0.42, 0.095, 1.28), Vector3(side * 0.94, 1.12, -1.66), "graphite", Vector3(0.0, side * deg_to_rad(5.0), 0.0))
		for stripe_lane in range(2):
			for stripe_index in range(8):
				var progress := (float(stripe_index) + 0.5) / 8.0
				var stripe_x: float = side * lerpf(0.99 - float(stripe_lane) * 0.14, 0.24 - float(stripe_lane) * 0.11, progress)
				var stripe_z := lerpf(-1.24, -2.31, progress)
				var stripe_angle := atan2(-side * 0.75, -1.07)
				var stripe_position := Vector3(stripe_x, 1.205, stripe_z)
				_body_box(visual, "HoodChevronCarbonBacking", Vector3(0.22, 0.052, 0.24), stripe_position, "carbon", Vector3(0.0, stripe_angle, 0.0))
				_body_box(visual, "HoodChevronPixel", Vector3(0.14, 0.045, 0.18), stripe_position + Vector3(0.0, 0.035, 0.0), "mint", Vector3(0.0, stripe_angle, 0.0))
		_body_box(visual, "HoodVentRecess", Vector3(0.30, 0.035, 0.50), Vector3(side * 0.42, 1.19, -1.54), "carbon")
		for vent_index in range(5):
			_body_box(visual, "HoodVentRaisedSlat", Vector3(0.25, 0.032, 0.052), Vector3(side * 0.42, 1.225, -1.75 + float(vent_index) * 0.105), "alloy")
		_body_box(visual, "OuterHoodCircuitRail", Vector3(0.045, 0.035, 0.86), Vector3(side * 1.07, 1.095, -1.70), "emerald")

	# Sloped smoked canopy, framed side glazing and raised roof modules.
	_body_box(visual, "CockpitLowerCarbonFrame", Vector3(1.88, 0.19, 2.10), Vector3(0.0, 1.19, -0.25), "carbon")
	_body_box(visual, "WindshieldSmokedGlass", Vector3(1.74, 0.060, 0.98), Vector3(0.0, 1.355, -0.84), "glass", Vector3(deg_to_rad(-34.0), 0.0, 0.0))
	_body_box(visual, "RearScreenSmokedGlass", Vector3(1.66, 0.060, 0.84), Vector3(0.0, 1.355, 0.47), "glass", Vector3(deg_to_rad(27.0), 0.0, 0.0))
	_body_box(visual, "CanopyRoofShell", Vector3(1.68, 0.15, 0.92), Vector3(0.0, 1.575, -0.14), "graphite")
	_body_box(visual, "CanopyRoofArmourInsert", Vector3(1.44, 0.065, 0.70), Vector3(0.0, 1.685, -0.14), "raised")
	_body_box(visual, "RoofCentrePowerRail", Vector3(0.20, 0.030, 0.72), Vector3(0.0, 1.735, -0.14), "emerald")
	for side in [-1.0, 1.0]:
		_body_box(visual, "CanopySideGlass", Vector3(0.075, 0.25, 1.08), Vector3(side * 0.85, 1.385, -0.15), "glass", Vector3(deg_to_rad(-4.0), 0.0, 0.0))
		_body_box(visual, "CanopyFrontPillar", Vector3(0.11, 0.34, 0.14), Vector3(side * 0.81, 1.385, -0.81), "alloy", Vector3(0.0, 0.0, deg_to_rad(-20.0)))
		_body_box(visual, "CanopyRearPillar", Vector3(0.12, 0.36, 0.15), Vector3(side * 0.80, 1.385, 0.42), "alloy", Vector3(0.0, 0.0, deg_to_rad(18.0)))
		_body_box(visual, "RoofSideArmourRail", Vector3(0.14, 0.10, 0.94), Vector3(side * 0.82, 1.645, -0.14), "raised")
		_body_box(visual, "CanopyWindowLowerTrim", Vector3(0.065, 0.050, 1.04), Vector3(side * 0.91, 1.21, -0.14), "alloy")
		_body_box(visual, "RoofRearCornerModule", Vector3(0.26, 0.075, 0.25), Vector3(side * 0.49, 1.725, 0.36), "gunmetal")
	for roof_slat in range(11):
		_body_box(visual, "RoofRearCoolingStep", Vector3(1.16, 0.032, 0.075), Vector3(0.0, 1.705, 0.18 + float(roof_slat) * 0.095), "carbon")
		_body_box(visual, "RoofRearCoolingFin", Vector3(1.06, 0.032, 0.028), Vector3(0.0, 1.738, 0.18 + float(roof_slat) * 0.095), "alloy")

	# Door skins, recessed handles, pixel circuits and side intake banks.
	for side in [-1.0, 1.0]:
		_body_box(visual, "DoorLowerGraphiteShell", Vector3(0.13, 0.34, 1.35), Vector3(side * 1.245, 0.91, 0.05), "graphite")
		_body_box(visual, "DoorUpperShoulderPlate", Vector3(0.095, 0.17, 1.18), Vector3(side * 1.305, 1.12, 0.06), "raised")
		_body_box(visual, "DoorInsetArmourPanel", Vector3(0.045, 0.22, 0.80), Vector3(side * 1.315, 0.96, 0.13), "gunmetal")
		_body_box(visual, "DoorUpperMachinedRail", Vector3(0.035, 0.035, 1.05), Vector3(side * 1.37, 1.16, 0.10), "alloy")
		_body_box(visual, "DoorLowerMachinedRail", Vector3(0.035, 0.035, 1.16), Vector3(side * 1.37, 0.79, 0.10), "gunmetal")
		_body_box(visual, "DoorRearShoulderStep", Vector3(0.075, 0.22, 0.42), Vector3(side * 1.38, 1.08, 0.62), "raised")
		_body_box(visual, "DoorFrontShoulderStep", Vector3(0.075, 0.22, 0.42), Vector3(side * 1.38, 1.08, -0.49), "raised")
		for mark_index in range(5):
			_body_box(visual, "DoorLowerServicePixel", Vector3(0.045, 0.035, 0.055), Vector3(side * 1.405, 0.88, -0.32 + float(mark_index) * 0.20), "alloy")
		_body_box(visual, "DoorCircuitRecess", Vector3(0.032, 0.055, 1.02), Vector3(side * 1.345, 1.015, 0.08), "carbon")
		for pixel_index in range(9):
			_body_box(visual, "DoorGreenCircuitPixel", Vector3(0.04, 0.055, 0.095), Vector3(side * 1.365, 1.02, -0.42 + float(pixel_index) * 0.13), "emerald")
		_body_box(visual, "DoorHandle", Vector3(0.035, 0.045, 0.20), Vector3(side * 1.37, 1.14, -0.35), "alloy")
		_body_box(visual, "DoorFrontSeam", Vector3(0.025, 0.29, 0.035), Vector3(side * 1.38, 0.99, -0.62), "carbon")
		_body_box(visual, "DoorRearSeam", Vector3(0.025, 0.29, 0.035), Vector3(side * 1.38, 0.99, 0.77), "carbon")
		_body_box(visual, "SideIntakeCarbonPocket", Vector3(0.055, 0.23, 0.58), Vector3(side * 1.35, 0.78, 1.06), "carbon")
		for fin_index in range(4):
			_body_box(visual, "SideIntakeAlloyBlade", Vector3(0.06, 0.035, 0.42), Vector3(side * 1.385, 0.70 + float(fin_index) * 0.055, 1.06), "alloy")
		_body_box(visual, "SideMirrorMount", Vector3(0.18, 0.09, 0.18), Vector3(side * 0.94, 1.46, -0.91), "carbon")
		_body_box(visual, "SideMirrorHead", Vector3(0.22, 0.11, 0.27), Vector3(side * 1.06, 1.48, -0.93), "raised")

	# Full-length layered rocker panels with recessed emerald lighting.
	for side in [-1.0, 1.0]:
		_body_box(visual, "FullLengthSideSillCore", Vector3(0.17, 0.23, 2.95), Vector3(side * 1.30, 0.50, 0.12), "carbon")
		_body_box(visual, "SideSillOuterArmour", Vector3(0.15, 0.13, 2.70), Vector3(side * 1.37, 0.55, 0.12), "raised")
		_body_box(visual, "SideSillAlloyLowerLip", Vector3(0.10, 0.045, 2.78), Vector3(side * 1.40, 0.405, 0.12), "alloy")
		_body_box(visual, "SideSillEnergyRecess", Vector3(0.04, 0.055, 2.38), Vector3(side * 1.45, 0.575, 0.12), "carbon")
		for sill_pixel in range(14):
			_body_box(visual, "SideSillEmeraldPixel", Vector3(0.035, 0.055, 0.12), Vector3(side * 1.47, 0.58, -1.03 + float(sill_pixel) * 0.175), "mint")

	# Wide stepped fenders and segmented voxel eyebrows around all four wheels.
	for side in [-1.0, 1.0]:
		for wheel_z in [-1.72, 1.72]:
			_body_box(visual, "WheelArchInnerWell", Vector3(0.28, 0.82, 1.42), Vector3(side * 1.18, 0.88, wheel_z), "carbon")
			_body_box(visual, "FenderTopShoulder", Vector3(0.38, 0.16, 1.34), Vector3(side * 1.20, 1.28, wheel_z), "raised")
			_body_box(visual, "FenderOuterCrown", Vector3(0.18, 0.10, 1.18), Vector3(side * 1.39, 1.33, wheel_z), "gunmetal")
			for arch_index in range(9):
				var arch_angle := PI * float(arch_index) / 8.0
				var arch_y := 0.56 + sin(arch_angle) * 0.70
				var arch_z: float = float(wheel_z) + cos(arch_angle) * 0.70
				var arch_rotation := Vector3(arch_angle - PI * 0.5, 0.0, 0.0)
				_body_box(visual, "SteppedFenderArchSegment", Vector3(0.22, 0.15, 0.30), Vector3(side * 1.405, arch_y, arch_z), "raised", arch_rotation)
				_body_box(visual, "FenderArchAlloyPixel", Vector3(0.055, 0.055, 0.19), Vector3(side * 1.525, arch_y + 0.035, arch_z), "alloy", arch_rotation)
			_body_box(visual, "FenderFrontAeroStep", Vector3(0.31, 0.17, 0.48), Vector3(side * 1.29, 1.02, wheel_z - 0.61), "graphite", Vector3(0.0, side * deg_to_rad(8.0), deg_to_rad(-8.0)))
			_body_box(visual, "FenderRearAeroStep", Vector3(0.31, 0.17, 0.48), Vector3(side * 1.29, 1.02, wheel_z + 0.61), "graphite", Vector3(0.0, side * deg_to_rad(-8.0), deg_to_rad(8.0)))
			_add_wheel(Vector3(side * 1.28, 0.56, wheel_z), "Front" if wheel_z < 0.0 else "Rear", "Left" if side < 0.0 else "Right")

	# The broad fenders use stacked crowns, vented shoulders and machined edge pixels.
	for side in [-1.0, 1.0]:
		_body_box(visual, "FrontFenderUpperCrown", Vector3(0.34, 0.13, 1.16), Vector3(side * 1.31, 1.31, -1.78), "raised", Vector3(0.0, side * deg_to_rad(4.0), 0.0))
		_body_box(visual, "FrontFenderOuterAlloyRail", Vector3(0.055, 0.065, 0.96), Vector3(side * 1.52, 1.34, -1.78), "gunmetal")
		for vent_index in range(5):
			_body_box(visual, "FrontFenderCoolingPixel", Vector3(0.06, 0.035, 0.10), Vector3(side * 1.45, 1.40, -2.17 + float(vent_index) * 0.17), "alloy")
		_body_box(visual, "RearQuarterCrownPlate", Vector3(0.34, 0.14, 1.08), Vector3(side * 1.31, 1.25, 1.72), "raised", Vector3(0.0, side * deg_to_rad(-4.0), 0.0))
		_body_box(visual, "RearQuarterInsetPanel", Vector3(0.05, 0.20, 0.80), Vector3(side * 1.43, 0.98, 1.72), "gunmetal")
		for vent_index in range(5):
			_body_box(visual, "RearQuarterCoolingPixel", Vector3(0.035, 0.035, 0.12), Vector3(side * 1.47, 1.07 + float(vent_index) * 0.045, 1.55), "alloy")
		for fastener_index in range(4):
			_body_box(visual, "WheelArchFastener", Vector3(0.035, 0.035, 0.035), Vector3(side * 1.55, 1.30, -2.03 + float(fastener_index) * 0.18), "alloy")

	# Rear deck, pixel tail bar, deep diffuser and twin low exhausts.
	_body_box(visual, "RearDeckCarbonRecess", Vector3(1.84, 0.14, 1.12), Vector3(0.0, 1.12, 1.73), "carbon")
	_body_box(visual, "RearDeckArmourPlate", Vector3(2.18, 0.16, 0.98), Vector3(0.0, 1.20, 1.78), "raised")
	_body_box(visual, "RearPowerCassetteHousing", Vector3(1.24, 0.22, 0.56), Vector3(0.0, 1.31, 1.92), "gunmetal")
	for vent_index in range(9):
		_body_box(visual, "RearDeckCoolingSlat", Vector3(1.48, 0.032, 0.060), Vector3(0.0, 1.315, 1.35 + float(vent_index) * 0.085), "alloy")
	for side in [-1.0, 1.0]:
		_body_box(visual, "RearCassetteSideGlowBed", Vector3(0.06, 0.18, 0.52), Vector3(side * 0.70, 1.28, 1.92), "carbon")
		_body_box(visual, "RearCassetteEmeraldInlay", Vector3(0.045, 0.14, 0.42), Vector3(side * 0.745, 1.29, 1.92), "emerald")
		_body_box(visual, "RearHaunchOuterArmour", Vector3(0.34, 0.16, 0.86), Vector3(side * 1.18, 1.17, 1.85), "graphite", Vector3(0.0, side * deg_to_rad(5.0), 0.0))

	_body_box(visual, "RearBumperLowerBeam", Vector3(2.50, 0.22, 0.22), Vector3(0.0, 0.74, 2.62), "graphite")
	_body_box(visual, "RearTailLightHousing", Vector3(2.34, 0.24, 0.09), Vector3(0.0, 1.02, 2.60), "carbon")
	for pixel_index in range(19):
		var pixel_x := -1.09 + float(pixel_index) * 0.121
		_body_box(visual, "TailLightUpperEmeraldPixel", Vector3(0.095, 0.055, 0.045), Vector3(pixel_x, 1.085, 2.665), "mint")
		_body_box(visual, "TailLightLowerEmeraldPixel", Vector3(0.095, 0.055, 0.045), Vector3(pixel_x, 0.955, 2.665), "emerald")
	_body_box(visual, "RearCentreBadgePocket", Vector3(0.24, 0.16, 0.06), Vector3(0.0, 1.02, 2.70), "carbon")
	_body_box(visual, "RearCentreGreenBadge", Vector3(0.105, 0.09, 0.035), Vector3(0.0, 1.03, 2.74), "mint")

	_body_box(visual, "RearCarbonDiffuser", Vector3(2.38, 0.25, 0.42), Vector3(0.0, 0.45, 2.66), "carbon")
	_body_box(visual, "DiffuserAlloyTrailingEdge", Vector3(2.46, 0.045, 0.10), Vector3(0.0, 0.32, 2.84), "alloy")
	for fin_index in range(9):
		_body_box(visual, "RearDiffuserVerticalStrake", Vector3(0.055, 0.19, 0.38), Vector3(-1.02 + float(fin_index) * 0.255, 0.39, 2.69), "gunmetal")
	for side in [-1.0, 1.0]:
		_cylinder(visual, "RearExhaustCarbonCasing", 0.20, 0.12, Vector3(side * 0.58, 0.57, 2.73), "carbon")
		_cylinder(visual, "RearExhaustAlloyLip", 0.155, 0.045, Vector3(side * 0.58, 0.57, 2.80), "alloy")
		_cylinder(visual, "RearExhaustEmeraldCore", 0.105, 0.05, Vector3(side * 0.58, 0.57, 2.83), "mint")

	# Tall, wide aero blade with stepped supports and end plates.
	_body_box(visual, "RearWingCentralBeam", Vector3(2.64, 0.16, 0.34), Vector3(0.0, 1.91, 2.46), "raised")
	_body_box(visual, "RearWingUpperBlade", Vector3(2.72, 0.075, 0.23), Vector3(0.0, 2.035, 2.45), "graphite")
	_body_box(visual, "RearWingEmeraldTrailingPixels", Vector3(2.42, 0.035, 0.045), Vector3(0.0, 2.08, 2.56), "emerald")
	for side in [-1.0, 1.0]:
		_body_box(visual, "RearWingVerticalEndplate", Vector3(0.12, 0.30, 0.42), Vector3(side * 1.30, 1.91, 2.45), "carbon")
		_body_box(visual, "RearWingSupportFoot", Vector3(0.24, 0.10, 0.22), Vector3(side * 0.76, 1.55, 2.28), "gunmetal")
		_body_box(visual, "RearWingSteppedSupport", Vector3(0.12, 0.42, 0.14), Vector3(side * 0.76, 1.73, 2.38), "alloy")
		_body_box(visual, "RearWingSupportEmeraldInlay", Vector3(0.035, 0.30, 0.04), Vector3(side * 0.83, 1.74, 2.34), "emerald")

	# Small connected service plates and fasteners finish the lower body.
	for side in [-1.0, 1.0]:
		for panel_index in range(5):
			var panel_z := -0.88 + float(panel_index) * 0.47
			_body_box(visual, "LowerChassisServicePanel", Vector3(0.08, 0.10, 0.28), Vector3(side * 1.16, 0.73, panel_z), "gunmetal")
			_body_box(visual, "ServicePanelFastener", Vector3(0.035, 0.035, 0.035), Vector3(side * 1.21, 0.80, panel_z), "alloy")

	# Sculpted front shoulder transitions: overlapping armour steps create a
	# tapered bridge from the nose into the wide front wheel arches.
	for side in [-1.0, 1.0]:
		_body_box(visual, "FrontShoulderInnerRiser", Vector3(0.30, 0.105, 0.92), Vector3(side * 1.10, 1.16, -1.82), "raised", Vector3(0.0, side * deg_to_rad(5.0), 0.0))
		_body_box(visual, "FrontShoulderOuterShell", Vector3(0.32, 0.13, 1.12), Vector3(side * 1.39, 1.17, -1.80), "graphite", Vector3(0.0, side * deg_to_rad(7.0), deg_to_rad(-2.0)))
		_body_box(visual, "FrontShoulderLowerStep", Vector3(0.22, 0.085, 0.96), Vector3(side * 1.51, 1.055, -1.80), "gunmetal", Vector3(0.0, side * deg_to_rad(7.0), 0.0))
		_body_box(visual, "FrontShoulderTopAlloyRail", Vector3(0.055, 0.040, 0.92), Vector3(side * 1.48, 1.255, -1.82), "alloy", Vector3(0.0, side * deg_to_rad(7.0), 0.0))
		for segment_index in range(7):
			var progress := float(segment_index) / 6.0
			var shoulder_x: float = side * lerpf(1.43, 1.03, progress)
			var shoulder_z := lerpf(-2.22, -1.43, progress)
			var shoulder_y := 1.20 + 0.025 * sin(progress * PI)
			_body_box(visual, "FrontShoulderChevronBacking", Vector3(0.29, 0.060, 0.19), Vector3(shoulder_x, shoulder_y, shoulder_z), "carbon", Vector3(0.0, -side * deg_to_rad(24.0), 0.0))
			_body_box(visual, "FrontShoulderChevronMachinedPixel", Vector3(0.19, 0.038, 0.085), Vector3(shoulder_x, shoulder_y + 0.038, shoulder_z), "gunmetal", Vector3(0.0, -side * deg_to_rad(24.0), 0.0))

		# Additional hood-edge facets deepen the V graphic without adding a
		# continuous neon strip over the graphite bodywork.
		_body_box(visual, "HoodOuterShoulderCarbonBevel", Vector3(0.11, 0.065, 1.20), Vector3(side * 1.055, 1.17, -1.69), "carbon", Vector3(0.0, side * deg_to_rad(4.0), 0.0))
		_body_box(visual, "HoodOuterShoulderMachinedEdge", Vector3(0.045, 0.035, 1.08), Vector3(side * 1.105, 1.205, -1.70), "alloy", Vector3(0.0, side * deg_to_rad(4.0), 0.0))

	# Muscular rear-quarter haunches: broad stacked plates sit above the rear
	# arches and taper into the tail-light housing and rear bumper corners.
	for side in [-1.0, 1.0]:
		_body_box(visual, "RearHaunchLowerCarbonFlare", Vector3(0.35, 0.23, 1.48), Vector3(side * 1.34, 1.00, 1.70), "carbon", Vector3(0.0, side * deg_to_rad(-3.0), 0.0))
		_body_box(visual, "RearHaunchMainArmour", Vector3(0.34, 0.17, 1.36), Vector3(side * 1.42, 1.205, 1.67), "raised", Vector3(0.0, side * deg_to_rad(-4.0), 0.0))
		_body_box(visual, "RearHaunchUpperCrown", Vector3(0.30, 0.10, 1.17), Vector3(side * 1.39, 1.345, 1.63), "gunmetal", Vector3(0.0, side * deg_to_rad(-4.0), 0.0))
		_body_box(visual, "RearHaunchOuterBlade", Vector3(0.075, 0.18, 1.22), Vector3(side * 1.61, 1.17, 1.68), "graphite", Vector3(0.0, side * deg_to_rad(-4.0), 0.0))
		_body_box(visual, "RearHaunchAlloyShoulderRail", Vector3(0.045, 0.045, 1.02), Vector3(side * 1.62, 1.305, 1.61), "alloy", Vector3(0.0, side * deg_to_rad(-4.0), 0.0))
		for segment_index in range(6):
			var progress := float(segment_index) / 5.0
			var haunch_x: float = side * lerpf(1.56, 1.18, progress)
			var haunch_z := lerpf(1.35, 2.20, progress)
			var haunch_y := 1.285 + 0.035 * sin(progress * PI)
			_body_box(visual, "RearHaunchTaperedStep", Vector3(0.26, 0.105, 0.22), Vector3(haunch_x, haunch_y, haunch_z), "raised", Vector3(0.0, side * deg_to_rad(21.0), 0.0))
			_body_box(visual, "RearHaunchTaperedAlloyPixel", Vector3(0.16, 0.035, 0.075), Vector3(haunch_x + side * 0.025, haunch_y + 0.060, haunch_z), "alloy", Vector3(0.0, side * deg_to_rad(21.0), 0.0))
		_body_box(visual, "RearTailCornerArmour", Vector3(0.48, 0.24, 0.22), Vector3(side * 1.12, 0.91, 2.58), "graphite", Vector3(0.0, side * deg_to_rad(5.0), 0.0))
		_body_box(visual, "RearTailCornerAlloyCap", Vector3(0.32, 0.07, 0.12), Vector3(side * 1.18, 1.06, 2.66), "gunmetal", Vector3(0.0, side * deg_to_rad(5.0), 0.0))
		_body_box(visual, "RearQuarterEnergyInset", Vector3(0.045, 0.065, 0.62), Vector3(side * 1.635, 1.10, 1.91), "emerald")

	# A layered upper tail brow gives the rear lamp bar a defined overhang.
	_body_box(visual, "RearTailLampUpperCarbonBrow", Vector3(2.40, 0.10, 0.14), Vector3(0.0, 1.185, 2.62), "carbon")
	_body_box(visual, "RearTailLampUpperAlloyEdge", Vector3(2.18, 0.035, 0.055), Vector3(0.0, 1.245, 2.64), "gunmetal")

	_flush_body_batches(visual)



func _load_imported_vehicle_model() -> Node3D:
	var model_path := imported_model_path if not imported_model_path.is_empty() else IMPORTED_MODEL_PATH
	if not FileAccess.file_exists(model_path):
		push_warning("Imported supercar GLB is missing; using procedural fallback: " + model_path)
		return null
	var gltf_document := GLTFDocument.new()
	var gltf_state := GLTFState.new()
	var import_error := gltf_document.append_from_file(model_path, gltf_state)
	if import_error != OK:
		push_warning("Supercar GLB import failed: %s (%s)" % [model_path, error_string(import_error)])
		return null
	return gltf_document.generate_scene(gltf_state) as Node3D

func _collect_wheel_pivots(parent: Node) -> void:
	for child in parent.get_children():
		if child is Node3D and str(child.name).ends_with("WheelPivot"):
			_register_wheel_pivot(child as Node3D)
		_collect_wheel_pivots(child)


func _register_wheel_pivot(pivot: Node3D) -> void:
	if _wheel_pivots.has(pivot):
		return
	_wheel_pivots.append(pivot)
	var instance_id := pivot.get_instance_id()
	_wheel_rest_positions[instance_id] = pivot.position
	_wheel_rest_rotations[instance_id] = pivot.rotation


func _reparent_attached_visual_effects() -> void:
	if not is_instance_valid(_vehicle_visual_root):
		return
	var attached_effects := get_node_or_null("EmeraldReactorVFX") as Node3D
	if attached_effects == null or attached_effects.get_parent() != self:
		return
	var original_transform := attached_effects.global_transform
	remove_child(attached_effects)
	_vehicle_visual_root.add_child(attached_effects)
	attached_effects.global_transform = original_transform


func _add_wheel(position_value: Vector3, axle_name: String, side_name: String) -> void:
	var pivot := Node3D.new()
	pivot.name = axle_name + side_name + "WheelPivot"
	pivot.position = position_value
	var wheel_parent: Node3D = _vehicle_visual_root if is_instance_valid(_vehicle_visual_root) else self
	wheel_parent.add_child(pivot)
	_register_wheel_pivot(pivot)

	var outboard_sign := -1.0 if side_name == "Left" else 1.0
	_cylinder(pivot, "WideLowProfileTyre", 0.565, 0.52, Vector3.ZERO, "rubber", true)
	_cylinder(pivot, "InnerWheelBarrel", 0.395, 0.44, Vector3.ZERO, "carbon", true)
	_cylinder(pivot, "MachinedAlloyRim", 0.355, 0.10, Vector3(outboard_sign * 0.19, 0.0, 0.0), "alloy", true)
	_torus(pivot, "OuterRimMachinedLip", 0.365, 0.024, Vector3(outboard_sign * 0.245, 0.0, 0.0), "gunmetal", true)
	_torus(pivot, "EmeraldWheelEnergyRing", 0.292, 0.022, Vector3(outboard_sign * 0.255, 0.0, 0.0), "emerald", true)
	_cylinder(pivot, "GraphiteHubCap", 0.205, 0.11, Vector3(outboard_sign * 0.265, 0.0, 0.0), "graphite", true)
	_cylinder(pivot, "MintHubCore", 0.092, 0.12, Vector3(outboard_sign * 0.335, 0.0, 0.0), "mint", true)

	for spoke_index in range(8):
		var angle := TAU * float(spoke_index) / 8.0
		var spoke_position := Vector3(outboard_sign * 0.285, cos(angle) * 0.19, sin(angle) * 0.19)
		_box(pivot, "SteppedAlloyWheelSpoke", Vector3(0.065, 0.31, 0.07), spoke_position, "gunmetal", Vector3(angle, 0.0, 0.0))
		var spoke_inlay := spoke_position + Vector3(outboard_sign * 0.04, 0.0, 0.0)
		_box(pivot, "SpokeEmeraldInlay", Vector3(0.024, 0.19, 0.035), spoke_inlay, "emerald", Vector3(angle, 0.0, 0.0))

	for rim_pixel in range(16):
		var angle := TAU * float(rim_pixel) / 16.0
		var pixel_position := Vector3(outboard_sign * 0.305, cos(angle) * 0.318, sin(angle) * 0.318)
		_box(pivot, "SegmentedRimPixel", Vector3(0.045, 0.065, 0.105), pixel_position, "emerald", Vector3(angle, 0.0, 0.0))

	for tread_index in range(16):
		var angle := TAU * float(tread_index) / 16.0
		var tread_position := Vector3(0.0, cos(angle) * 0.556, sin(angle) * 0.556)
		_box(pivot, "VoxelTyreTreadBlock", Vector3(0.47, 0.085, 0.12), tread_position, "rubber", Vector3(angle, 0.0, 0.0))

func _update_wheel_spin(amount: float) -> void:
	for pivot in _wheel_pivots:
		pivot.rotation.x += amount


func _steer_front_wheels() -> void:
	for pivot in _wheel_pivots:
		if not pivot.name.begins_with("Front"):
			continue
		var inside_turn := (_steering < 0.0 and pivot.name.contains("Left")) or (_steering > 0.0 and pivot.name.contains("Right"))
		var steering_angle := deg_to_rad(27.0 if inside_turn else 22.0)
		var instance_id := pivot.get_instance_id()
		var rest_rotation: Vector3 = _wheel_rest_rotations.get(instance_id, pivot.rotation)
		# The inner front tyre turns a little farther than the outer tyre.
		pivot.rotation.y = rest_rotation.y - _steering * steering_angle


func _update_cornering_dynamics(delta: float, longitudinal_acceleration: float) -> void:
	if not is_instance_valid(_vehicle_visual_root):
		return
	var speed_factor := clampf(absf(_speed) / MAX_SPEED, 0.0, 1.0)
	var lateral_load := clampf(_steering * speed_factor, -1.0, 1.0)
	var target_roll := deg_to_rad(4.0) * lateral_load
	var target_pitch := deg_to_rad(1.8) * clampf(longitudinal_acceleration / BRAKING, -1.0, 1.0)
	var response := 1.0 - exp(-10.0 * delta)
	# Smooth from the current pose toward the target. Starting each frame at
	# the rest rotation applies only one fraction of the lean and never converges.
	_vehicle_visual_root.rotation.z = lerpf(_vehicle_visual_root.rotation.z, _visual_rest_rotation.z + target_roll, response)
	_vehicle_visual_root.rotation.x = lerpf(_vehicle_visual_root.rotation.x, _visual_rest_rotation.x + target_pitch, response)

	for pivot in _wheel_pivots:
		var instance_id := pivot.get_instance_id()
		var rest_position: Vector3 = _wheel_rest_positions.get(instance_id, pivot.position)
		var side_sign := -1.0 if pivot.name.contains("Left") else 1.0
		# During a left turn the right pair is outside; during a right turn
		# the left pair is outside. The outside suspension compresses upward
		# into the arch while the inside wheel extends slightly.
		var wheel_load := lateral_load * -side_sign
		var travel := wheel_load * (0.105 if wheel_load >= 0.0 else 0.060)
		var target_position := rest_position
		target_position.y += travel
		var current_position := pivot.position
		current_position.y = lerpf(current_position.y, target_position.y, response)
		pivot.position = current_position


func get_drive_test_snapshot() -> Dictionary:
	var wheel_states: Array[Dictionary] = []
	for pivot in _wheel_pivots:
		var instance_id := pivot.get_instance_id()
		var rest_position: Vector3 = _wheel_rest_positions.get(instance_id, pivot.position)
		var rest_rotation: Vector3 = _wheel_rest_rotations.get(instance_id, pivot.rotation)
		wheel_states.append({
			"name": str(pivot.name),
			"side": "Left" if pivot.name.contains("Left") else "Right",
			"axle": "Front" if pivot.name.begins_with("Front") else "Rear",
			"position_y": pivot.position.y,
			"position_y_delta": pivot.position.y - rest_position.y,
			"steer_degrees": rad_to_deg(pivot.rotation.y - rest_rotation.y),
			"spin_radians": pivot.rotation.x,
		})
	return {
		"speed": _speed,
		"steering": _steering,
		"yaw_degrees": rad_to_deg(rotation.y),
		"body_roll_degrees": rad_to_deg(_vehicle_visual_root.rotation.z - _visual_rest_rotation.z) if is_instance_valid(_vehicle_visual_root) else 0.0,
		"body_pitch_degrees": rad_to_deg(_vehicle_visual_root.rotation.x - _visual_rest_rotation.x) if is_instance_valid(_vehicle_visual_root) else 0.0,
		"wheels": wheel_states,
	}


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
