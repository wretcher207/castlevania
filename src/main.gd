extends Node2D

## Main scene — Castlevania (1986) recreation
## Root of the game. Loads the player, level, HUD, and handles scene transitions.

@onready var stage_root: Node2D = $StageRoot

func _ready() -> void:
	# 256x240 internal resolution, integer-scaled to window.
	# The window/stretch/* settings in project.godot handle the actual scaling.
	# In Godot 4, content_scale_mode/constant_*_scaling were removed — stretch
	# is configured in project.godot.
	print("[main] Castlevania (1986) recreation — booting")
	print("[main] Internal resolution: %s" % str(get_viewport().get_visible_rect().size))

func _unhandled_input(event: InputEvent) -> void:
	# Debug: ESC to quit, F1 to print resolution
	if event.is_action_pressed("ui_cancel"):
		get_tree().quit()
