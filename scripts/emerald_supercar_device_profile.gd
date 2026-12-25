
extends "res://scripts/emerald_supercar_drive_test.gd"

## On-device frame-time and rendering profiler for the complete Emerald supercar.
## The HUD samples frame deltas continuously and only sorts its small rolling
## sample window once per second. It does not change the vehicle or VFX quality.

const SAMPLE_CAPACITY := 1200
const WARMUP_SECONDS := 60.0
const DRIVE_SECONDS := 300.0
const BOOST_SECONDS := 120.0
const COMPLETE_SECONDS := 600.0

var _frame_samples := PackedFloat32Array()
var _sample_cursor := 0
var _sample_count := 0
var _sample_sum_seconds := 0.0
var _session_frames := 0
var _session_seconds := 0.0
var _refresh_elapsed := 0.0
var _last_delta_seconds := 0.0

var _profile_label: Label
var _profile_status: Label
var _profile_started := false


func _ready() -> void:
	super._ready()
	_frame_samples.resize(SAMPLE_CAPACITY)
	_session_seconds = 0.0
	_build_profile_overlay()
	_refresh_profile_display()
	_profile_started = true
	print("EMERALD_DEVICE_PROFILE_READY; RENDERER=%s; GPU=%s" % [
		RenderingServer.get_current_rendering_method(),
		RenderingServer.get_video_adapter_name()
	])


func _process(delta: float) -> void:
	super._process(delta)
	if not _profile_started or delta <= 0.0:
		return
	_record_frame(delta)
	_refresh_elapsed += delta
	if _refresh_elapsed >= 1.0:
		_refresh_elapsed = fmod(_refresh_elapsed, 1.0)
		_refresh_profile_display()


func _record_frame(delta: float) -> void:
	var old_value := 0.0
	if _sample_count == SAMPLE_CAPACITY:
		old_value = _frame_samples[_sample_cursor]
	else:
		_sample_count += 1
	_frame_samples[_sample_cursor] = delta
	_sample_cursor = (_sample_cursor + 1) % SAMPLE_CAPACITY
	_sample_sum_seconds += delta - old_value
	_session_frames += 1
	_session_seconds += delta
	_last_delta_seconds = delta


func _rolling_percentile_frame_ms(percentile: float) -> float:
	if _sample_count <= 0:
		return 0.0
	var ordered: PackedFloat32Array = _frame_samples.slice(0, _sample_count)
	ordered.sort()
	var index := clampi(int(ceil(float(ordered.size()) * percentile)) - 1, 0, ordered.size() - 1)
	return ordered[index] * 1000.0


func _rolling_average_fps() -> float:
	if _sample_sum_seconds <= 0.0:
		return 0.0
	return float(_sample_count) / _sample_sum_seconds


func _session_average_fps() -> float:
	if _session_seconds <= 0.0:
		return 0.0
	return float(_session_frames) / _session_seconds


func _current_stage() -> String:
	if _session_seconds < WARMUP_SECONDS:
		return "1/4  WARM-UP — leave the car idle"
	if _session_seconds < WARMUP_SECONDS + DRIVE_SECONDS:
		return "2/4  DRIVE — steer, brake and accelerate"
	if _session_seconds < WARMUP_SECONDS + DRIVE_SECONDS + BOOST_SECONDS:
		return "3/4  BOOST — repeat bursts while driving"
	if _session_seconds < COMPLETE_SECONDS:
		return "4/4  COOL-DOWN — leave the car idle"
	return "COMPLETE — copy the profile report"


func _build_profile_overlay() -> void:
	var layer := CanvasLayer.new()
	layer.name = "DeviceProfileOverlay"
	layer.layer = 8
	add_child(layer)

	var panel := PanelContainer.new()
	panel.name = "ProfilePanel"
	panel.anchor_left = 1.0
	panel.anchor_right = 1.0
	panel.offset_left = -380.0
	panel.offset_right = -16.0
	panel.offset_top = 12.0
	panel.offset_bottom = 270.0
	var panel_style := StyleBoxFlat.new()
	panel_style.bg_color = Color(0.018, 0.040, 0.035, 0.93)
	panel_style.border_color = Color(0.12, 0.72, 0.46, 0.85)
	panel_style.set_border_width_all(1)
	panel_style.set_corner_radius_all(8)
	panel_style.content_margin_left = 12.0
	panel_style.content_margin_right = 12.0
	panel_style.content_margin_top = 9.0
	panel_style.content_margin_bottom = 9.0
	panel.add_theme_stylebox_override("panel", panel_style)
	layer.add_child(panel)

	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 4)
	panel.add_child(column)

	var heading := Label.new()
	heading.text = "EMERALD CIRCUIT  /  DEVICE PROFILE"
	heading.add_theme_font_size_override("font_size", 15)
	heading.add_theme_color_override("font_color", Color(0.48, 1.0, 0.74, 1.0))
	column.add_child(heading)

	_profile_label = Label.new()
	_profile_label.name = "ProfileMetrics"
	_profile_label.add_theme_font_size_override("font_size", 12)
	_profile_label.add_theme_color_override("font_color", Color(0.91, 0.96, 0.91, 1.0))
	_profile_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_profile_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.add_child(_profile_label)

	var stage_label := Label.new()
	stage_label.text = "10-MIN RUN: 1m idle  /  5m drive  /  2m boost  /  2m idle"
	stage_label.add_theme_font_size_override("font_size", 10)
	stage_label.add_theme_color_override("font_color", Color(0.48, 0.84, 0.68, 1.0))
	stage_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(stage_label)

	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 8)
	column.add_child(buttons)

	var copy_button := Button.new()
	copy_button.text = "COPY REPORT"
	copy_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	copy_button.custom_minimum_size = Vector2(0.0, 34.0)
	copy_button.pressed.connect(_copy_profile_report)
	buttons.add_child(copy_button)

	var reset_button := Button.new()
	reset_button.text = "RESET"
	reset_button.custom_minimum_size = Vector2(82.0, 34.0)
	reset_button.pressed.connect(_reset_profile)
	buttons.add_child(reset_button)

	_profile_status = Label.new()
	_profile_status.text = "Ready — start the 10-minute test."
	_profile_status.add_theme_font_size_override("font_size", 10)
	_profile_status.add_theme_color_override("font_color", Color(0.65, 0.82, 0.73, 1.0))
	column.add_child(_profile_status)


func _refresh_profile_display() -> void:
	if not is_instance_valid(_profile_label):
		return
	var fps_now := 1.0 / maxf(0.0001, _last_delta_seconds)
	var rolling_fps := _rolling_average_fps()
	var p95_ms := _rolling_percentile_frame_ms(0.95)
	var p99_ms := _rolling_percentile_frame_ms(0.99)
	var one_percent_low := 1000.0 / maxf(0.001, p99_ms)
	var cpu_ms := float(Performance.get_monitor(Performance.TIME_PROCESS)) * 1000.0
	var physics_ms := float(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)) * 1000.0
	var draw_calls := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	var objects := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME)
	var primitives := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
	var video_memory_mb := float(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)) / 1048576.0
	var viewport_size := get_viewport().get_visible_rect().size
	var memory_text := "n/a" if video_memory_mb <= 0.0 else "%.0f MB" % video_memory_mb
	_profile_label.text = (
		"TIME  %s   STAGE  %s\n" % [_format_clock(_session_seconds), _current_stage()] +
		"FPS  %.1f now  /  %.1f rolling  /  %.1f session avg\n" % [fps_now, rolling_fps, _session_average_fps()] +
		"1%% LOW  %.1f FPS    FRAME P95/P99  %.1f / %.1f ms\n" % [one_percent_low, p95_ms, p99_ms] +
		"CPU  %.1f ms    PHYSICS  %.1f ms\n" % [cpu_ms, physics_ms] +
		"DRAWS  %d    OBJECTS  %d\n" % [draw_calls, objects] +
		"PRIMITIVES  %d    VIDEO MEM  %s\n" % [primitives, memory_text] +
		"VIEWPORT  %d × %d    RENDERER  %s" % [int(viewport_size.x), int(viewport_size.y), RenderingServer.get_current_rendering_method()]
	)


func _make_profile_report() -> String:
	var fps_now := 1.0 / maxf(0.0001, _last_delta_seconds)
	var p95_ms := _rolling_percentile_frame_ms(0.95)
	var p99_ms := _rolling_percentile_frame_ms(0.99)
	var one_percent_low := 1000.0 / maxf(0.001, p99_ms)
	var video_memory_mb := float(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)) / 1048576.0
	var viewport_size := get_viewport().get_visible_rect().size
	var lines := PackedStringArray([
		"EMERALD CIRCUIT — ANDROID DEVICE PROFILE",
		"Device OS: %s" % OS.get_name(),
		"GPU: %s" % RenderingServer.get_video_adapter_name(),
		"Renderer: %s" % RenderingServer.get_current_rendering_method(),
		"Viewport: %d x %d" % [int(viewport_size.x), int(viewport_size.y)],
		"Session: %s" % _format_clock(_session_seconds),
		"Frames sampled: %d" % _session_frames,
		"Session average FPS: %.2f" % _session_average_fps(),
		"Rolling average FPS: %.2f" % _rolling_average_fps(),
		"Current FPS estimate: %.2f" % fps_now,
		"1 percent low FPS (rolling p99 frame time): %.2f" % one_percent_low,
		"Rolling p95 frame time ms: %.2f" % p95_ms,
		"Rolling p99 frame time ms: %.2f" % p99_ms,
		"Engine process ms: %.2f" % (float(Performance.get_monitor(Performance.TIME_PROCESS)) * 1000.0),
		"Physics process ms: %.2f" % (float(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)) * 1000.0),
		"Draw calls: %d" % RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		"Objects: %d" % RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME),
		"Primitives: %d" % RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
		"Video memory MB: %.1f" % video_memory_mb
	])
	return "\n".join(lines)


func _copy_profile_report() -> void:
	DisplayServer.clipboard_set(_make_profile_report())
	if is_instance_valid(_profile_status):
		_profile_status.text = "Copied. Paste the report into your chat."


func _reset_profile() -> void:
	_sample_cursor = 0
	_sample_count = 0
	_sample_sum_seconds = 0.0
	_session_frames = 0
	_session_seconds = 0.0
	_refresh_elapsed = 0.0
	_last_delta_seconds = 0.0
	if is_instance_valid(_profile_status):
		_profile_status.text = "Timer reset — begin the 10-minute test."
	_refresh_profile_display()


func _format_clock(seconds_value: float) -> String:
	var whole_seconds := maxi(0, int(seconds_value))
	return "%02d:%02d" % [int(whole_seconds / 60), whole_seconds % 60]
