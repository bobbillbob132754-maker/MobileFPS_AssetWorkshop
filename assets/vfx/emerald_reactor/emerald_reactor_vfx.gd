extends Node3D

## Reusable, voxel-styled emerald reactor and boost effect.
## When instanced beneath the supercar, this controller reads the vehicle's
## existing boost timers and owns only the visual presentation. As a standalone
## showcase asset it can run an automatic demo and accept Space as a trigger.

@export_range(0, 3, 1) var effects_quality: int = 3
@export var effects_enabled: bool = true
@export var auto_demo: bool = true

const CHARGE_DURATION := 0.34
const BOOST_DURATION := 1.15
const COOLDOWN_DURATION := 3.8
const PLUME_SEGMENTS := 16
const INNER_PLUME_SEGMENTS := 10
const PLUME_LENGTH := 2.45

var _vehicle: Node
var _time := 0.0
var _local_charge_left := 0.0
var _local_boost_left := 0.0
var _local_cooldown_left := 0.0
var _local_demo_delay := 1.0
var _space_was_down := false

var _core_root: Node3D
var _core_rotor: Node3D
var _core_crystal: MeshInstance3D
var _core_light: OmniLight3D
var _boost_light: OmniLight3D
var _rings: Array[Node3D] = []
var _nozzle_rings: Array[Node3D] = []
var _ambient_motes: MultiMeshInstance3D
var _ambient_origins: PackedVector3Array = PackedVector3Array()
var _plume_outer: MultiMeshInstance3D
var _plume_inner: MultiMeshInstance3D
var _plume_swirl: MultiMeshInstance3D
var _plume_voxel_wake: MultiMeshInstance3D
var _plume_hot_pixels: MultiMeshInstance3D
var _charge_shards: MultiMeshInstance3D
var _base_route_batches: Array[MultiMeshInstance3D] = []
var _base_route_points: Array[PackedVector3Array] = []
var _base_route_phases: Array[float] = []
var _boost_embers: MultiMeshInstance3D
var _boost_wave: MultiMeshInstance3D
var _boost_wave_root: Node3D
var _boost_wave_material: StandardMaterial3D

var _boost_particle_lives: PackedFloat32Array = PackedFloat32Array()
var _boost_particle_max_lives: PackedFloat32Array = PackedFloat32Array()
var _boost_particle_velocities: Array[Vector3] = []
var _boost_particle_positions: Array[Vector3] = []
var _shockwave_time_left := 0.0
var _current_charge := 0.0
var _current_boost := 0.0

var _mat_dark: StandardMaterial3D
var _mat_alloy: StandardMaterial3D
var _mat_cyan: StandardMaterial3D
var _mat_magenta: StandardMaterial3D
var _mat_blue_core: StandardMaterial3D
var _mat_particle_cyan: StandardMaterial3D
var _mat_exhaust_orange: StandardMaterial3D
var _mat_exhaust_yellow: StandardMaterial3D
var _mat_exhaust_red: StandardMaterial3D


func _ready() -> void:
	var possible_vehicle := get_parent()
	if is_instance_valid(possible_vehicle) and possible_vehicle.has_method("activate_boost"):
		# Showroom vehicles are intentionally non-drivable, but their boost
		# controller still owns the timers and must drive this visual child.
		_vehicle = possible_vehicle
	_create_materials()
	_build_core()
	_build_motes()
	_build_base_energy_routes()
	_build_boost_system()
	visible = effects_enabled


func _process(delta: float) -> void:
	_time += delta
	if is_instance_valid(_vehicle):
		_sync_vehicle_boost(delta)
	else:
		_sync_local_boost(delta)
	_update_effects(delta)
	visible = effects_enabled


func trigger_boost() -> void:
	if is_instance_valid(_vehicle):
		_vehicle.call("activate_boost")
		return
	if _local_cooldown_left > 0.0 or _local_charge_left > 0.0 or _local_boost_left > 0.0:
		return
	_local_charge_left = CHARGE_DURATION
	_local_cooldown_left = COOLDOWN_DURATION


func _sync_vehicle_boost(delta: float) -> void:
	# The vehicle keeps ownership of the gameplay boost and acceleration.
	# This child advances the same timers because the legacy visual builder is
	# disabled on the packaged vehicle scene.
	var charge_left := float(_vehicle.get("_boost_charge_left"))
	var boost_left := float(_vehicle.get("_boost_time_left"))
	var cooldown_left := float(_vehicle.get("_boost_cooldown_left"))
	if charge_left > 0.0:
		charge_left = maxf(0.0, charge_left - delta)
		if charge_left == 0.0:
			boost_left = BOOST_DURATION
			_start_boost_burst()
	if boost_left > 0.0:
		boost_left = maxf(0.0, boost_left - delta)
	if cooldown_left > 0.0:
		cooldown_left = maxf(0.0, cooldown_left - delta)
	_vehicle.set("_boost_charge_left", charge_left)
	_vehicle.set("_boost_time_left", boost_left)
	_vehicle.set("_boost_cooldown_left", cooldown_left)
	_current_charge = charge_left
	_current_boost = boost_left


func _sync_local_boost(delta: float) -> void:
	var space_down := Input.is_key_pressed(KEY_SPACE)
	if space_down and not _space_was_down:
		trigger_boost()
	_space_was_down = space_down
	if auto_demo:
		_local_demo_delay -= delta
		if _local_demo_delay <= 0.0 and _local_cooldown_left <= 0.0 and _local_charge_left <= 0.0 and _local_boost_left <= 0.0:
			trigger_boost()
			_local_demo_delay = 4.2
	if _local_charge_left > 0.0:
		_local_charge_left = maxf(0.0, _local_charge_left - delta)
		if _local_charge_left == 0.0:
			_local_boost_left = BOOST_DURATION
			_start_boost_burst()
	if _local_boost_left > 0.0:
		_local_boost_left = maxf(0.0, _local_boost_left - delta)
	if _local_cooldown_left > 0.0:
		_local_cooldown_left = maxf(0.0, _local_cooldown_left - delta)
	_current_charge = _local_charge_left
	_current_boost = _local_boost_left


func _create_materials() -> void:
	# V15.2 energy palette: royal blue core, cyan and magenta circuitry, and
	# three warm exhaust tones. Keep emission distinct under the darker stage.
	_mat_dark = _make_material(Color(0.004, 0.009, 0.030), Color(0.002, 0.012, 0.045), 0.55, 0.34)
	_mat_alloy = _make_material(Color(0.18, 0.28, 0.50), Color(0.03, 0.12, 0.40), 0.80, 0.42)
	_mat_cyan = _make_material(Color(0.01, 0.54, 0.90), Color(0.01, 0.72, 1.0), 1.25, 0.18)
	_mat_magenta = _make_material(Color(0.52, 0.015, 0.82), Color(0.72, 0.01, 1.0), 1.30, 0.17)
	_mat_blue_core = _make_material(Color(0.08, 0.22, 0.90), Color(0.08, 0.30, 1.0), 1.80, 0.13)
	_mat_particle_cyan = _make_material(Color(0.01, 0.58, 0.90), Color(0.01, 0.72, 1.0), 1.20, 0.15)
	_mat_exhaust_orange = _make_material(Color(1.0, 0.16, 0.01), Color(1.0, 0.12, 0.002), 1.50, 0.17)
	_mat_exhaust_yellow = _make_material(Color(1.0, 0.56, 0.015), Color(1.0, 0.48, 0.005), 1.50, 0.17)
	_mat_exhaust_red = _make_material(Color(0.85, 0.012, 0.002), Color(1.0, 0.015, 0.001), 1.40, 0.16)
	_boost_wave_material = _make_material(Color(0.85, 0.08, 0.008, 0.60), Color(1.0, 0.04, 0.002), 1.40, 0.08)
	_boost_wave_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA


func _make_material(base_color: Color, emission_color: Color, emission_power: float, roughness_value: float) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = base_color
	material.roughness = roughness_value
	material.metallic = 0.18
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.emission_enabled = true
	material.emission = emission_color
	material.emission_energy_multiplier = emission_power
	return material


func _build_core() -> void:
	# The car's body carries the major visual forms. This compact cassette
	# adds only live energy inlays and two low rear outlet halos.
	_core_root = Node3D.new()
	_core_root.name = "RearDeckEnergyCassette"
	add_child(_core_root)

	_add_box(_core_root, "CassetteCarbonBed", Vector3(1.20, 0.11, 0.48), Vector3(0.0, -0.43, 0.02), _mat_dark)
	_add_box(_core_root, "CassetteAlloyFrame", Vector3(1.02, 0.055, 0.38), Vector3(0.0, -0.355, 0.06), _mat_alloy)
	_add_box(_core_root, "CassetteInnerRecess", Vector3(0.72, 0.06, 0.24), Vector3(0.0, -0.31, 0.16), _mat_dark)
	for side in [-1.0, 1.0]:
		_add_box(_core_root, "CassetteSideCyanRail", Vector3(0.045, 0.12, 0.36), Vector3(side * 0.54, -0.31, 0.07), _mat_cyan)
		_add_box(_core_root, "CassetteContactBlock", Vector3(0.12, 0.045, 0.09), Vector3(side * 0.36, -0.27, 0.22), _mat_magenta)
	for slat_index in range(7):
		_add_box(_core_root, "CassettePixelCoolingSlat", Vector3(0.72, 0.028, 0.035), Vector3(0.0, -0.26, -0.12 + float(slat_index) * 0.065), _mat_alloy)

	_core_rotor = Node3D.new()
	_core_rotor.name = "RearCassetteRotor"
	_core_rotor.position = Vector3(0.0, -0.28, 0.29)
	_core_root.add_child(_core_rotor)
	var rotor_mesh := BoxMesh.new()
	rotor_mesh.size = Vector3(0.16, 0.035, 0.045)
	var rotor_batch := _make_multimesh(_core_rotor, "RearRotorPixelBlades", 4, rotor_mesh, _mat_cyan)
	for index in range(4):
		var angle := TAU * float(index) / 4.0
		var position := Vector3(cos(angle) * 0.12, sin(angle) * 0.12, 0.0)
		rotor_batch.multimesh.set_instance_transform(index, Transform3D(Basis(Vector3.FORWARD, angle), position))

	_core_crystal = _add_box(_core_root, "BlueRearPowerLens", Vector3(0.18, 0.10, 0.045), Vector3(0.0, -0.24, 0.34), _mat_blue_core)
	_core_light = OmniLight3D.new()
	_core_light.name = "RearDeckPowerGlow"
	_core_light.position = Vector3(0.0, -0.20, 0.32)
	_core_light.light_color = Color(0.08, 0.28, 1.0)
	_core_light.light_energy = 0.55
	_core_light.omni_range = 2.2
	_core_light.shadow_enabled = false
	_core_root.add_child(_core_light)

	for side in [-1.0, 1.0]:
		var nozzle_root := Node3D.new()
		nozzle_root.name = "LowRearNozzleEnergy"
		nozzle_root.position = Vector3(side * 0.58, -1.18, 0.75)
		add_child(nozzle_root)
		_nozzle_rings.append(_build_segmented_ring(nozzle_root, "SegmentedMagentaNozzle", 0.145, 12, Vector3(0.055, 0.028, 0.035), _mat_magenta, true))
		_add_box(nozzle_root, "NozzleBlueCore", Vector3(0.105, 0.105, 0.055), Vector3(0.0, 0.0, 0.045), _mat_blue_core)

	var charge_mesh := BoxMesh.new()
	charge_mesh.size = Vector3(0.065, 0.045, 0.09)
	_charge_shards = _make_multimesh(_core_root, "RearCassetteChargePixels", 12, charge_mesh, _mat_magenta)
	_charge_shards.visible = false


func _vehicle_point_to_effect(point: Vector3) -> Vector3:
	var vehicle_3d := _vehicle as Node3D
	if is_instance_valid(vehicle_3d):
		return to_local(vehicle_3d.to_global(point))
	return point

func _ring_count(maximum: int) -> int:
	if effects_quality <= 0:
		return maxi(10, int(maximum * 0.55))
	if effects_quality == 1:
		return int(maximum * 0.70)
	if effects_quality == 2:
		return int(maximum * 0.85)
	return maximum


func _build_segmented_ring(parent: Node3D, node_name: String, radius: float, count: int, segment_size: Vector3, material: Material, vertical_plane: bool) -> Node3D:
	var ring_root := Node3D.new()
	ring_root.name = node_name
	parent.add_child(ring_root)
	var segment_mesh := BoxMesh.new()
	segment_mesh.size = segment_size
	var batch := _make_multimesh(ring_root, node_name + "Segments", count, segment_mesh, material)
	for index in range(count):
		var angle := TAU * float(index) / float(count)
		var position := Vector3(cos(angle) * radius, sin(angle) * radius, 0.0) if vertical_plane else Vector3(cos(angle) * radius, 0.0, sin(angle) * radius)
		var rotation := Basis(Vector3.FORWARD, angle + PI * 0.5) if vertical_plane else Basis(Vector3.UP, angle + PI * 0.5)
		batch.multimesh.set_instance_transform(index, Transform3D(rotation, position))
	return ring_root


func _build_motes() -> void:
	if effects_quality <= 0:
		return
	# Keep the ambient power field readable but close to the vehicle silhouette.
	# Perimeter motes are reserved for active charge/boost, not the idle silhouette.
	var count := 6 if effects_quality == 1 else (8 if effects_quality == 2 else 10)
	var mote_mesh := BoxMesh.new()
	mote_mesh.size = Vector3.ONE
	_ambient_motes = _make_multimesh(self, "VehiclePerimeterEnergyMotes", count, mote_mesh, _mat_particle_cyan)
	_ambient_origins.resize(count)
	for index in range(count):
		var angle := TAU * float(index) / float(count)
		var radius_x := 1.32 + 0.04 * sin(angle * 3.0)
		var radius_z := 2.58 + 0.04 * cos(angle * 2.0)
		var height_wave := sin(angle * 2.15) * 0.28 + cos(angle * 4.0) * 0.05
		var vehicle_point := Vector3(cos(angle) * radius_x, 1.26 + height_wave, sin(angle) * radius_z)
		var effect_point := _vehicle_point_to_effect(vehicle_point)
		_ambient_origins[index] = effect_point
		var scale_value := 0.016 + 0.012 * (0.5 + 0.5 * sin(angle * 3.7))
		_ambient_motes.multimesh.set_instance_transform(index, _scaled_transform(effect_point, Vector3.ONE * scale_value, angle))
	_ambient_motes.visible = false

func _build_base_energy_routes() -> void:
	# These animated voxels sit just above the vehicle's existing emissive
	# channels, making the car visibly powered at idle and while driving.
	# Boost increases pulse speed and scale but never turns this base layer on.
	var vehicle_3d := _vehicle as Node3D
	if not is_instance_valid(vehicle_3d):
		return

	for side in [-1.0, 1.0]:
		var sill_points := PackedVector3Array()
		for index in range(12):
			var progress := float(index) / 11.0
			sill_points.append(Vector3(side * 1.47, 0.58, lerpf(-1.03, 1.30, progress)))
		_add_base_route("BaseSillEnergyLeft" if side < 0.0 else "BaseSillEnergyRight", sill_points, _mat_magenta, Vector3(0.065, 0.052, 0.15), 0.0 if side < 0.0 else PI)

		var door_points := PackedVector3Array()
		for index in range(8):
			var progress := float(index) / 7.0
			door_points.append(Vector3(side * 1.38, 1.02, lerpf(-0.52, 0.92, progress)))
		_add_base_route("DoorCircuitFlowLeft" if side < 0.0 else "DoorCircuitFlowRight", door_points, _mat_cyan, Vector3(0.048, 0.052, 0.13), PI if side < 0.0 else 0.0)

		var hood_branch := PackedVector3Array()
		for index in range(7):
			var progress := float(index) / 6.0
			hood_branch.append(Vector3(side * 0.91, 1.175, lerpf(-2.34, -1.69, progress)))
		_add_base_route("HoodCircuitFeedLeft" if side < 0.0 else "HoodCircuitFeedRight", hood_branch, _mat_magenta, Vector3(0.058, 0.045, 0.11), PI if side < 0.0 else 0.0)

		var rear_feed := PackedVector3Array()
		for index in range(6):
			var progress := float(index) / 5.0
			rear_feed.append(Vector3(side * 0.745, 1.34, lerpf(1.48, 2.22, progress)))
		_add_base_route("RearPowerFeedLeft" if side < 0.0 else "RearPowerFeedRight", rear_feed, _mat_magenta, Vector3(0.06, 0.045, 0.12), 0.65 if side < 0.0 else -0.65)

	var hood_spine := PackedVector3Array()
	for index in range(9):
		var progress := float(index) / 8.0
		hood_spine.append(Vector3(0.0, 1.285, lerpf(-2.30, -1.18, progress)))
	_add_base_route("HoodSpineEnergyFlow", hood_spine, _mat_blue_core, Vector3(0.042, 0.032, 0.10), 0.4)

	var roof_spine := PackedVector3Array()
	for index in range(7):
		var progress := float(index) / 6.0
		# V7 compresses the static body around the wheel centres; keep this
		# route on the lowered canopy instead of its pre-V7 floating height.
		roof_spine.append(Vector3(0.0, 1.42, lerpf(-0.58, 0.16, progress)))
	_add_base_route("RoofSpineEnergyFlow", roof_spine, _mat_magenta, Vector3(0.05, 0.032, 0.10), 1.15)


func _add_base_route(node_name: String, vehicle_points: PackedVector3Array, material: Material, segment_size: Vector3, phase: float) -> void:
	var vehicle_3d := _vehicle as Node3D
	if vehicle_points.is_empty() or not is_instance_valid(vehicle_3d):
		return
	var route_mesh := BoxMesh.new()
	route_mesh.size = segment_size
	var batch := _make_multimesh(self, node_name, vehicle_points.size(), route_mesh, material)
	var local_points := PackedVector3Array()
	for index in range(vehicle_points.size()):
		var local_point := to_local(vehicle_3d.to_global(vehicle_points[index]))
		local_points.append(local_point)
		batch.multimesh.set_instance_transform(index, _scaled_transform(local_point, Vector3.ONE, 0.0))
	_base_route_batches.append(batch)
	_base_route_points.append(local_points)
	_base_route_phases.append(phase)


func _update_base_energy_routes(energy_intensity: float) -> void:
	for route_index in range(_base_route_batches.size()):
		var batch := _base_route_batches[route_index]
		var points := _base_route_points[route_index]
		var phase := _base_route_phases[route_index]
		var flow_speed := 2.4 + energy_intensity * 8.5
		for segment_index in range(points.size()):
			var wave := 0.5 + 0.5 * sin(_time * flow_speed - float(segment_index) * 1.12 + phase)
			var base_scale := 0.58 + wave * 0.50
			var boost_scale := 1.0 + energy_intensity * 0.45
			var pulse_scale := Vector3(base_scale * boost_scale, base_scale * boost_scale, 0.82 + wave * 0.42)
			batch.multimesh.set_instance_transform(segment_index, _scaled_transform(points[segment_index], pulse_scale, 0.0))


func _build_boost_system() -> void:
	var unit_box := BoxMesh.new()
	unit_box.size = Vector3.ONE
	_plume_outer = _make_multimesh(self, "SegmentedBoostPlumeOuter", PLUME_SEGMENTS * 2, unit_box, _mat_exhaust_orange)
	_plume_inner = _make_multimesh(self, "SegmentedBoostPlumeCore", INNER_PLUME_SEGMENTS * 2, unit_box, _mat_exhaust_yellow)
	_plume_swirl = _make_multimesh(self, "BoostPlumeSpiralRails", PLUME_SEGMENTS * 2, unit_box, _mat_blue_core)
	# Two separately-batched pixel wakes break the boost plume into visible cubes
	# that scatter out behind each nozzle instead of reading as solid light beams.
	_plume_voxel_wake = _make_multimesh(self, "BoostVoxelWakeFragments", PLUME_SEGMENTS * 4, unit_box, _mat_exhaust_orange)
	_plume_hot_pixels = _make_multimesh(self, "BoostVoxelHotCorePixels", PLUME_SEGMENTS * 2, unit_box, _mat_exhaust_red)
	_plume_outer.visible = false
	_plume_inner.visible = false
	_plume_swirl.visible = false
	_plume_voxel_wake.visible = false
	_plume_hot_pixels.visible = false

	var particle_count := 56 if effects_quality >= 3 else (40 if effects_quality == 2 else (20 if effects_quality == 1 else 0))
	if particle_count > 0:
		_boost_embers = _make_multimesh(self, "BoostPixelEmbers", particle_count, unit_box, _mat_exhaust_yellow)
		_boost_particle_lives.resize(particle_count)
		_boost_particle_max_lives.resize(particle_count)
		for index in range(particle_count):
			_boost_particle_lives[index] = 0.0
			_boost_particle_max_lives[index] = 1.0
			_boost_particle_velocities.append(Vector3.ZERO)
			_boost_particle_positions.append(Vector3.ZERO)
			_boost_embers.multimesh.set_instance_transform(index, _scaled_transform(Vector3.ZERO, Vector3.ONE * 0.001, 0.0))
		_boost_embers.visible = false

	_boost_wave_root = Node3D.new()
	_boost_wave_root.name = "GroundPixelShockwave"
	_boost_wave_root.position = Vector3(0.0, -1.72, -1.86)
	add_child(_boost_wave_root)
	var wave_mesh := BoxMesh.new()
	wave_mesh.size = Vector3.ONE
	_boost_wave = _make_multimesh(_boost_wave_root, "SegmentedGroundWave", 32, wave_mesh, _boost_wave_material)
	for index in range(32):
		var angle := TAU * float(index) / 32.0
		var position := Vector3(cos(angle) * 1.05, 0.0, sin(angle) * 1.05)
		var basis := Basis(Vector3.UP, angle + PI * 0.5) * _scale_basis(Vector3(0.20, 0.045, 0.085))
		_boost_wave.multimesh.set_instance_transform(index, Transform3D(basis, position))
	_boost_wave_root.visible = false

	_boost_light = OmniLight3D.new()
	_boost_light.name = "BoostFlashLight"
	_boost_light.position = Vector3(0.0, -1.02, 0.62)
	_boost_light.light_color = Color(1.0, 0.18, 0.02)
	_boost_light.light_energy = 0.0
	_boost_light.omni_range = 4.4
	_boost_light.shadow_enabled = false
	add_child(_boost_light)


func _make_multimesh(parent: Node3D, node_name: String, count: int, mesh: Mesh, material: Material) -> MultiMeshInstance3D:
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = mesh
	# Instances are positioned procedurally after creation; reserve the full local
	# effect envelope so viewport culling cannot hide travelling pixels or plumes.
	multimesh.custom_aabb = AABB(Vector3(-6.0, -4.0, -6.0), Vector3(12.0, 9.0, 12.0))
	multimesh.instance_count = count
	var instance := MultiMeshInstance3D.new()
	instance.name = node_name
	instance.multimesh = multimesh
	instance.material_override = material
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	return instance


func _add_box(parent: Node3D, node_name: String, size: Vector3, position: Vector3, material: Material) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.material_override = material
	instance.position = position
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	return instance


func _scale_basis(scale: Vector3) -> Basis:
	return Basis(Vector3(scale.x, 0.0, 0.0), Vector3(0.0, scale.y, 0.0), Vector3(0.0, 0.0, scale.z))


func _scaled_transform(position: Vector3, scale: Vector3, rotation_y: float) -> Transform3D:
	var basis := Basis(Vector3.UP, rotation_y) * _scale_basis(scale)
	return Transform3D(basis, position)


func _start_boost_burst() -> void:
	_shockwave_time_left = 0.72
	# The previous shockwave fades its shared material to zero; restore it
	# before every ignition so repeated boosts remain fully visible.
	var wave_color := _boost_wave_material.albedo_color
	wave_color.a = 0.72
	_boost_wave_material.albedo_color = wave_color
	_boost_wave_material.emission_energy_multiplier = 1.35
	if is_instance_valid(_boost_embers):
		for index in range(_boost_particle_lives.size()):
			var angle := TAU * float(index) / float(maxi(1, _boost_particle_lives.size()))
			var side := -1.0 if index % 2 == 0 else 1.0
			var start := Vector3(side * 0.58 + cos(angle) * 0.10, -1.08 + sin(angle) * 0.14, 0.78)
			var velocity := Vector3(cos(angle) * 0.88, sin(angle) * 0.92, 3.05 + float(index % 5) * 0.38)
			var life := 0.76 + float(index % 7) * 0.075
			_boost_particle_positions[index] = start
			_boost_particle_velocities[index] = velocity
			_boost_particle_lives[index] = life
			_boost_particle_max_lives[index] = life
			_boost_embers.multimesh.set_instance_transform(index, _scaled_transform(start, Vector3.ONE * 0.068, angle))


func _update_effects(delta: float) -> void:
	var boost_intensity := clampf(_current_boost / BOOST_DURATION, 0.0, 1.0)
	# Charge is progress, not remaining time: it must rise toward ignition.
	var charge_intensity := 1.0 - clampf(_current_charge / CHARGE_DURATION, 0.0, 1.0) if _current_charge > 0.0 else 0.0
	var energy_intensity := maxf(boost_intensity, charge_intensity * 0.9)
	var idle_pulse := 0.5 + 0.5 * sin(_time * 2.8)

	_core_rotor.rotation.y += delta * (0.55 + energy_intensity * 6.0)
	if _rings.size() >= 3:
		_rings[0].rotation.y += delta * (0.36 + energy_intensity * 3.1)
		_rings[1].rotation.z -= delta * (0.48 + energy_intensity * 3.8)
		_rings[2].rotation.y += delta * (0.22 + energy_intensity * 2.6)
	for index in range(_nozzle_rings.size()):
		_nozzle_rings[index].rotation.z += delta * (0.45 + idle_pulse * 0.30 + energy_intensity * 2.2)

	_core_crystal.scale = Vector3.ONE * (1.0 + idle_pulse * 0.045 + energy_intensity * 0.12)
	_core_light.light_energy = 0.30 + idle_pulse * 0.20 + charge_intensity * 1.10 + boost_intensity * 1.80
	_boost_light.light_energy = boost_intensity * 2.40 + charge_intensity * 0.50
	_mat_blue_core.emission_energy_multiplier = 1.75 + idle_pulse * 0.18 + energy_intensity * 0.95
	_mat_magenta.emission_energy_multiplier = 1.00 + idle_pulse * 0.12 + energy_intensity * 0.80
	_mat_cyan.emission_energy_multiplier = 0.95 + energy_intensity * 0.75
	_mat_particle_cyan.emission_energy_multiplier = 0.90 + energy_intensity * 0.60
	_mat_exhaust_orange.emission_energy_multiplier = 1.00 + energy_intensity * 0.80
	_mat_exhaust_yellow.emission_energy_multiplier = 1.10 + energy_intensity * 0.85
	_mat_exhaust_red.emission_energy_multiplier = 0.95 + energy_intensity * 0.70

	if is_instance_valid(_ambient_motes):
		_ambient_motes.visible = effects_enabled and energy_intensity > 0.18
		for index in range(_ambient_motes.multimesh.instance_count):
			var phase := _time * (0.85 + float(index % 4) * 0.12) + float(index) * 0.91
			var origin := _ambient_origins[index]
			var drift := Vector3(sin(phase) * 0.018, cos(phase * 1.3) * 0.024, sin(phase * 0.72) * 0.018)
			var scale_value := 0.014 + 0.012 * (0.5 + 0.5 * sin(phase * 2.1))
			_ambient_motes.multimesh.set_instance_transform(index, _scaled_transform(origin + drift, Vector3.ONE * scale_value, phase))

	_update_base_energy_routes(energy_intensity)

	_charge_shards.visible = charge_intensity > 0.015 and effects_enabled
	for index in range(_charge_shards.multimesh.instance_count):
		var angle := _time * (1.5 + charge_intensity * 2.4) + TAU * float(index) / float(_charge_shards.multimesh.instance_count)
		var radius := lerpf(0.98, 0.24, charge_intensity)
		var vertical := sin(angle * 2.0) * lerpf(0.17, 0.045, charge_intensity)
		var position := Vector3(cos(angle) * radius, vertical, sin(angle) * radius)
		var shard_scale := lerpf(0.045, 0.085, charge_intensity)
		_charge_shards.multimesh.set_instance_transform(index, _scaled_transform(position, Vector3(shard_scale, shard_scale * 0.75, shard_scale * 1.7), angle))

	_update_plumes(boost_intensity)
	_update_boost_embers(delta)
	_update_shockwave(delta, boost_intensity)
	if not effects_enabled:
		_core_light.light_energy = 0.0
		_boost_light.light_energy = 0.0


func _update_plumes(boost_intensity: float) -> void:
	var active := boost_intensity > 0.01 and effects_enabled
	_plume_outer.visible = active
	_plume_inner.visible = active
	_plume_swirl.visible = active
	_plume_voxel_wake.visible = active
	_plume_hot_pixels.visible = active
	if not active:
		return

	for side_index in range(2):
		var side := -1.0 if side_index == 0 else 1.0

		# The main plume is now a staggered chain of short blocks with a much
		# larger cross-section wobble. Visible gaps remain between each voxel.
		for segment_index in range(PLUME_SEGMENTS):
			var progress := float(segment_index) / float(PLUME_SEGMENTS - 1)
			var pulse := 0.68 + 0.32 * sin(_time * 17.0 - progress * 11.0 + side)
			var width := lerpf(0.205, 0.018, progress) * pulse * boost_intensity
			var height := lerpf(0.170, 0.018, progress) * pulse * boost_intensity
			var length := lerpf(0.122, 0.076, progress)
			var z := 0.70 + progress * PLUME_LENGTH + sin(_time * 11.0 - progress * 8.0 + side) * 0.11
			var spread := 0.045 + progress * 0.15
			var x := side * 0.58 + sin(_time * 6.0 + progress * 8.0 + side) * spread
			var y := -1.08 + cos(_time * 8.0 - progress * 7.0 + side) * spread * 0.82
			var yaw := sin(_time * 4.0 + progress * 7.0 + side) * 0.18
			var transform := _scaled_transform(Vector3(x, y, z), Vector3(width, height, length), yaw)
			_plume_outer.multimesh.set_instance_transform(side_index * PLUME_SEGMENTS + segment_index, transform)

		# Smaller mint core segments sit inside the emerald blocks, not over them.
		for segment_index in range(INNER_PLUME_SEGMENTS):
			var progress := float(segment_index) / float(INNER_PLUME_SEGMENTS - 1)
			var width := lerpf(0.064, 0.008, progress) * boost_intensity
			var height := lerpf(0.050, 0.008, progress) * boost_intensity
			var z := 0.78 + progress * (PLUME_LENGTH * 0.82) + sin(_time * 15.0 - progress * 9.0) * 0.075
			var x := side * 0.58 + sin(_time * 7.0 + progress * 6.0) * (0.025 + progress * 0.065)
			var y := -1.08 + cos(_time * 8.0 - progress * 5.0) * (0.020 + progress * 0.050)
			var transform := _scaled_transform(Vector3(x, y, z), Vector3(width, height, 0.15), 0.0)
			_plume_inner.multimesh.set_instance_transform(side_index * INNER_PLUME_SEGMENTS + segment_index, transform)

		# Curved spiral markers connect the nozzle to the wider pixel wake.
		for segment_index in range(PLUME_SEGMENTS):
			var progress := float(segment_index) / float(PLUME_SEGMENTS - 1)
			var angle := _time * 8.5 - progress * 10.5 + side_index * PI
			var radius := lerpf(0.12, 0.25, progress) * boost_intensity
			var x := side * 0.58 + cos(angle) * radius
			var y := -1.08 + sin(angle) * radius * 0.78
			var z := 0.78 + progress * (PLUME_LENGTH * 0.98) + sin(angle * 0.6) * 0.10
			var scale_value := lerpf(0.060, 0.026, progress) * boost_intensity
			var transform := _scaled_transform(Vector3(x, y, z), Vector3(scale_value, scale_value * 0.78, 0.12), angle)
			_plume_swirl.multimesh.set_instance_transform(side_index * PLUME_SEGMENTS + segment_index, transform)

		# Thirty-two individually separated fragments per nozzle form the visible
		# dispersed wake. Their path widens and curls as they travel away from the car.
		for pixel_index in range(PLUME_SEGMENTS * 2):
			var progress := float(pixel_index) / float(PLUME_SEGMENTS * 2 - 1)
			var phase := _time * (5.6 + float(pixel_index % 5) * 0.24) + float(pixel_index) * 1.73 + side_index * 2.4
			var lateral := (0.06 + progress * 0.38) * sin(phase)
			var vertical := (0.045 + progress * 0.27) * cos(phase * 1.27)
			var z := 0.88 + progress * (PLUME_LENGTH * 1.42) + sin(phase * 0.52) * 0.14
			var x := side * 0.58 + lateral
			var y := -1.08 + vertical
			var size_value := lerpf(0.078, 0.030, progress) * (0.72 + 0.28 * sin(phase * 1.9))
			var rotation := phase * 0.7
			var transform := _scaled_transform(Vector3(x, y, z), Vector3(size_value, size_value * 0.82, size_value * 0.92), rotation)
			_plume_voxel_wake.multimesh.set_instance_transform(side_index * PLUME_SEGMENTS * 2 + pixel_index, transform)

		for pixel_index in range(PLUME_SEGMENTS):
			var progress := float(pixel_index) / float(PLUME_SEGMENTS - 1)
			var phase := _time * 7.2 + float(pixel_index) * 2.13 + side_index * 3.0
			var spread := 0.035 + progress * 0.21
			var x := side * 0.58 + sin(phase) * spread
			var y := -1.08 + cos(phase * 1.18) * spread * 0.76
			var z := 0.82 + progress * (PLUME_LENGTH * 1.10) + sin(phase * 0.62) * 0.08
			var size_value := lerpf(0.056, 0.018, progress) * boost_intensity
			var transform := _scaled_transform(Vector3(x, y, z), Vector3(size_value, size_value * 0.78, size_value), phase)
			_plume_hot_pixels.multimesh.set_instance_transform(side_index * PLUME_SEGMENTS + pixel_index, transform)

func _update_boost_embers(delta: float) -> void:
	if not is_instance_valid(_boost_embers):
		return
	var alive := false
	for index in range(_boost_particle_lives.size()):
		var remaining := _boost_particle_lives[index]
		if remaining <= 0.0:
			_boost_embers.multimesh.set_instance_transform(index, _scaled_transform(Vector3.ZERO, Vector3.ONE * 0.001, 0.0))
			continue
		alive = true
		var position := _boost_particle_positions[index] + _boost_particle_velocities[index] * delta
		_boost_particle_positions[index] = position
		remaining = maxf(0.0, remaining - delta)
		_boost_particle_lives[index] = remaining
		var fade := remaining / maxf(0.001, _boost_particle_max_lives[index])
		var size := 0.014 + 0.044 * fade
		_boost_embers.multimesh.set_instance_transform(index, _scaled_transform(position, Vector3.ONE * size, _time * 2.0 + float(index)))
	_boost_embers.visible = alive and effects_enabled


func _update_shockwave(delta: float, boost_intensity: float) -> void:
	if _shockwave_time_left <= 0.0:
		_boost_wave_root.visible = false
		return
	_shockwave_time_left = maxf(0.0, _shockwave_time_left - delta)
	var progress := 1.0 - _shockwave_time_left / 0.72
	var radius_scale := lerpf(0.72, 3.25, smoothstep(0.0, 1.0, progress))
	_boost_wave_root.scale = Vector3(radius_scale, 1.0, radius_scale)
	var fade := 1.0 - progress
	var wave_color := _boost_wave_material.albedo_color
	wave_color.a = 0.80 * fade
	_boost_wave_material.albedo_color = wave_color
	_boost_wave_material.emission_energy_multiplier = 1.35 * fade
	_boost_wave_root.visible = effects_enabled and _shockwave_time_left > 0.0
