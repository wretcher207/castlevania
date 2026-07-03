extends Node2D

## Main scene — Castlevania (1986) recreation
## Stage 1 walking skeleton: player controller + test level + camera + win trigger.

@onready var _player: CharacterBody2D = $Player
@onready var _camera: Camera2D = $Camera2D
@onready var _stage_clear_overlay: CanvasLayer = $StageClearOverlay

var _stage_cleared: bool = false


func _ready() -> void:
	print("[main] Castlevania (1986) recreation — booting")
	print("[main] Internal resolution: %s" % str(get_viewport().get_visible_rect().size))

	# Set sky-blue background so the viewport isn't black
	RenderingServer.set_default_clear_color(Color(0.37, 0.37, 0.82))

	# Wire win trigger
	var win_trigger: Area2D = $TestStage/WinTrigger
	win_trigger.body_entered.connect(_on_win_trigger_body_entered)

	# Camera setup
	_camera.position_smoothing_enabled = true
	_camera.position_smoothing_speed = 5.0
	_camera.limit_left = 0
	_camera.limit_right = 512
	_camera.limit_top = 0
	_camera.limit_bottom = 240


func _physics_process(_delta: float) -> void:
	if _stage_cleared:
		return

	# Clamp player to level bounds (can't walk off left edge, can't leave right
	# edge until win trigger fires)
	var pos: Vector2 = _player.position
	pos.x = clamp(pos.x, 8.0, 496.0)

	# Floor check: if player falls past bottom of screen, log and halt
	if pos.y > 240.0:
		print("[main] FELL — player dropped below screen")
		_stage_cleared = true
		_player.set_physics_process(false)
		return

	_player.position = pos

	# Camera follows player
	_camera.global_position = _player.global_position


func _on_win_trigger_body_entered(body: Node2D) -> void:
	if body != _player or _stage_cleared:
		return
	_stage_cleared = true
	print("[main] STAGE CLEAR")
	_player.set_physics_process(false)
	_stage_clear_overlay.visible = true


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_tree().quit()
