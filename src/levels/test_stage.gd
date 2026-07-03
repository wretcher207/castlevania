extends Node2D

## Test stage — draws visible floor, platform, and win trigger marker for debugging.

func _ready() -> void:
	print("[test_stage] ready — floor/platform/trigger should be visible")
	queue_redraw()

func _draw() -> void:
	# Draw floor outline for extra visibility
	draw_rect(Rect2(0, 216, 512, 16), Color(0.6, 0.4, 0.15), false, 1.0)
	# Draw platform outline
	draw_rect(Rect2(168, 168, 64, 16), Color(0.5, 0.35, 0.1), false, 1.0)
	# Draw trigger zone border
	draw_rect(Rect2(496, 0, 16, 240), Color(0, 1, 0, 0.5), false, 1.0)
