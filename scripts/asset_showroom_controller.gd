extends Node3D

## Emerald Vault showroom. Assets are read from registry/ASSET_REGISTER.csv.
## Add a row with a valid PackedScene path to make a new asset browsable.

const CATALOG_PATH := "res://registry/ASSET_REGISTER.csv"
const INSTALL_RECORD_PATH := "user://asset_installations.cfg"
const EMERALD := Color(0.055, 0.48, 0.33, 1.0)
const GOLD := Color(0.88, 0.69, 0.275, 1.0)
const DARK := Color(0.018, 0.027, 0.031, 1.0)

var _catalogue: Array[Dictionary] = []
var _filtered_indices: Array[int] = []
var _selected_catalogue_index := -1
var _category_filter := "ALL"
var _camera: Camera3D
var _turntable: Node3D
var _asset_mount: Node3D
var _asset_instance: Node3D
var _zoom_slider: HSlider
var _category_picker: OptionButton
var _asset_list: VBoxContainer
var _asset_title: Label
var _asset_meta: Label
var _asset_description: Label
var _status_label: Label
var _file_location_button: Button
var _install_button: Button
var _test_button: Button
var _uninstall_button: Button
var _install_dialog: FileDialog
var _installation_records := ConfigFile.new()
var _touches: Dictionary = {}
var _touch_started_over_ui: Dictionary = {}
var _pinch_distance := 0.0
var _pinch_active := false
var _pinch_zoom_allowed := false
var _touch_drag := false
var _mouse_drag := false
var _mouse_drag_allowed := false
var _camera_target := Vector3(0.0, 1.0, 0.0)
var _camera_yaw := 0.72
var _camera_pitch := 0.20
var _camera_distance := 12.0
var _auto_rotate := true


func _ready() -> void:
	_installation_records.load(INSTALL_RECORD_PATH)
	_load_catalogue()
	_build_gallery()
	_build_hud()
	_refresh_catalogue()
	if not _filtered_indices.is_empty():
		_select_asset(0)
	else:
		_clear_asset_selection()
		_set_status("No registered assets yet")


func _process(delta: float) -> void:
	if _auto_rotate and is_instance_valid(_turntable):
		_turntable.rotation.y += delta * 0.11


func _load_catalogue() -> void:
	_catalogue.clear()
	if not FileAccess.file_exists(CATALOG_PATH):
		push_warning("Asset register not found: " + CATALOG_PATH)
		return
	var file := FileAccess.open(CATALOG_PATH, FileAccess.READ)
	if file == null:
		push_warning("Unable to read asset register.")
		return
	var header := file.get_csv_line()
	while not file.eof_reached():
		var row := file.get_csv_line()
		if row.size() < 4 or row[0].strip_edges().is_empty():
			continue
		var asset_path := row[3].strip_edges()
		if asset_path.is_empty():
			continue
		_catalogue.append({
			"id": row[0].strip_edges(),
			"category": row[1].strip_edges().to_upper(),
			"status": row[2].strip_edges(),
			"path": asset_path,
			"name": row[6].strip_edges() if row.size() > 6 else row[0].strip_edges(),
			"description": row[7].strip_edges() if row.size() > 7 else "Reusable workshop asset.",
			"install_files": row[8].strip_edges() if row.size() > 8 else "",
			"test_scene": row[9].strip_edges() if row.size() > 9 else ""
		})
	file.close()


func _build_gallery() -> void:
	var environment_node := WorldEnvironment.new()
	environment_node.name = "VaultEnvironment"
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.012, 0.020, 0.025, 1.0)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.28, 0.34, 0.32, 1.0)
	environment.ambient_light_energy = 0.72
	environment.glow_enabled = true
	environment.glow_intensity = 1.38
	environment.glow_strength = 0.78
	environment.glow_bloom = 0.075
	environment.glow_hdr_threshold = 0.88
	environment.set_glow_level(1, 0.82)
	environment.set_glow_level(2, 0.52)
	environment.set_glow_level(3, 0.22)
	environment_node.environment = environment
	add_child(environment_node)

	var key := DirectionalLight3D.new()
	key.name = "WarmVaultKey"
	key.rotation_degrees = Vector3(-38, -28, 0)
	key.light_color = Color(1.0, 0.83, 0.62, 1.0)
	key.light_energy = 1.4
	key.shadow_enabled = true
	add_child(key)

	var fill := OmniLight3D.new()
	fill.name = "CoolVaultFill"
	fill.position = Vector3(-4.0, 5.0, 3.5)
	fill.light_color = Color(0.57, 0.78, 0.72, 1.0)
	fill.light_energy = 1.1
	fill.omni_range = 13.0
	add_child(fill)

	var emerald_light := OmniLight3D.new()
	emerald_light.name = "EmeraldPodiumLight"
	emerald_light.position = Vector3(0.0, 1.1, 0.0)
	emerald_light.light_color = EMERALD
	emerald_light.light_energy = 1.6
	emerald_light.omni_range = 7.0
	add_child(emerald_light)

	var floor_material := _material(Color(0.055, 0.067, 0.071), 0.34, 0.48)
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(32.0, 32.0)
	floor_mesh.material = floor_material
	var floor := MeshInstance3D.new()
	floor.name = "VaultFloor"
	floor.position.y = -0.16
	floor.mesh = floor_mesh
	add_child(floor)

	# Seven-by-seven alternating tile groups use MultiMesh to keep the room inexpensive.
	for tile_variant in range(2):
		var tile_mesh := BoxMesh.new()
		tile_mesh.size = Vector3(1.10, 0.025, 1.10)
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.mesh = tile_mesh
		var transforms: Array[Transform3D] = []
		for x in range(12):
			for z in range(12):
				if (x + z) % 2 == tile_variant:
					var p := Vector3((float(x) - 5.5) * 1.12, -0.025, (float(z) - 5.5) * 1.12)
					transforms.append(Transform3D(Basis.IDENTITY, p))
		multi.instance_count = transforms.size()
		for i in range(transforms.size()):
			multi.set_instance_transform(i, transforms[i])
		var tiles := MultiMeshInstance3D.new()
		tiles.name = "CheckerTiles" + str(tile_variant)
		tiles.multimesh = multi
		tiles.material_override = _material(Color(0.07, 0.083, 0.086) if tile_variant == 0 else Color(0.105, 0.12, 0.12), 0.28, 0.42)
		add_child(tiles)

	# Dark room architecture with thin gold and emerald light bars.
	_add_box("RearVaultWall", Vector3(22, 7, 0.35), Vector3(0, 3.2, -8.8), "wall")
	_add_box("LeftVaultWall", Vector3(0.35, 7, 18), Vector3(-10.8, 3.2, 0), "wall")
	_add_box("RightVaultWall", Vector3(0.35, 7, 18), Vector3(10.8, 3.2, 0), "wall")
	for x in [-7.5, -5.0, 5.0, 7.5]:
		_add_box("WallGoldInlay", Vector3(0.035, 5.8, 0.05), Vector3(x, 3.2, -8.58), "gold")
		_add_box("WallEmeraldLight", Vector3(0.06, 2.7, 0.06), Vector3(x, 2.2, -8.48), "emerald")
	_add_box("VaultHeaderRail", Vector3(18, 0.12, 0.12), Vector3(0, 6.15, -8.45), "gold")

	# The vehicle turntable is separate from the room. The asset itself sits on its centre.
	_turntable = Node3D.new()
	_turntable.name = "RotatingAssetTurntable"
	add_child(_turntable)
	_add_cylinder(_turntable, "PodiumBase", 4.25, 0.38, Vector3(0, 0.12, 0), "podium")
	_add_cylinder(_turntable, "PodiumTop", 3.95, 0.16, Vector3(0, 0.38, 0), "podium_top")
	_add_torus(_turntable, "GoldPodiumRing", 4.08, 0.035, Vector3(0, 0.48, 0), "gold")
	_add_torus(_turntable, "EmeraldPodiumRing", 3.88, 0.022, Vector3(0, 0.49, 0), "emerald")
	_asset_mount = Node3D.new()
	_asset_mount.name = "AssetMount"
	_asset_mount.position.y = 0.49
	_turntable.add_child(_asset_mount)

	_camera = Camera3D.new()
	_camera.name = "ShowroomCamera"
	_camera.fov = 39.0
	_camera.near = 0.05
	_camera.far = 100.0
	add_child(_camera)
	_camera.current = true
	_apply_camera()


func _material(color: Color, metallic: float, roughness: float) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.metallic = metallic
	material.roughness = roughness
	return material


func _add_box(node_name: String, size: Vector3, position_value: Vector3, material_key: String) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = _gallery_material(material_key)
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.position = position_value
	add_child(instance)


func _add_cylinder(parent: Node3D, node_name: String, radius: float, height: float, position_value: Vector3, material_key: String) -> void:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = 80
	mesh.material = _gallery_material(material_key)
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.position = position_value
	parent.add_child(instance)


func _add_torus(parent: Node3D, node_name: String, radius: float, tube: float, position_value: Vector3, material_key: String) -> void:
	var mesh := TorusMesh.new()
	mesh.inner_radius = radius - tube
	mesh.outer_radius = radius + tube
	mesh.rings = 96
	mesh.ring_segments = 12
	mesh.material = _gallery_material(material_key)
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.position = position_value
	parent.add_child(instance)


func _gallery_material(key: String) -> StandardMaterial3D:
	match key:
		"wall":
			return _material(Color(0.025, 0.039, 0.043), 0.46, 0.38)
		"podium":
			return _material(Color(0.045, 0.060, 0.062), 0.62, 0.32)
		"podium_top":
			return _material(Color(0.09, 0.12, 0.12), 0.48, 0.28)
		"gold":
			return _material(GOLD, 0.86, 0.22)
		"emerald":
			return _emissive_material(Color(0.05, 0.78, 0.48), 2.8)
		_:
			return _material(Color(0.06, 0.07, 0.08), 0.25, 0.5)


func _emissive_material(color: Color, power: float) -> StandardMaterial3D:
	var material := _material(color, 0.12, 0.24)
	material.emission_enabled = true
	material.emission = color
	material.emission_energy_multiplier = power
	return material


func _build_hud() -> void:
	var canvas := CanvasLayer.new()
	canvas.name = "EmeraldVaultHUD"
	canvas.layer = 5
	add_child(canvas)
	var root := Control.new()
	root.name = "HUDRoot"
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_PASS
	canvas.add_child(root)

	var header := PanelContainer.new()
	header.anchor_left = 0.02
	header.anchor_top = 0.02
	header.anchor_right = 0.98
	header.anchor_bottom = 0.115
	_style_panel(header)
	root.add_child(header)
	var header_row := HBoxContainer.new()
	header_row.add_theme_constant_override("separation", 14)
	header.add_child(header_row)
	var title := Label.new()
	title.text = "EMERALD VAULT     /     ASSET SHOWROOM"
	title.add_theme_font_size_override("font_size", 20)
	title.add_theme_color_override("font_color", GOLD)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header_row.add_child(title)
	var hint := Label.new()
	hint.text = "DRAG TO ORBIT   •   PINCH TO ZOOM"
	hint.add_theme_font_size_override("font_size", 12)
	hint.add_theme_color_override("font_color", Color(0.62, 0.83, 0.75))
	header_row.add_child(hint)

	var left := PanelContainer.new()
	left.anchor_left = 0.02
	left.anchor_top = 0.145
	left.anchor_right = 0.225
	left.anchor_bottom = 0.755
	_style_panel(left)
	root.add_child(left)
	var left_column := VBoxContainer.new()
	left_column.add_theme_constant_override("separation", 8)
	left.add_child(left_column)
	var library_title := Label.new()
	library_title.text = "ASSET LIBRARY"
	library_title.add_theme_color_override("font_color", GOLD)
	library_title.add_theme_font_size_override("font_size", 15)
	left_column.add_child(library_title)
	_category_picker = OptionButton.new()
	_category_picker.add_item("ALL ASSETS")
	_category_picker.add_item("VEHICLES")
	_category_picker.add_item("WEAPONS")
	_category_picker.add_item("CHARACTERS")
	_category_picker.add_item("PROPS")
	_category_picker.add_item("ENVIRONMENTS")
	_category_picker.add_item("VFX")
	_category_picker.item_selected.connect(_on_category_selected)
	left_column.add_child(_category_picker)
	var refresh_button := Button.new()
	refresh_button.text = "REFRESH CATALOGUE"
	refresh_button.custom_minimum_size.y = 32.0
	refresh_button.pressed.connect(_refresh_from_register)
	left_column.add_child(refresh_button)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_column.add_child(scroll)
	_asset_list = VBoxContainer.new()
	_asset_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_asset_list.add_theme_constant_override("separation", 6)
	scroll.add_child(_asset_list)

	var right := PanelContainer.new()
	right.anchor_left = 0.775
	right.anchor_top = 0.145
	right.anchor_right = 0.98
	right.anchor_bottom = 0.755
	_style_panel(right)
	root.add_child(right)
	var details := VBoxContainer.new()
	details.add_theme_constant_override("separation", 10)
	right.add_child(details)
	var details_header := Label.new()
	details_header.text = "ASSET DETAILS"
	details_header.add_theme_color_override("font_color", GOLD)
	details_header.add_theme_font_size_override("font_size", 15)
	details.add_child(details_header)
	_asset_title = Label.new()
	_asset_title.text = "Select an asset"
	_asset_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_asset_title.add_theme_color_override("font_color", Color(0.88, 1.0, 0.93))
	_asset_title.add_theme_font_size_override("font_size", 18)
	details.add_child(_asset_title)
	_asset_meta = Label.new()
	_asset_meta.text = "CATALOGUE"
	_asset_meta.add_theme_color_override("font_color", GOLD)
	_asset_meta.add_theme_font_size_override("font_size", 12)
	details.add_child(_asset_meta)
	_asset_description = Label.new()
	_asset_description.text = "Choose an asset from the library."
	_asset_description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_asset_description.add_theme_color_override("font_color", Color(0.72, 0.82, 0.78))
	_asset_description.size_flags_vertical = Control.SIZE_EXPAND_FILL
	details.add_child(_asset_description)

	var actions_title := Label.new()
	actions_title.text = "FILE ACTIONS"
	actions_title.add_theme_color_override("font_color", GOLD)
	actions_title.add_theme_font_size_override("font_size", 13)
	details.add_child(actions_title)

	_file_location_button = Button.new()
	_file_location_button.text = "OPEN FILE LOCATION"
	_file_location_button.custom_minimum_size.y = 36.0
	_file_location_button.pressed.connect(_open_selected_file_location)
	details.add_child(_file_location_button)

	_install_button = Button.new()
	_install_button.text = "INSTALL TO GODOT PROJECT"
	_install_button.custom_minimum_size.y = 40.0
	_install_button.pressed.connect(_prompt_install)
	details.add_child(_install_button)

	_test_button = Button.new()
	_test_button.text = "TEST ASSET"
	_test_button.custom_minimum_size.y = 40.0
	_test_button.pressed.connect(_test_selected_asset)
	details.add_child(_test_button)

	_uninstall_button = Button.new()
	_uninstall_button.text = "UNINSTALL FROM PROJECT"
	_uninstall_button.custom_minimum_size.y = 36.0
	_uninstall_button.pressed.connect(_uninstall_selected_asset)
	details.add_child(_uninstall_button)

	_status_label = Label.new()
	_status_label.text = "SHOWROOM READY"
	_status_label.add_theme_color_override("font_color", Color(0.36, 0.95, 0.68))
	details.add_child(_status_label)

	var controls := PanelContainer.new()
	controls.anchor_left = 0.24
	controls.anchor_top = 0.79
	controls.anchor_right = 0.76
	controls.anchor_bottom = 0.975
	_style_panel(controls)
	root.add_child(controls)
	var controls_column := VBoxContainer.new()
	controls_column.add_theme_constant_override("separation", 5)
	controls.add_child(controls_column)
	var view_row := HBoxContainer.new()
	view_row.add_theme_constant_override("separation", 8)
	controls_column.add_child(view_row)
	_add_view_button(view_row, "FRONT", _view_front)
	_add_view_button(view_row, "SHOWCASE", _view_showcase)
	_add_view_button(view_row, "REAR", _view_rear)
	_add_view_button(view_row, "RESET", _reset_view)
	var zoom_row := HBoxContainer.new()
	controls_column.add_child(zoom_row)
	var zoom_label := Label.new()
	zoom_label.text = "ZOOM"
	zoom_label.add_theme_color_override("font_color", GOLD)
	zoom_row.add_child(zoom_label)
	_zoom_slider = HSlider.new()
	_zoom_slider.min_value = 7.0
	_zoom_slider.max_value = 19.0
	_zoom_slider.step = 0.1
	_zoom_slider.value = _camera_distance
	_zoom_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_zoom_slider.value_changed.connect(_on_zoom_changed)
	zoom_row.add_child(_zoom_slider)
	var rotate_toggle := CheckButton.new()
	rotate_toggle.text = "AUTO ROTATE"
	rotate_toggle.button_pressed = true
	rotate_toggle.add_theme_color_override("font_color", Color(0.55, 1.0, 0.76))
	rotate_toggle.toggled.connect(func(enabled: bool) -> void: _auto_rotate = enabled)
	zoom_row.add_child(rotate_toggle)


func _style_panel(panel: PanelContainer) -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.012, 0.038, 0.036, 0.91)
	style.border_color = Color(GOLD.r, GOLD.g, GOLD.b, 0.88)
	style.set_border_width_all(2)
	style.set_corner_radius_all(12)
	style.content_margin_left = 12.0
	style.content_margin_right = 12.0
	style.content_margin_top = 9.0
	style.content_margin_bottom = 9.0
	panel.add_theme_stylebox_override("panel", style)


func _add_view_button(parent: HBoxContainer, caption: String, callback: Callable) -> void:
	var button := Button.new()
	button.text = caption
	button.custom_minimum_size = Vector2(92.0, 32.0)
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.add_theme_font_size_override("font_size", 12)
	button.pressed.connect(callback)
	parent.add_child(button)


func _refresh_from_register() -> void:
	_load_catalogue()
	_refresh_catalogue()
	if not _filtered_indices.is_empty():
		_select_asset(0)
	else:
		_clear_asset_selection()
		_set_status("CATALOGUE REFRESHED")


func _refresh_catalogue() -> void:
	if not is_instance_valid(_asset_list):
		return
	for child in _asset_list.get_children():
		child.queue_free()
	_filtered_indices.clear()
	var filter_text := _category_filter.to_upper()
	for i in range(_catalogue.size()):
		var entry: Dictionary = _catalogue[i]
		if filter_text != "ALL" and str(entry["category"]) != filter_text:
			continue
		_filtered_indices.append(i)
		var button := Button.new()
		button.text = str(entry["name"]) + "\n" + str(entry["id"]) + "   •   " + str(entry["status"]).to_upper()
		button.custom_minimum_size.y = 58.0
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.add_theme_font_size_override("font_size", 12)
		button.add_theme_color_override("font_color", Color(0.83, 0.94, 0.88))
		button.pressed.connect(_select_asset.bind(_filtered_indices.size() - 1))
		_asset_list.add_child(button)
	if _filtered_indices.is_empty():
		var empty := Label.new()
		empty.text = "No assets in this category yet. New registered assets appear here automatically."
		empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		empty.add_theme_color_override("font_color", Color(0.69, 0.79, 0.74))
		_asset_list.add_child(empty)


func _on_category_selected(index: int) -> void:
	var category_label := _category_picker.get_item_text(index).to_upper()
	var category_map := {
		"ALL ASSETS": "ALL",
		"VEHICLES": "VEHICLE",
		"WEAPONS": "WEAPON",
		"CHARACTERS": "CHARACTER",
		"PROPS": "PROP",
		"ENVIRONMENTS": "ENVIRONMENT",
		"VFX": "VFX"
	}
	_category_filter = str(category_map.get(category_label, "ALL"))
	_refresh_catalogue()
	if not _filtered_indices.is_empty():
		_select_asset(0)
	else:
		if is_instance_valid(_asset_instance):
			_asset_mount.remove_child(_asset_instance)
			_asset_instance.queue_free()
		_asset_instance = null
		_asset_title.text = "No assets in this category"
		_asset_meta.text = "EMPTY CATEGORY"
		_asset_description.text = "Add a registered scene to the asset register and it will appear here."
		_clear_asset_selection()
		_set_status("CATEGORY EMPTY")


func _clear_asset_selection() -> void:
	_selected_catalogue_index = -1
	_file_location_button.disabled = true
	_install_button.disabled = true
	_test_button.disabled = true
	_uninstall_button.disabled = true


func _select_asset(filtered_index: int) -> void:
	if filtered_index < 0 or filtered_index >= _filtered_indices.size():
		return
	var catalogue_index := _filtered_indices[filtered_index]
	var entry: Dictionary = _catalogue[catalogue_index]
	if is_instance_valid(_asset_instance):
		_asset_mount.remove_child(_asset_instance)
		_asset_instance.queue_free()
	_asset_instance = null
	var packed := load(str(entry["path"])) as PackedScene
	if packed == null:
		_set_status("Unable to load " + str(entry["path"]))
		return
	_asset_instance = packed.instantiate() as Node3D
	if _asset_instance == null:
		_set_status("Asset root must be a Node3D scene.")
		return
	_asset_instance.name = "ShowroomAsset_" + str(entry["id"])
	_asset_mount.add_child(_asset_instance)
	_asset_title.text = str(entry["name"])
	_asset_meta.text = str(entry["id"]) + "   /   " + str(entry["category"]) + "   /   " + str(entry["status"]).to_upper()
	_asset_description.text = str(entry["description"])
	_selected_catalogue_index = catalogue_index
	_file_location_button.disabled = false
	_install_button.disabled = str(entry["install_files"]).is_empty()
	_test_button.disabled = str(entry["test_scene"]).is_empty()
	_uninstall_button.disabled = not _installation_records.has_section(str(entry["id"]))
	_set_status("DISPLAYING  •  " + str(entry["id"]))
	_reset_view()


func _set_status(message: String) -> void:
	if is_instance_valid(_status_label):
		_status_label.text = message




func _selected_asset_entry() -> Dictionary:
	if _selected_catalogue_index < 0 or _selected_catalogue_index >= _catalogue.size():
		return {}
	return _catalogue[_selected_catalogue_index]


func _open_selected_file_location() -> void:
	var entry := _selected_asset_entry()
	if entry.is_empty():
		_set_status("Select an asset first")
		return
	var scene_path := str(entry["path"])
	var folder_path := ProjectSettings.globalize_path(scene_path.get_base_dir())
	DisplayServer.clipboard_set(folder_path)
	var error := OS.shell_open(folder_path)
	if error == OK:
		_set_status("OPENED FILE LOCATION • PATH COPIED")
	else:
		_set_status("FOLDER PATH COPIED: " + folder_path)


func _prompt_install() -> void:
	var entry := _selected_asset_entry()
	if entry.is_empty():
		_set_status("Select an asset first")
		return
	_install_dialog = FileDialog.new()
	_install_dialog.title = "Select the destination Godot project's project.godot"
	_install_dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	_install_dialog.access = FileDialog.ACCESS_FILESYSTEM
	_install_dialog.add_filter("project.godot", "Godot project file")
	_install_dialog.file_selected.connect(_install_selected_asset)
	get_tree().root.add_child(_install_dialog)
	_install_dialog.popup_centered(Vector2i(820, 560))


func _install_selected_asset(project_file_path: String) -> void:
	var entry := _selected_asset_entry()
	if entry.is_empty():
		_set_status("No selected asset")
		return
	if project_file_path.get_file() != "project.godot" or not FileAccess.file_exists(project_file_path):
		_set_status("Choose the destination project's project.godot")
		return
	var destination_root := project_file_path.get_base_dir()
	var relative_files := str(entry["install_files"]).split(";", false)
	if relative_files.is_empty():
		_set_status("This asset has no install manifest")
		return

	# Preflight every path before creating anything in the destination project.
	for relative_path in relative_files:
		var clean_path := str(relative_path).strip_edges()
		if clean_path.is_empty() or clean_path.begins_with("/") or clean_path.contains(".."):
			_set_status("Unsafe path in asset install manifest")
			return
		var source_path := ProjectSettings.globalize_path("res://" + clean_path)
		var target_path := destination_root.path_join(clean_path)
		if not FileAccess.file_exists(source_path):
			_set_status("Missing source file: " + clean_path)
			return
		if FileAccess.file_exists(target_path):
			_set_status("Install stopped: destination already contains " + clean_path)
			return

	var copied: PackedStringArray = []
	var hashes: Dictionary = {}
	for relative_path in relative_files:
		var clean_path := str(relative_path).strip_edges()
		var source_path := ProjectSettings.globalize_path("res://" + clean_path)
		var target_path := destination_root.path_join(clean_path)
		var make_error := DirAccess.make_dir_recursive_absolute(target_path.get_base_dir())
		if make_error != OK and make_error != ERR_ALREADY_EXISTS:
			_rollback_install_files(destination_root, copied)
			_set_status("Cannot create destination folder: " + target_path.get_base_dir())
			return
		var target_file := FileAccess.open(target_path, FileAccess.WRITE)
		if target_file == null:
			_rollback_install_files(destination_root, copied)
			_set_status("Cannot write destination file: " + clean_path)
			return
		target_file.store_buffer(FileAccess.get_file_as_bytes(source_path))
		target_file.close()
		copied.append(clean_path)
		hashes[clean_path] = FileAccess.get_sha256(target_path)

	var section := str(entry["id"])
	_installation_records.set_value(section, "destination_root", destination_root)
	_installation_records.set_value(section, "files", copied)
	_installation_records.set_value(section, "hashes", hashes)
	var save_error := _installation_records.save(INSTALL_RECORD_PATH)
	if save_error != OK:
		_rollback_install_files(destination_root, copied)
		_installation_records.erase_section(section)
		_set_status("Install record failed; copied files were rolled back")
		return
	_uninstall_button.disabled = false
	_set_status("INSTALLED " + section + " INTO " + destination_root)


func _rollback_install_files(destination_root: String, relative_files: PackedStringArray) -> void:
	for relative_path in relative_files:
		DirAccess.remove_absolute(destination_root.path_join(str(relative_path)))


func _test_selected_asset() -> void:
	var entry := _selected_asset_entry()
	if entry.is_empty():
		_set_status("Select an asset first")
		return
	var test_scene := str(entry["test_scene"])
	if test_scene.is_empty() or not ResourceLoader.exists(test_scene):
		_set_status("No test scene registered for this asset")
		return
	var error := get_tree().change_scene_to_file(test_scene)
	if error != OK:
		_set_status("Could not open test scene: " + str(error))


func _uninstall_selected_asset() -> void:
	var entry := _selected_asset_entry()
	if entry.is_empty():
		_set_status("Select an asset first")
		return
	var section := str(entry["id"])
	if not _installation_records.has_section(section):
		_set_status("This asset has no tracked installation")
		return
	var destination_root := str(_installation_records.get_value(section, "destination_root", ""))
	var files: PackedStringArray = _installation_records.get_value(section, "files", PackedStringArray())
	var hashes: Dictionary = _installation_records.get_value(section, "hashes", {})
	var removed := 0
	var preserved := 0
	for relative_path in files:
		var target_path := destination_root.path_join(str(relative_path))
		if not FileAccess.file_exists(target_path):
			continue
		var expected_hash := str(hashes.get(str(relative_path), ""))
		if expected_hash.is_empty() or FileAccess.get_sha256(target_path) != expected_hash:
			preserved += 1
			continue
		var remove_error := DirAccess.remove_absolute(target_path)
		if remove_error == OK:
			removed += 1
	_installation_records.erase_section(section)
	var save_error := _installation_records.save(INSTALL_RECORD_PATH)
	_uninstall_button.disabled = true
	if save_error != OK:
		_set_status("Removed " + str(removed) + "; install record save failed")
	elif preserved > 0:
		_set_status("REMOVED " + str(removed) + " • PRESERVED MODIFIED FILES " + str(preserved))
	else:
		_set_status("UNINSTALLED " + section + " • REMOVED " + str(removed) + " FILES")

func _view_front() -> void:
	_camera_yaw = 0.0
	_camera_pitch = 0.08
	_apply_camera()


func _view_showcase() -> void:
	_camera_yaw = 0.72
	_camera_pitch = 0.20
	_apply_camera()


func _view_rear() -> void:
	_camera_yaw = PI
	_camera_pitch = 0.08
	_apply_camera()


func _reset_view() -> void:
	_camera_distance = 12.0
	_camera_yaw = 0.72
	_camera_pitch = 0.20
	if is_instance_valid(_zoom_slider):
		_zoom_slider.set_value_no_signal(_camera_distance)
	_apply_camera()


func _on_zoom_changed(value: float) -> void:
	_camera_distance = value
	_apply_camera()


func _apply_camera() -> void:
	if not is_instance_valid(_camera):
		return
	var horizontal := cos(_camera_pitch) * _camera_distance
	_camera.global_position = _camera_target + Vector3(sin(_camera_yaw) * horizontal, sin(_camera_pitch) * _camera_distance, cos(_camera_yaw) * horizontal)
	_camera.look_at(_camera_target, Vector3.UP)


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed:
			var started_over_ui := _is_over_interactive_ui(touch.position)
			_touches[touch.index] = touch.position
			_touch_started_over_ui[touch.index] = started_over_ui
			if _touches.size() == 1:
				_touch_drag = not started_over_ui
				_pinch_active = false
				_pinch_zoom_allowed = false
				_pinch_distance = 0.0
			elif _touches.size() >= 2:
				# A two-finger gesture switches permanently to pinch mode until
				# every finger lifts; the remaining finger must not resume orbit.
				_touch_drag = false
				_pinch_active = true
				_pinch_zoom_allowed = not _touch_started_over_ui.values().has(true)
				_pinch_distance = _current_pinch_distance() if _pinch_zoom_allowed else 0.0
		else:
			_touches.erase(touch.index)
			_touch_started_over_ui.erase(touch.index)
			if _touches.size() < 2:
				_pinch_distance = 0.0
			if _touches.is_empty():
				_touch_drag = false
				_pinch_active = false
				_pinch_zoom_allowed = false
	elif event is InputEventScreenDrag:
		var drag := event as InputEventScreenDrag
		if _touches.has(drag.index):
			_touches[drag.index] = drag.position
		if _touches.size() >= 2:
			_touch_drag = false
			_pinch_active = true
			if _pinch_zoom_allowed:
				var current_distance := _current_pinch_distance()
				if _pinch_distance > 0.0 and current_distance > 0.0:
					_camera_distance = clampf(_camera_distance * _pinch_distance / current_distance, 7.0, 19.0)
					if is_instance_valid(_zoom_slider):
						_zoom_slider.set_value_no_signal(_camera_distance)
					_apply_camera()
				_pinch_distance = current_distance
		elif _touches.size() == 1 and _touch_drag and not _pinch_active:
			_camera_yaw -= drag.relative.x * 0.006
			_camera_pitch = clampf(_camera_pitch + drag.relative.y * 0.004, 0.04, 0.78)
			_apply_camera()
	elif event is InputEventMouseButton:
		var mouse_button := event as InputEventMouseButton
		# Android can synthesize mouse events from the same touch. Ignore those
		# duplicates; the original screen-touch event is already processed above.
		if mouse_button.device == InputEvent.DEVICE_ID_EMULATION:
			return
		if mouse_button.button_index == MOUSE_BUTTON_LEFT:
			_mouse_drag = mouse_button.pressed
			_mouse_drag_allowed = mouse_button.pressed and _touches.is_empty() and not _is_over_interactive_ui(mouse_button.position)
			if not mouse_button.pressed:
				_mouse_drag_allowed = false
		elif mouse_button.pressed and mouse_button.button_index == MOUSE_BUTTON_WHEEL_UP:
			if not _is_over_interactive_ui(mouse_button.position):
				_camera_distance = maxf(7.0, _camera_distance - 0.7)
				_apply_camera()
		elif mouse_button.pressed and mouse_button.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			if not _is_over_interactive_ui(mouse_button.position):
				_camera_distance = minf(19.0, _camera_distance + 0.7)
				_apply_camera()
	elif event is InputEventMouseMotion:
		var motion := event as InputEventMouseMotion
		if _mouse_drag and _mouse_drag_allowed and _touches.is_empty() and motion.device != InputEvent.DEVICE_ID_EMULATION:
			_camera_yaw -= motion.relative.x * 0.006
			_camera_pitch = clampf(_camera_pitch + motion.relative.y * 0.004, 0.04, 0.78)
			_apply_camera()


func _is_over_interactive_ui(screen_position: Vector2) -> bool:
	var hud_root := get_node_or_null("EmeraldVaultHUD/HUDRoot") as Control
	if hud_root == null:
		return false
	return _control_blocks_pointer(hud_root, screen_position)


func _control_blocks_pointer(control: Control, screen_position: Vector2) -> bool:
	if not is_instance_valid(control) or not control.is_visible_in_tree():
		return false
	if control.mouse_filter == Control.MOUSE_FILTER_STOP and control.get_global_rect().has_point(screen_position):
		return true
	for child in control.get_children():
		if child is Control and _control_blocks_pointer(child as Control, screen_position):
			return true
	return false


func _current_pinch_distance() -> float:
	if _touches.size() < 2:
		return 0.0
	var keys := _touches.keys()
	var first: Vector2 = _touches[keys[0]]
	var second: Vector2 = _touches[keys[1]]
	return first.distance_to(second)
