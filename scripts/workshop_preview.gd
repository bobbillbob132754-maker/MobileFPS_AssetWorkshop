extends Node3D

## Setup for the neutral asset-preview stage.

@onready var preview_camera: Camera3D = $Camera3D

func _ready() -> void:
	preview_camera.look_at(Vector3(0.0, 0.65, 0.0), Vector3.UP)
