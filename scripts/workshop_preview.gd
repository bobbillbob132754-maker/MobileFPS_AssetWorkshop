extends Node3D

## Frames the display platform for three-quarter voxel asset previews.

@onready var preview_camera: Camera3D = $Camera3D

func _ready() -> void:
	preview_camera.look_at(Vector3(0.0, 0.82, 0.0), Vector3.UP)
