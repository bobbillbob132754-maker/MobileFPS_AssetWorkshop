extends CharacterBody3D

## Procedural, reusable Emerald Circuit Supercar.
## Geometry is generated from native Godot meshes: no external model files are required.

@export var drive_enabled: bool = false
@export var showroom_wheel_idle: bool = false

const MAX_SPEED := 24.0
const REVERSE_SPEED := 7.0
const ACCELERATION := 12.0
const BRAKING := 25.0
const GRAVITY := 9.8

var _materials: Dictionary = {}
var _wheel_pivots: Array[Node3D] = []
var _speed := 0.0
var _steering := 0.0
var _wheel_spin := 0.0
var _idle_clock := 0.0


func _ready() -> void:
	_create_materials()
	_create_chassis_collision()
	_build_vehicle()
	if drive_enabled:
		_configure_input()
	set_physics_process(drive_enabled)


func _process(delta: float) -> void:
	if showroom_wheel_idle and not drive_enabled:
		_idle_clock += delta
		_update_wheel_spin(0.10 * delta)


func _physics_process(delta: float) -> void:
	if not drive_enabled:
		return
	var throttle := Input.get_axis("vehicle_reverse", "vehicle_accelerate")
	var steer_input := Input.get_axis("vehicle_steer_left", "vehicle_steer_right")
	var braking := Input.is_action_pressed("vehicle_brake")
	var target_speed := 0.0
	var response := 2.2
	if braking:
		response = BRAKING
	elif absf(throttle) > 0.02:
		target_speed = MAX_SPEED * throttle if throttle > 0.0 else REVERSE_SPEED * throttle
		response = ACCELERATION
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


func _create_chassis_collision() -> void:
	var collider := CollisionShape3D.new()
	collider.name = "ChassisCollision"
	var shape := BoxShape3D.new()
	shape.size = Vector3(2.45, 1.22, 5.55)
	collider.shape = shape
	collider.position = Vector3(0.0, 0.72, 0.0)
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


func _add_key(action: StringName, key_code: Key) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	var event := InputEventKey.new()
	event.keycode = key_code
	if not InputMap.action_has_event(action, event):
		InputMap.action_add_event(action, event)
