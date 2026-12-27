extends Node3D
## Animated magenta energy layer for the V18 Issue 10 soldier.
## Add as a child of the imported GLB root; the source mesh is not modified.

@export_range(0.0, 2.0, 0.05) var intensity: float = 1.0
@export_range(16, 256, 8) var particle_count: int = 112
@export var enable_rings: bool = true
@export var enable_shards: bool = true
@export var enable_sparks: bool = true

const MAGENTA := Color(1.0, 0.12, 0.68, 1.0)
const HOT_PINK := Color(1.0, 0.32, 0.86, 1.0)
const PALE_PINK := Color(1.0, 0.72, 0.96, 1.0)

var _clock: float = 0.0
var _rings: Array[MeshInstance3D] = []
var _ring_bases: Array[Vector3] = []
var _shards: Array[MeshInstance3D] = []
var _phases: Array[float] = []
var _shard_materials: Array[StandardMaterial3D] = []
var _lights: Array[OmniLight3D] = []
var _chest_panel: MeshInstance3D
var _visor_panel: MeshInstance3D

func _ready() -> void:
	_build_panels()
	if enable_rings:
		_build_rings()
	if enable_shards:
		_build_shards()
	if enable_sparks:
		_build_sparks()
	_build_lights()

func _process(delta: float) -> void:
	_clock += delta
	if is_instance_valid(_chest_panel):
		_chest_panel.scale.y = 1.0 + 0.025 * sin(_clock * 2.4)
	if is_instance_valid(_visor_panel):
		_visor_panel.scale.x = 1.0 + 0.035 * sin(_clock * 4.0)

	for i in range(_rings.size()):
		var ring := _rings[i]
		var speed: float = 0.34 if i == 0 else -0.48
		ring.rotation = _ring_bases[i] + Vector3(
			0.09 * sin(_clock * 0.8 + float(i)),
			_clock * speed,
			0.07 * cos(_clock * 0.65 + float(i))
		)

	for i in range(_shards.size()):
		var phase: float = _phases[i] + _clock * (0.55 + float(i % 3) * 0.12)
		var shell := _shell_point(phase)
		var rise: float = fposmod(_clock * 0.18 + float(i) / float(_shards.size()), 1.0)
		var fade_in: float = smoothstep(0.0, 0.13, rise)
		var fade_out: float = 1.0 - smoothstep(0.72, 1.0, rise)
		var visibility: float = clamp(fade_in * fade_out, 0.0, 1.0)
		_shards[i].position = Vector3(shell.x, -0.82 + rise * 1.92, shell.y)
		_shards[i].rotation = Vector3(
			_clock * (0.7 + float(i % 2) * 0.25),
			phase * 0.7,
			0.5 * sin(_clock * 1.4 + float(i))
		)
		_shards[i].scale = Vector3.ONE * (0.45 + 0.55 * visibility)
		var shard_color: Color = _shard_materials[i].albedo_color
		shard_color.a = 0.86 * visibility
		_shard_materials[i].albedo_color = shard_color



	for i in range(_lights.size()):
		var base_energy: float = 1.25 if i == 0 else 0.72
		_lights[i].light_energy = base_energy * intensity * (0.78 + 0.28 * sin(_clock * 3.0 + float(i) * 1.7))

func _build_panels() -> void:
	_chest_panel = MeshInstance3D.new()
	_chest_panel.name = "AnimatedChestCircuit"
	var chest := QuadMesh.new()
	chest.size = Vector2(0.54, 0.235)
	chest.material = _make_chest_material()
	_chest_panel.mesh = chest
	_chest_panel.position = Vector3(0.0, 0.235, 0.251)
	add_child(_chest_panel)

	_visor_panel = MeshInstance3D.new()
	_visor_panel.name = "AnimatedVisorSweep"
	var visor := QuadMesh.new()
	visor.size = Vector2(0.405, 0.075)
	visor.material = _make_visor_material()
	_visor_panel.mesh = visor
	_visor_panel.position = Vector3(0.0, 0.665, 0.251)
	add_child(_visor_panel)

func _make_chest_material() -> ShaderMaterial:
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
uniform vec4 energy_color : source_color = vec4(1.0, 0.12, 0.68, 1.0);
uniform float effect_strength = 1.0;
void fragment() {
    vec2 p = UV * 2.0 - 1.0;
    float edge = max(abs(p.x) / 0.94, abs(p.y) / 0.78);
    float frame = 1.0 - smoothstep(0.015, 0.055, abs(edge - 0.82));
    float diamond = 1.0 - smoothstep(0.018, 0.048, abs(abs(p.x) + abs(p.y) - 0.42));
    float rail_l = (1.0 - smoothstep(0.012, 0.035, abs(p.x + 0.72))) * step(0.18, abs(p.y));
    float rail_r = (1.0 - smoothstep(0.012, 0.035, abs(p.x - 0.72))) * step(0.18, abs(p.y));
    float cross_line = 1.0 - smoothstep(0.012, 0.035, abs(p.y + 0.02));
    float scan_y = fract(TIME * 0.24) * 2.0 - 1.0;
    float scan = 1.0 - smoothstep(0.0, 0.075, abs(p.y - scan_y));
    float pulse = 0.72 + 0.28 * sin(TIME * 3.2);
    float pattern = max(max(frame, diamond), max(max(rail_l, rail_r) * 0.65, cross_line * 0.24));
    pattern = max(pattern, scan * 0.65);
    ALBEDO = energy_color.rgb;
    EMISSION = energy_color.rgb * (1.2 + scan * 2.3) * pulse * effect_strength;
    ALPHA = clamp(pattern * pulse * 0.72 * effect_strength, 0.0, 0.82);
}
"""
	var material := ShaderMaterial.new()
	material.shader = shader
	material.set_shader_parameter("energy_color", MAGENTA)
	material.set_shader_parameter("effect_strength", intensity)
	return material

func _make_visor_material() -> ShaderMaterial:
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
uniform vec4 energy_color : source_color = vec4(1.0, 0.30, 0.88, 1.0);
uniform float effect_strength = 1.0;
void fragment() {
    vec2 p = UV * 2.0 - 1.0;
    float band = 1.0 - smoothstep(0.24, 0.52, abs(p.y));
    float sweep = 1.0 - smoothstep(0.0, 0.12, abs(UV.x - fract(TIME * 0.32)));
    float edge = 1.0 - smoothstep(0.02, 0.08, abs(abs(p.y) - 0.78));
    float pulse = 0.76 + 0.24 * sin(TIME * 4.4);
    float mask = max(band * 0.3, max(sweep * band, edge * 0.45));
    ALBEDO = energy_color.rgb;
    EMISSION = energy_color.rgb * (1.6 + sweep * 3.2) * pulse * effect_strength;
    ALPHA = clamp(mask * pulse * effect_strength, 0.0, 0.92);
}
"""
	var material := ShaderMaterial.new()
	material.shader = shader
	material.set_shader_parameter("energy_color", HOT_PINK)
	material.set_shader_parameter("effect_strength", intensity)
	return material

func _shell_point(angle: float) -> Vector2:
	# Rounded rectangular orbit sized beyond the V18 model's X/Z footprint.
	# At diagonal angles it still clears the armour's bounding-box corners.
	var c: float = cos(angle)
	var s: float = sin(angle)
	return Vector2(
		sign(c) * pow(abs(c), 0.5) * 0.86,
		sign(s) * pow(abs(s), 0.5) * 0.42
	)

func _build_rings() -> void:
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
uniform vec4 ring_color : source_color = vec4(1.0, 0.16, 0.75, 1.0);
void fragment() {
    float dash = step(0.25, fract(UV.x * 11.0 - TIME * 0.22));
    float shimmer = 0.62 + 0.38 * sin(TIME * 3.8 + UV.x * 32.0);
    float hot = 1.0 - smoothstep(0.0, 0.11, abs(fract(UV.x - TIME * 0.12) - 0.5));
    ALBEDO = ring_color.rgb;
    EMISSION = ring_color.rgb * (1.2 + hot * 2.6) * shimmer;
    ALPHA = dash * shimmer * 0.68;
}
"""
	var material := ShaderMaterial.new()
	material.shader = shader
	material.set_shader_parameter("ring_color", MAGENTA)

	for i in range(2):
		var ring := MeshInstance3D.new()
		ring.name = "OrbitingEnergyBand_%d" % i
		var torus := TorusMesh.new()
		# Both toruses lie horizontally in X/Z and clear the model footprint.
		torus.inner_radius = 0.895 if i == 0 else 0.785
		torus.outer_radius = 0.915 if i == 0 else 0.805
		torus.ring_segments = 128
		torus.pipe_rings = 10
		ring.mesh = torus
		ring.material_override = material
		ring.position.y = 0.40 if i == 0 else -0.28
		# TorusMesh is already horizontal (its normal is local Y).
		var base := Vector3(deg_to_rad(5.0 if i == 0 else -7.0), 0.0, deg_to_rad(8.0 if i == 0 else -11.0))
		ring.rotation = base
		_ring_bases.append(base)
		_rings.append(ring)
		add_child(ring)


func _build_shards() -> void:
	for i in range(14):
		var shard := MeshInstance3D.new()
		shard.name = "RisingCrystalShard_%02d" % i
		var mesh := BoxMesh.new()
		mesh.size = Vector3(0.026, 0.082, 0.026)
		shard.mesh = mesh
		var material := StandardMaterial3D.new()
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.albedo_color = Color(1.0, 0.32, 0.82, 0.0)
		material.emission_enabled = true
		material.emission = MAGENTA
		material.emission_energy_multiplier = 3.8
		material.roughness = 0.24
		shard.material_override = material
		_shards.append(shard)
		_shard_materials.append(material)
		_phases.append(TAU * float(i) / 14.0)
		add_child(shard)


func _build_sparks() -> void:
	var process_material := ParticleProcessMaterial.new()
	# Emit from a narrow cylindrical shell outside the soldier, not from a
	# volume that includes the chest, arms, or legs.
	process_material.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	process_material.emission_ring_axis = Vector3.UP
	process_material.emission_ring_height = 2.05
	process_material.emission_ring_radius = 0.86
	process_material.emission_ring_inner_radius = 0.78
	process_material.direction = Vector3(0.0, 1.0, 0.0)
	process_material.spread = 10.0
	process_material.initial_velocity_min = 0.12
	process_material.initial_velocity_max = 0.36
	process_material.gravity = Vector3(0.0, 0.06, 0.0)
	process_material.damping_min = 0.08
	process_material.damping_max = 0.24
	process_material.scale_min = 0.55
	process_material.scale_max = 1.2
	process_material.color = PALE_PINK

	var fade := Gradient.new()
	fade.set_color(0, Color(1.0, 0.18, 0.72, 0.92))
	fade.add_point(0.42, Color(1.0, 0.12, 0.68, 0.56))
	fade.set_color(1, Color(1.0, 0.10, 0.65, 0.0))
	var fade_texture := GradientTexture1D.new()
	fade_texture.gradient = fade
	process_material.color_ramp = fade_texture

	var spark_material := StandardMaterial3D.new()
	spark_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	spark_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	spark_material.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	spark_material.albedo_color = Color(1.0, 0.30, 0.82, 0.92)
	spark_material.emission_enabled = true
	spark_material.emission = HOT_PINK
	spark_material.emission_energy_multiplier = 4.5
	spark_material.use_particle_trails = true

	var spark_mesh := QuadMesh.new()
	spark_mesh.size = Vector2(0.022, 0.022)
	spark_mesh.material = spark_material

	var taper := Curve.new()
	taper.add_point(Vector2(0.0, 0.82))
	taper.add_point(Vector2(0.28, 0.58))
	taper.add_point(Vector2(0.68, 0.22))
	taper.add_point(Vector2(1.0, 0.0))
	var mist_trail := RibbonTrailMesh.new()
	mist_trail.shape = RibbonTrailMesh.SHAPE_FLAT
	mist_trail.sections = 14
	mist_trail.section_length = 0.045
	mist_trail.section_segments = 2
	mist_trail.size = 0.045
	mist_trail.curve = taper
	mist_trail.material = spark_material

	var sparks := GPUParticles3D.new()
	sparks.name = "RisingPinkSparksWithMistTails"
	sparks.amount = particle_count
	sparks.lifetime = 2.25
	sparks.explosiveness = 0.0
	sparks.randomness = 0.85
	sparks.emitting = true
	sparks.trail_enabled = true
	sparks.trail_lifetime = 0.78
	sparks.draw_passes = 2
	sparks.process_material = process_material
	sparks.draw_pass_1 = spark_mesh
	sparks.draw_pass_2 = mist_trail
	sparks.visibility_aabb = AABB(Vector3(-1.25, -1.25, -0.85), Vector3(2.5, 2.9, 1.7))
	add_child(sparks)


func _build_lights() -> void:
	var chest := OmniLight3D.new()
	chest.name = "PulsingChestCoreLight"
	chest.light_color = MAGENTA
	chest.light_energy = 1.25 * intensity
	chest.omni_range = 1.8
	chest.position = Vector3(0.0, 0.24, 0.31)
	chest.shadow_enabled = false
	_lights.append(chest)
	add_child(chest)

	var shoulders := OmniLight3D.new()
	shoulders.name = "CrystalShoulderGlow"
	shoulders.light_color = HOT_PINK
	shoulders.light_energy = 0.72 * intensity
	shoulders.omni_range = 1.25
	shoulders.position = Vector3(0.0, 0.48, 0.08)
	shoulders.shadow_enabled = false
	_lights.append(shoulders)
	add_child(shoulders)
