extends Node2D

const FlightBoard = preload("res://flight_board.gd")
const DT := 0.001
const START := Vector2(320, 200)
const INK := Color("#593923")
const WOOD := Color("#ebd1a5")

var drawing
var board := FlightBoard.new()
var location := START
var velocity := Vector2.ZERO
var target := Vector2(470, 140)
var remaining := 0.0
var trace := PackedVector2Array()


func _ready() -> void:
	if OS.has_feature("web"):
		drawing = JavaScriptBridge.get_interface("davinciFly")
		# Let wall-clock playback slow down when the browser falls behind.
		Engine.max_physics_steps_per_frame = 1


func reset(goal: Vector2) -> void:
	board.reset()
	location = START
	velocity = Vector2.ZERO
	target = goal
	remaining = 0.0
	trace.clear()


func advance(motors_enabled: bool = true) -> void:
	var displacement := target - location
	var result := board.step({
		"eye": [clampf(displacement.x / 150.0, -1.0, 1.0), 0.0],
		"flow": [-velocity.x / 160.0, 0.0],
		"tilt": [0.0, 0.0],
		"halt": [0.0, 0.0],
		"height": [clampf(displacement.y / 150.0, -1.0, 1.0), 0.0],
		"vz": [-velocity.y / 160.0, 0.0],
		"heading": [0.0, 0.0],
		"yawRate": [0.0, 0.0],
	})
	var acceleration := Vector2.ZERO
	if motors_enabled:
		acceleration = Vector2(result.steady[0], result.climb[0]).limit_length(2.0) * 880.0
	velocity += acceleration * DT
	location += velocity * DT


func _physics_process(delta: float) -> void:
	remaining += delta
	while remaining >= DT:
		advance()
		remaining -= DT
	trace.append(location)
	if trace.size() > 150:
		trace.remove_at(0)
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		target = get_local_mouse_position().clamp(Vector2(24, 55), Vector2(616, 376))
	elif event.is_action_pressed("ui_cancel"):
		reset(Vector2(470, 140))


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, Vector2(640, 400)), WOOD)
	for row in 15:
		var y := 16.0 + row * 28.0
		var grain := PackedVector2Array([Vector2(0, y), Vector2(240, y + 3), Vector2(420, y - 2), Vector2(640, y + 1)])
		draw_polyline(grain, Color("#dbc096"), 1.0, true)
	draw_string(ThemeDB.fallback_font, Vector2(20, 33), "Click to place fruit  ·  Esc to reset")
	if trace.size() > 1:
		draw_polyline(trace, Color("#a87f57"), 1.0, true)
	draw_circle(target, 8, Color("#a45f3d"), true, -1, true)
	draw_line(target + Vector2(0, -7), target + Vector2(3, -13), INK, 2, true)
	# Send only the completed pose to the display. Without a display the native fly remains.
	if drawing != null and drawing.paint(location.x, location.y):
		return
	for side in [-1, 1]:
		var wing := location + Vector2(-5, side * 11)
		draw_circle(wing, 7, Color("#f0dec0"), true, -1, true)
		draw_arc(wing, 7, 0, TAU, 22, INK, 1, true)
	draw_line(location + Vector2(-9, 0), location + Vector2(7, 0), INK, 6, true)
	draw_circle(location + Vector2(7, 0), 4, INK, true, -1, true)
