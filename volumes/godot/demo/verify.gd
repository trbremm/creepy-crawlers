extends SceneTree

const FlightBoard = preload("res://flight_board.gd")
const Arena = preload("res://arena.gd")
const TOLERANCE := 1e-10


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		_fail("Pass the browser replay path after --")
		return
	var cases: Variant = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	if not cases is Array or cases.size() != 2 or cases[0].size() != 160 or cases[1].size() != 160:
		_fail("Expected two 160-tick browser replay cases")
		return
	var runners := [FlightBoard.new(), FlightBoard.new()]
	var worst := 0.0
	for run in 2:
		for runner in runners:
			runner.reset()
		for tick in 160:
			for case_index in 2:
				var case_data: Dictionary = cases[case_index][tick]
				var actual: Dictionary = runners[case_index].step(case_data.inputs)
				for port in case_data.outputs:
					if not actual.has(port):
						_fail("Missing output " + port)
						return
					for i in 2:
						var error: float = absf(actual[port][i] - case_data.outputs[port][i])
						if not is_finite(error) or error > TOLERANCE:
							_fail("Case %d, pass %d, tick %d, %s[%d]: expected %.15f, got %.15f" %
								[case_index, run, tick, port, i, case_data.outputs[port][i], actual[port][i]])
							return
						worst = maxf(worst, error)
	print("Replay passed: two interleaved boards, 160 ticks each, twice. Max error ", worst)

	var arena := Arena.new()
	var frame_times: Array[int] = []
	for side in [-1, 1]:
		var goal := Arena.START + Vector2(150 * side, 0)
		arena.reset(goal)
		for frame in 180:
			var start_usec := Time.get_ticks_usec()
			arena._physics_process(1.0 / 60.0)
			frame_times.append(Time.get_ticks_usec() - start_usec)
		var distance := arena.location.distance_to(goal)
		if distance > 25.0 or not is_finite(distance):
			arena.free()
			_fail("Target side %d missed by %f px" % [side, distance])
			return
		arena.reset(goal)
		for tick in 3000:
			arena.advance(false)
		if arena.location != Arena.START:
			arena.free()
			_fail("Body moved with motor outputs disconnected")
			return
		print("Live side %d: final target error %.3f px; neutral 150 px." % [side, distance])
	arena.free()
	frame_times.sort()
	var p99_usec := frame_times[ceili(0.99 * frame_times.size()) - 1]
	print("Headless physics callback p99: %.3f ms" % (p99_usec / 1000.0))
	quit()


func _fail(message: String) -> void:
	printerr(message)
	quit(1)
