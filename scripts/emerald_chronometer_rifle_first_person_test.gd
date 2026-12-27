extends CharacterBody3D

## Standalone WPN-002 first-person handling test.
## This is a validation harness, not a replacement for the destination game's weapon controller.

const MAG_CAPACITY := 30
const RELOAD_SECONDS := 0.62
const FIRE_INTERVAL := 0.14
const WALK_SPEED := 5.2
const JUMP_SPEED := 4.5
const GRAVITY := 12.0
const LOOK_SENSITIVITY := 0.0024
const TOUCH_LOOK_SENSITIVITY := 0.0030
const JOYSTICK_RADIUS := 58.0

@onready var camera: Camera3D = $Camera
@onready var weapon_mount: Node3D = $Camera/WeaponMount
@onready var weapon: Node3D = $Camera/WeaponMount/Weapon

var weapon_model: Node3D
var magazine: Node3D
var slide: Node3D
var trigger: Node3D
var chrono_rotor: Node3D
var chrono_hands: Node3D
var chrono_holo_ring: Node3D
var chrono_holo_ticks: Node3D
var chrono_vortex: Node3D
var chrono_sparks: Node3D

var muzzle_flash: MeshInstance3D
var muzzle_light: OmniLight3D
var range_ray: RayCast3D
var range_target: MeshInstance3D
var range_target_material: StandardMaterial3D
var ammo_label: Label
var status_label: Label
var fire_button: Button
var reload_button: Button
var joystick_base: Panel
var joystick_knob: Panel

var touch_move_vector := Vector2.ZERO
var move_touch_id := -1
var look_touch_id := -1
var move_touch_origin := Vector2.ZERO
var look_touch_last := Vector2.ZERO

var magazine_home := Vector3.ZERO
var slide_home := Vector3.ZERO
var trigger_home := Vector3.ZERO
var mount_home := Vector3.ZERO
var mount_rotation_home := Vector3.ZERO
var recoil_offset := Vector3.ZERO
var recoil_rotation_offset := Vector3.ZERO

var ammo_in_mag := MAG_CAPACITY
var reserve_ammo := 90
var shots_fired := 0
var hits_confirmed := 0
var fire_cooldown := 0.0
var reload_in_progress := false
var touch_fire_held := false
var animation_clock := 0.0
var recoil_tween: Tween


func _ready() -> void:
	camera.position = Vector3(0.0, 1.55, 0.0)
	camera.current = true
	weapon_mount.position = Vector3(0.28, -0.24, -0.82)
	weapon.position = Vector3.ZERO
	# Blender rifle axis is -X from stock to muzzle; rotate it to camera forward (-Z).
	weapon.rotation = Vector3(0.0, deg_to_rad(-90.0), 0.0)
	weapon.scale = Vector3.ONE * 0.47
	mount_home = weapon_mount.position
	mount_rotation_home = weapon_mount.rotation

	_build_range_environment()
	_bind_weapon_parts()
	_build_muzzle_effect()
	_build_range_target()
	_build_hud()
	_register_input_actions()
	_update_hud()

	print("WPN002_FIRST_PERSON_READY=OK; MESH_PARTS=%d; MAG=%s; SLIDE=%s; TRIGGER=%s; CHRONO=%s" % [
		_count_mesh_instances(weapon_model),
		str(magazine != null),
		str(slide != null),
		str(trigger != null),
		str(chrono_rotor != null and chrono_hands != null and chrono_holo_ring != null and chrono_holo_ticks != null and chrono_vortex != null and chrono_sparks != null)
	])

	if magazine == null or slide == null or trigger == null or chrono_rotor == null or chrono_hands == null:
		push_error("WPN002_FIRST_PERSON_HIERARCHY_INVALID: required weapon pivots were not found")
	if OS.get_environment("WPN002_RUN_SMOKE") == "1":
		call_deferred("_run_smoke_test")


func _process(delta: float) -> void:
	animation_clock += delta
	fire_cooldown = maxf(0.0, fire_cooldown - delta)

	var movement_strength := clampf(Vector2(velocity.x, velocity.z).length() / WALK_SPEED, 0.0, 1.0)
	var bob_offset := Vector3(
		sin(animation_clock * 8.8) * 0.007 * movement_strength,
		absf(cos(animation_clock * 17.6)) * 0.009 * movement_strength,
		0.0
	)
	weapon_mount.position = mount_home + bob_offset + recoil_offset
	weapon_mount.rotation = mount_rotation_home + recoil_rotation_offset

	if Input.is_action_pressed("wpn002_fire") or touch_fire_held:
		if fire_cooldown <= 0.0:
			_fire_weapon()

	if is_instance_valid(chrono_rotor):
		chrono_rotor.rotate_y(delta * 0.90)
	if is_instance_valid(chrono_hands):
		chrono_hands.rotate_y(delta * 0.10)
	if is_instance_valid(chrono_holo_ring):
		chrono_holo_ring.rotate_y(delta * -0.22)
	if is_instance_valid(chrono_holo_ticks):
		chrono_holo_ticks.rotate_y(delta * -0.22)
	if is_instance_valid(chrono_vortex):
		chrono_vortex.rotate_y(delta * 0.34)
	if is_instance_valid(chrono_sparks):
		chrono_sparks.rotate_y(delta * -0.46)


func _physics_process(delta: float) -> void:
	var input_vector := Input.get_vector("wpn002_move_left", "wpn002_move_right", "wpn002_move_forward", "wpn002_move_back")
	input_vector = (input_vector + touch_move_vector).limit_length(1.0)

	var forward := -global_transform.basis.z
	forward.y = 0.0
	forward = forward.normalized()
	var right := global_transform.basis.x
	right.y = 0.0
	right = right.normalized()
	var movement := (right * input_vector.x + forward * -input_vector.y).normalized()

	velocity.x = movement.x * WALK_SPEED
	velocity.z = movement.z * WALK_SPEED
	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	elif Input.is_action_just_pressed("wpn002_jump"):
		velocity.y = JUMP_SPEED
	else:
		velocity.y = 0.0
	move_and_slide()


func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
		if event.pressed:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		else:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_apply_look(event.relative, LOOK_SENSITIVITY)
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventScreenTouch:
		_handle_screen_touch(event)
	elif event is InputEventScreenDrag:
		_handle_screen_drag(event)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("wpn002_reload") and not event.is_echo():
		_begin_reload()


func _handle_screen_touch(event: InputEventScreenTouch) -> void:
	var viewport_size := get_viewport().get_visible_rect().size
	if event.pressed:
		if move_touch_id == -1 and event.position.x < viewport_size.x * 0.44 and event.position.y > viewport_size.y * 0.52:
			move_touch_id = event.index
			move_touch_origin = event.position
			touch_move_vector = Vector2.ZERO
			_update_joystick_visual()
		elif look_touch_id == -1 and not _touch_over_hud_buttons(event.position, viewport_size):
			look_touch_id = event.index
			look_touch_last = event.position
	else:
		if event.index == move_touch_id:
			move_touch_id = -1
			touch_move_vector = Vector2.ZERO
			_update_joystick_visual()
		if event.index == look_touch_id:
			look_touch_id = -1


func _handle_screen_drag(event: InputEventScreenDrag) -> void:
	if event.index == move_touch_id:
		var displacement := event.position - move_touch_origin
		touch_move_vector = Vector2(
			clampf(displacement.x / JOYSTICK_RADIUS, -1.0, 1.0),
			clampf(displacement.y / JOYSTICK_RADIUS, -1.0, 1.0)
		).limit_length(1.0)
		_update_joystick_visual()
	elif event.index == look_touch_id:
		_apply_look(event.relative, TOUCH_LOOK_SENSITIVITY)
		look_touch_last = event.position


func _touch_over_hud_buttons(position: Vector2, viewport_size: Vector2) -> bool:
	return position.x > viewport_size.x - 430.0 and position.y > viewport_size.y - 190.0


func _apply_look(relative: Vector2, sensitivity: float) -> void:
	rotation.y -= relative.x * sensitivity
	camera.rotation.x = clampf(camera.rotation.x - relative.y * sensitivity, deg_to_rad(-78.0), deg_to_rad(78.0))


func _update_joystick_visual() -> void:
	if not is_instance_valid(joystick_knob):
		return
	joystick_knob.position = Vector2(48.0, 48.0) + touch_move_vector * 40.0


func _bind_weapon_parts() -> void:
	weapon_model = _find_named_node(weapon, "Model") as Node3D
	if weapon_model == null:
		weapon_model = weapon

	magazine = _find_named_node(weapon_model, "Mag") as Node3D
	slide = _find_named_node(weapon_model, "Slide") as Node3D
	trigger = _find_named_node(weapon_model, "Trigger") as Node3D
	chrono_rotor = _find_named_node(weapon_model, "ChronoRotor") as Node3D
	chrono_hands = _find_named_node(weapon_model, "ChronoHands") as Node3D
	chrono_holo_ring = _find_named_node(weapon_model, "ChronoHoloRing") as Node3D
	chrono_holo_ticks = _find_named_node(weapon_model, "ChronoHoloTicks") as Node3D
	chrono_vortex = _find_named_node(weapon_model, "ChronoVortexArcs") as Node3D
	chrono_sparks = _find_named_node(weapon_model, "ChronoEnergySparks") as Node3D

	if magazine != null:
		magazine_home = magazine.position
	if slide != null:
		slide_home = slide.position
	if trigger != null:
		trigger_home = trigger.rotation


func _build_range_environment() -> void:
	var world := WorldEnvironment.new()
	world.name = "RangeEnvironment"
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.008, 0.016, 0.020, 1.0)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.34, 0.43, 0.40, 1.0)
	environment.ambient_light_energy = 0.78
	environment.glow_enabled = true
	environment.glow_intensity = 0.48
	environment.glow_bloom = 0.045
	environment.glow_hdr_threshold = 1.25
	world.environment = environment
	add_child(world)

	var key := DirectionalLight3D.new()
	key.name = "RangeKeyLight"
	key.rotation_degrees = Vector3(-38.0, -24.0, 0.0)
	key.light_color = Color(0.78, 0.94, 0.86, 1.0)
	key.light_energy = 1.25
	key.shadow_enabled = true
	add_child(key)

	var fill := OmniLight3D.new()
	fill.name = "EmeraldRangeFill"
	fill.position = Vector3(1.5, 3.0, -7.0)
	fill.light_color = Color(0.12, 0.85, 0.54, 1.0)
	fill.light_energy = 2.0
	fill.omni_range = 18.0
	add_child(fill)

	var floor_material := StandardMaterial3D.new()
	floor_material.albedo_color = Color(0.025, 0.041, 0.044, 1.0)
	floor_material.metallic = 0.36
	floor_material.roughness = 0.62
	var floor_body := StaticBody3D.new()
	floor_body.name = "RangeFloorCollision"
	floor_body.position = Vector3(0.0, -0.15, -16.0)
	add_child(floor_body)
	var floor_collision := CollisionShape3D.new()
	var floor_shape := BoxShape3D.new()
	floor_shape.size = Vector3(70.0, 0.30, 70.0)
	floor_collision.shape = floor_shape
	floor_body.add_child(floor_collision)

	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(70.0, 70.0)
	floor_mesh.material = floor_material
	var floor := MeshInstance3D.new()
	floor.name = "RangeFloor"
	floor.mesh = floor_mesh
	floor.position.y = 0.15
	floor_body.add_child(floor)


func _build_range_target() -> void:
	var target_body := StaticBody3D.new()
	target_body.name = "RangeTarget"
	target_body.position = Vector3(0.0, 1.48, -14.0)
	target_body.add_to_group("range_target")
	add_child(target_body)

	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.8, 1.8, 0.18)
	collision.shape = shape
	target_body.add_child(collision)

	var target_mesh := MeshInstance3D.new()
	target_mesh.name = "TargetMesh"
	var box := BoxMesh.new()
	box.size = shape.size
	target_mesh.mesh = box
	range_target_material = StandardMaterial3D.new()
	range_target_material.albedo_color = Color(0.11, 0.20, 0.18, 1.0)
	range_target_material.metallic = 0.74
	range_target_material.roughness = 0.30
	range_target_material.emission_enabled = true
	range_target_material.emission = Color(0.035, 0.30, 0.18, 1.0)
	range_target_material.emission_energy_multiplier = 0.65
	target_mesh.material_override = range_target_material
	target_body.add_child(target_mesh)
	range_target = target_mesh

	range_ray = RayCast3D.new()
	range_ray.name = "WeaponAimRay"
	range_ray.target_position = Vector3(0.0, 0.0, -40.0)
	range_ray.enabled = true
	range_ray.collide_with_areas = false
	range_ray.collide_with_bodies = true
	camera.add_child(range_ray)


func _build_muzzle_effect() -> void:
	var flash_parent: Node3D = weapon
	var muzzle_anchor := _find_named_node(weapon_model, "MuzzlePoint") as Node3D
	var flash_position := Vector3(-1.14, 0.0, 0.0)
	if muzzle_anchor != null:
		flash_parent = muzzle_anchor
		flash_position = Vector3.ZERO

	muzzle_flash = MeshInstance3D.new()
	muzzle_flash.name = "RuntimeMuzzleFlash"
	var flash_mesh := SphereMesh.new()
	flash_mesh.radius = 0.5
	flash_mesh.height = 1.0
	muzzle_flash.mesh = flash_mesh
	muzzle_flash.position = flash_position
	muzzle_flash.scale = Vector3(0.22, 0.11, 0.11)
	var flash_material := StandardMaterial3D.new()
	flash_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	flash_material.albedo_color = Color(0.52, 1.0, 0.76, 1.0)
	flash_material.emission_enabled = true
	flash_material.emission = Color(0.34, 1.0, 0.66, 1.0)
	flash_material.emission_energy_multiplier = 7.0
	muzzle_flash.material_override = flash_material
	muzzle_flash.visible = false
	flash_parent.add_child(muzzle_flash)

	muzzle_light = OmniLight3D.new()
	muzzle_light.name = "RuntimeMuzzleLight"
	muzzle_light.position = flash_position
	muzzle_light.light_color = Color(0.34, 1.0, 0.66, 1.0)
	muzzle_light.light_energy = 2.8
	muzzle_light.omni_range = 2.2
	muzzle_light.visible = false
	flash_parent.add_child(muzzle_light)


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	layer.name = "FirstPersonHUD"
	add_child(layer)

	var canvas := Control.new()
	canvas.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(canvas)

	var title := Label.new()
	title.position = Vector2(26.0, 22.0)
	title.size = Vector2(760.0, 34.0)
	title.text = "WPN-002  /  EMERALD CHRONOMETER  /  FIRST-PERSON TEST"
	title.add_theme_font_size_override("font_size", 18)
	canvas.add_child(title)

	ammo_label = Label.new()
	ammo_label.position = Vector2(28.0, 58.0)
	ammo_label.size = Vector2(720.0, 32.0)
	ammo_label.add_theme_font_size_override("font_size", 18)
	canvas.add_child(ammo_label)

	status_label = Label.new()
	status_label.position = Vector2(28.0, 91.0)
	status_label.size = Vector2(760.0, 30.0)
	status_label.text = "WASD MOVE   •   HOLD RIGHT MOUSE / DRAG RIGHT SIDE TO LOOK   •   F FIRE   •   R RELOAD"
	canvas.add_child(status_label)

	var reticle := Label.new()
	reticle.text = "+"
	reticle.add_theme_font_size_override("font_size", 28)
	reticle.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	reticle.position = Vector2(-11.0, -20.0)
	reticle.size = Vector2(24.0, 40.0)
	reticle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	reticle.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	canvas.add_child(reticle)

	fire_button = _make_hud_button(canvas, "FIRE", -206.0, -112.0, -24.0, -28.0)
	fire_button.button_down.connect(_set_touch_fire.bind(true))
	fire_button.button_up.connect(_set_touch_fire.bind(false))

	reload_button = _make_hud_button(canvas, "RELOAD", -410.0, -112.0, -228.0, -28.0)
	reload_button.pressed.connect(_begin_reload)

	var viewport_size := get_viewport().get_visible_rect().size
	joystick_base = Panel.new()
	joystick_base.name = "MoveJoystickBase"
	joystick_base.position = Vector2(28.0, viewport_size.y - 188.0)
	joystick_base.size = Vector2(150.0, 150.0)
	joystick_base.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var base_style := StyleBoxFlat.new()
	base_style.bg_color = Color(0.02, 0.10, 0.09, 0.42)
	base_style.border_color = Color(0.30, 0.88, 0.65, 0.72)
	base_style.set_border_width_all(2)
	base_style.set_corner_radius_all(75)
	joystick_base.add_theme_stylebox_override("panel", base_style)
	canvas.add_child(joystick_base)

	joystick_knob = Panel.new()
	joystick_knob.name = "MoveJoystickKnob"
	joystick_knob.position = Vector2(48.0, 48.0)
	joystick_knob.size = Vector2(54.0, 54.0)
	joystick_knob.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var knob_style := StyleBoxFlat.new()
	knob_style.bg_color = Color(0.19, 0.72, 0.50, 0.78)
	knob_style.border_color = Color(0.62, 1.0, 0.80, 0.9)
	knob_style.set_border_width_all(2)
	knob_style.set_corner_radius_all(27)
	joystick_knob.add_theme_stylebox_override("panel", knob_style)
	joystick_base.add_child(joystick_knob)


func _make_hud_button(parent: Control, text_value: String, left: float, top: float, right: float, bottom: float) -> Button:
	var button := Button.new()
	button.text = text_value
	button.anchor_left = 1.0
	button.anchor_top = 1.0
	button.anchor_right = 1.0
	button.anchor_bottom = 1.0
	button.offset_left = left
	button.offset_top = top
	button.offset_right = right
	button.offset_bottom = bottom
	button.add_theme_font_size_override("font_size", 20)
	button.focus_mode = Control.FOCUS_NONE
	parent.add_child(button)
	return button


func _register_input_actions() -> void:
	if not InputMap.has_action("wpn002_fire"):
		InputMap.add_action("wpn002_fire")
		var mouse_fire := InputEventMouseButton.new()
		mouse_fire.button_index = MOUSE_BUTTON_LEFT
		InputMap.action_add_event("wpn002_fire", mouse_fire)
		var keyboard_fire := InputEventKey.new()
		keyboard_fire.physical_keycode = KEY_F
		InputMap.action_add_event("wpn002_fire", keyboard_fire)

	if not InputMap.has_action("wpn002_reload"):
		InputMap.add_action("wpn002_reload")
		var keyboard_reload := InputEventKey.new()
		keyboard_reload.physical_keycode = KEY_R
		InputMap.action_add_event("wpn002_reload", keyboard_reload)

	_add_key_action("wpn002_move_forward", KEY_W)
	_add_key_action("wpn002_move_back", KEY_S)
	_add_key_action("wpn002_move_left", KEY_A)
	_add_key_action("wpn002_move_right", KEY_D)
	_add_key_action("wpn002_jump", KEY_SPACE)


func _add_key_action(action_name: String, keycode: Key) -> void:
	if not InputMap.has_action(action_name):
		InputMap.add_action(action_name)
	var key_event := InputEventKey.new()
	key_event.physical_keycode = keycode
	InputMap.action_add_event(action_name, key_event)


func _set_touch_fire(pressed: bool) -> void:
	touch_fire_held = pressed


func _fire_weapon() -> void:
	if reload_in_progress or fire_cooldown > 0.0:
		return
	if ammo_in_mag <= 0:
		status_label.text = "MAGAZINE EMPTY  •  PRESS R OR RELOAD"
		return

	ammo_in_mag -= 1
	shots_fired += 1
	fire_cooldown = FIRE_INTERVAL
	_update_hud()
	_show_muzzle_flash()
	_play_recoil()
	_play_bolt_and_trigger()

	if is_instance_valid(range_ray):
		range_ray.force_raycast_update()
		if range_ray.is_colliding():
			var collider := range_ray.get_collider()
			if collider is Node3D and (collider as Node3D).is_in_group("range_target"):
				hits_confirmed += 1
				_flash_range_target()
				status_label.text = "TARGET HIT  •  %d CONFIRMED" % hits_confirmed

	print("WPN002_FIRE=OK; SHOTS=%d; MAG=%d" % [shots_fired, ammo_in_mag])


func _show_muzzle_flash() -> void:
	muzzle_flash.visible = true
	muzzle_light.visible = true
	await get_tree().create_timer(0.055).timeout
	if is_instance_valid(muzzle_flash):
		muzzle_flash.visible = false
	if is_instance_valid(muzzle_light):
		muzzle_light.visible = false


func _play_recoil() -> void:
	if recoil_tween != null and recoil_tween.is_running():
		recoil_tween.kill()
	recoil_offset = Vector3.ZERO
	recoil_rotation_offset = Vector3.ZERO
	recoil_tween = create_tween()
	recoil_tween.set_parallel(true)
	recoil_tween.tween_property(self, "recoil_offset", Vector3(0.0, 0.0, 0.045), 0.045).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	recoil_tween.tween_property(self, "recoil_rotation_offset", Vector3(-0.055, 0.0, 0.0), 0.045).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	recoil_tween.chain().tween_property(self, "recoil_offset", Vector3.ZERO, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	recoil_tween.parallel().tween_property(self, "recoil_rotation_offset", Vector3.ZERO, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _play_bolt_and_trigger() -> void:
	if slide != null:
		var slide_tween := create_tween()
		slide_tween.tween_property(slide, "position", slide_home + Vector3(0.075, 0.0, 0.0), 0.045)
		slide_tween.tween_property(slide, "position", slide_home, 0.085)
	if trigger != null:
		var trigger_tween := create_tween()
		trigger_tween.tween_property(trigger, "rotation", trigger_home + Vector3(0.0, 0.0, -0.10), 0.045)
		trigger_tween.tween_property(trigger, "rotation", trigger_home, 0.075)


func _begin_reload() -> void:
	if reload_in_progress or ammo_in_mag >= MAG_CAPACITY or reserve_ammo <= 0:
		return

	var transfer := mini(MAG_CAPACITY - ammo_in_mag, reserve_ammo)
	if transfer <= 0:
		return

	reload_in_progress = true
	status_label.text = "RELOADING  •  MAGAZINE RELEASE / SEAT"
	_update_hud()

	var reload_tween := create_tween()
	if magazine != null:
		reload_tween.tween_property(magazine, "position", magazine_home + Vector3(0.0, -0.22, 0.045), RELOAD_SECONDS * 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		reload_tween.tween_interval(RELOAD_SECONDS * 0.22)
		reload_tween.tween_property(magazine, "position", magazine_home, RELOAD_SECONDS * 0.44).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		reload_tween.tween_interval(RELOAD_SECONDS)
	reload_tween.finished.connect(_complete_reload.bind(transfer))


func _complete_reload(transfer: int) -> void:
	ammo_in_mag += transfer
	reserve_ammo -= transfer
	reload_in_progress = false
	_update_hud()
	status_label.text = "RELOAD COMPLETE  •  %d IN MAGAZINE" % ammo_in_mag
	print("WPN002_RELOAD=OK; MAG=%d; RESERVE=%d" % [ammo_in_mag, reserve_ammo])


func _flash_range_target() -> void:
	if range_target_material == null:
		return
	var tween := create_tween()
	tween.tween_property(range_target_material, "emission_energy_multiplier", 3.0, 0.035)
	tween.tween_property(range_target_material, "emission_energy_multiplier", 0.65, 0.24)


func _update_hud() -> void:
	if is_instance_valid(ammo_label):
		ammo_label.text = "MAG  %02d / %02d     RESERVE  %03d     SHOTS  %03d     HITS  %03d" % [
			ammo_in_mag, MAG_CAPACITY, reserve_ammo, shots_fired, hits_confirmed
		]


func _run_smoke_test() -> void:
	await get_tree().process_frame
	if magazine == null or slide == null or trigger == null or chrono_rotor == null or chrono_hands == null:
		push_error("WPN002_FIRST_PERSON_HIERARCHY_INVALID")
		get_tree().quit(1)
		return

	var start_position := global_position
	touch_move_vector = Vector2(0.0, -1.0)
	await get_tree().create_timer(0.18).timeout
	touch_move_vector = Vector2.ZERO
	if global_position.z > start_position.z - 0.20:
		push_error("WPN002_FIRST_PERSON_MOVE_TEST_FAILED")
		get_tree().quit(1)
		return
	print("WPN002_MOVE=OK; DISTANCE=%.3f" % (start_position.z - global_position.z))

	var starting_ammo := ammo_in_mag
	_fire_weapon()
	if ammo_in_mag != starting_ammo - 1:
		push_error("WPN002_FIRST_PERSON_FIRE_TEST_FAILED")
		get_tree().quit(1)
		return

	_begin_reload()
	await get_tree().create_timer(RELOAD_SECONDS + 0.28).timeout
	if ammo_in_mag != MAG_CAPACITY or reload_in_progress or reserve_ammo != 89:
		push_error("WPN002_FIRST_PERSON_RELOAD_TEST_FAILED")
		get_tree().quit(1)
		return

	print("WPN002_FIRST_PERSON_TEST=OK; MOVE=OK; FIRE=OK; RELOAD=OK; MAG=%d; RESERVE=%d" % [ammo_in_mag, reserve_ammo])
	get_tree().quit(0)


func _find_named_node(node: Node, wanted_name: String) -> Node:
	if node == null:
		return null
	if node.name == wanted_name:
		return node
	for child in node.get_children():
		var found := _find_named_node(child, wanted_name)
		if found != null:
			return found
	return null


func _count_mesh_instances(node: Node) -> int:
	if node == null:
		return 0
	var count := 1 if node is MeshInstance3D else 0
	for child in node.get_children():
		count += _count_mesh_instances(child)
	return count
