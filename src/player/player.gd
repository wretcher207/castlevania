extends CharacterBody2D

## Simon Belmont player controller — Stage 1 walking skeleton.
## States: IDLE, WALK, JUMP, FALL. No combat, no damage, no whip.

enum State { IDLE, WALK, JUMP, FALL }

const WALK_SPEED := 60.0
const JUMP_VELOCITY := -180.0
const GRAVITY := 600.0

# Sprite frame indices on the 10×5 sprite sheet (each frame 16×32)
const FRAME_IDLE := 0
const FRAME_WALK_1 := 1
const FRAME_WALK_2 := 2
const FRAME_AIR := 9  # jump/fall/duck pose

var _state: State = State.IDLE
var _facing_right: bool = true
var _walk_timer: float = 0.0
var _walk_frame_idx: int = 0

@onready var _sprite: Sprite2D = $Sprite


func _physics_process(delta: float) -> void:
	# Horizontal input
	var direction := Input.get_axis("move_left", "move_right")

	# Apply horizontal movement
	if direction != 0.0:
		velocity.x = direction * WALK_SPEED
	else:
		velocity.x = 0.0

	# Gravity
	if not is_on_floor():
		velocity.y += GRAVITY * delta

	# Jump
	if Input.is_action_just_pressed("jump") and is_on_floor():
		velocity.y = JUMP_VELOCITY

	# Move
	move_and_slide()

	# Update state
	_update_state(direction)

	# Update facing direction
	if direction > 0.0:
		_facing_right = true
	elif direction < 0.0:
		_facing_right = false

	# Update sprite
	_update_sprite(delta)


func _update_state(direction: float) -> void:
	var new_state: State
	if not is_on_floor():
		if velocity.y < 0.0:
			new_state = State.JUMP
		else:
			new_state = State.FALL
	elif direction != 0.0:
		new_state = State.WALK
	else:
		new_state = State.IDLE

	if new_state != _state:
		_state = new_state
		_walk_timer = 0.0
		_walk_frame_idx = 0


func _update_sprite(delta: float) -> void:
	# Flip sprite based on facing
	_sprite.scale.x = -1.0 if _facing_right else 1.0

	# Select frame region
	var frame: int
	match _state:
		State.IDLE:
			frame = FRAME_IDLE
		State.WALK:
			_walk_timer += delta
			if _walk_timer > 0.15:
				_walk_timer = 0.0
				_walk_frame_idx = (_walk_frame_idx + 1) % 2
			frame = FRAME_WALK_1 if _walk_frame_idx == 0 else FRAME_WALK_2
		State.JUMP, State.FALL:
			frame = FRAME_AIR

	# Set sprite region from 10×5 sheet (each frame 16×32)
	var col := frame % 10
	var row := frame / 10
	_sprite.region_rect = Rect2(col * 16, row * 32, 16, 32)


func get_state() -> State:
	return _state


func is_facing_right() -> bool:
	return _facing_right
