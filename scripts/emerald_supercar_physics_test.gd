extends Node3D

## Deterministic headless regression checks for the imported Emerald Circuit car.
## Tests run against the same PackedScene and input actions as the playable drive scene.

@onready var vehicle: CharacterBody3D = $Vehicle
var _failures := 0


func _ready() -> void:
	await _wait_frames(3)
	var initial: Dictionary = vehicle.call("get_drive_test_snapshot") as Dictionary
	_check((initial.get("wheels", []) as Array).size() == 4, "four wheel pivots register")

	Input.action_press("vehicle_accelerate")
	await _wait_frames(90)
	Input.action_release("vehicle_accelerate")
	var accelerating: Dictionary = vehicle.call("get_drive_test_snapshot") as Dictionary
	_check(float(accelerating.get("speed", 0.0)) > 8.0, "forward acceleration", "speed=%.2f" % float(accelerating.get("speed", 0.0)))
	_check(_wheel_spin_is_active(accelerating), "all wheels spin under forward drive")

	var yaw_before_left := vehicle.rotation.y
	Input.action_press("vehicle_steer_left")
	await _wait_frames(38)
	Input.action_release("vehicle_steer_left")
	var left_turn: Dictionary = vehicle.call("get_drive_test_snapshot") as Dictionary
	var left_yaw_delta := wrapf(vehicle.rotation.y - yaw_before_left, -PI, PI)
	_check(float(left_turn.get("steering", 0.0)) < -0.80, "left input produces negative steering")
	_check(left_yaw_delta > 0.08, "left input yaws the car left", "yaw_delta=%.2f deg" % rad_to_deg(left_yaw_delta))
	_check(float(left_turn.get("body_roll_degrees", 0.0)) < -1.0, "left turn rolls body onto outside wheels")
	_check(_front_wheel_angle(left_turn, "Left") > 8.0 and _front_wheel_angle(left_turn, "Right") > 6.0, "front wheels steer left with Ackermann split")
	_check(_side_average_delta(left_turn, "Right") > 0.045, "right-side suspension compresses in left turn", "delta=%.3f" % _side_average_delta(left_turn, "Right"))
	_check(_side_average_delta(left_turn, "Left") < -0.020, "left-side suspension extends in left turn", "delta=%.3f" % _side_average_delta(left_turn, "Left"))

	await _wait_frames(48)
	var yaw_before_right := vehicle.rotation.y
	Input.action_press("vehicle_steer_right")
	await _wait_frames(38)
	Input.action_release("vehicle_steer_right")
	var right_turn: Dictionary = vehicle.call("get_drive_test_snapshot") as Dictionary
	var right_yaw_delta := wrapf(vehicle.rotation.y - yaw_before_right, -PI, PI)
	_check(float(right_turn.get("steering", 0.0)) > 0.80, "right input produces positive steering")
	_check(right_yaw_delta < -0.08, "right input yaws the car right", "yaw_delta=%.2f deg" % rad_to_deg(right_yaw_delta))
	_check(float(right_turn.get("body_roll_degrees", 0.0)) > 1.0, "right turn rolls body onto outside wheels")
	_check(_front_wheel_angle(right_turn, "Left") < -6.0 and _front_wheel_angle(right_turn, "Right") < -8.0, "front wheels steer right with Ackermann split")
	_check(_side_average_delta(right_turn, "Left") > 0.045, "left-side suspension compresses in right turn", "delta=%.3f" % _side_average_delta(right_turn, "Left"))
	_check(_side_average_delta(right_turn, "Right") < -0.020, "right-side suspension extends in right turn", "delta=%.3f" % _side_average_delta(right_turn, "Right"))

	await _wait_frames(48)
	var straightened: Dictionary = vehicle.call("get_drive_test_snapshot") as Dictionary
	_check(absf(float(straightened.get("body_roll_degrees", 99.0))) < 0.8, "body roll returns to centre")
	_check(absf(_side_average_delta(straightened, "Left")) < 0.025 and absf(_side_average_delta(straightened, "Right")) < 0.025, "suspension returns to rest")

	var speed_before_brake := float(straightened.get("speed", 0.0))
	Input.action_press("vehicle_brake")
	await _wait_frames(24)
	Input.action_release("vehicle_brake")
	var braking: Dictionary = vehicle.call("get_drive_test_snapshot") as Dictionary
	_check(float(braking.get("speed", 0.0)) < speed_before_brake - 3.0, "brakes reduce forward speed", "before=%.2f after=%.2f" % [speed_before_brake, float(braking.get("speed", 0.0))])

	Input.action_press("vehicle_reverse")
	await _wait_frames(78)
	Input.action_release("vehicle_reverse")
	var reversing: Dictionary = vehicle.call("get_drive_test_snapshot") as Dictionary
	_check(float(reversing.get("speed", 0.0)) < -3.0, "reverse reaches negative speed", "speed=%.2f" % float(reversing.get("speed", 0.0)))

	Input.action_press("vehicle_accelerate")
	await _wait_frames(180)
	Input.action_release("vehicle_accelerate")
	var capped: Dictionary = vehicle.call("get_drive_test_snapshot") as Dictionary
	_check(float(capped.get("speed", 0.0)) <= 24.05, "forward speed respects maximum", "speed=%.2f" % float(capped.get("speed", 0.0)))

	if _failures == 0:
		print("EMERALD_PHYSICS_TEST_PASS; checks=20")
		get_tree().quit(0)
	else:
		push_error("EMERALD_PHYSICS_TEST_FAIL; failures=%d" % _failures)
		get_tree().quit(1)


func _wait_frames(frame_count: int) -> void:
	for _frame in range(frame_count):
		await get_tree().physics_frame


func _check(condition: bool, label: String, details: String = "") -> void:
	if condition:
		print("PHYSICS_PASS: %s" % label)
	else:
		_failures += 1
		push_error("PHYSICS_FAIL: %s %s" % [label, details])


func _wheel_spin_is_active(snapshot: Dictionary) -> bool:
	var wheels: Array = snapshot.get("wheels", [])
	if wheels.size() != 4:
		return false
	for wheel_value in wheels:
		var wheel: Dictionary = wheel_value
		if absf(float(wheel.get("spin_radians", 0.0))) < 0.2:
			return false
	return true


func _front_wheel_angle(snapshot: Dictionary, side_name: String) -> float:
	for wheel_value in snapshot.get("wheels", []):
		var wheel: Dictionary = wheel_value
		if str(wheel.get("axle", "")) == "Front" and str(wheel.get("side", "")) == side_name:
			return float(wheel.get("steer_degrees", 0.0))
	return 0.0


func _side_average_delta(snapshot: Dictionary, side_name: String) -> float:
	var total := 0.0
	var count := 0
	for wheel_value in snapshot.get("wheels", []):
		var wheel: Dictionary = wheel_value
		if str(wheel.get("side", "")) == side_name:
			total += float(wheel.get("position_y_delta", 0.0))
			count += 1
	return total / float(count) if count > 0 else 0.0
