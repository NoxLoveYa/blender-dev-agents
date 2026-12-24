extends SceneTree

func _init() -> void:
	quit(1)
	var script = load("res://zone.gd")
	if script == null or not script.can_instantiate():
		quit(1)
		return
	var origin := Vector3(0, 0, 2)
	for hz in [30, 60, 120]:
		for ratio in [0.4, 1.0]:
			var z = script.new()
			z.damping = ratio
			var dt: float = 1.0 / hz
			z.reset(Vector3.ZERO)
			assert(is_inf(z.hit_distance(origin, Vector3.BACK)))
			assert(is_inf(z.hit_distance(origin, Vector3.LEFT)))
			assert(is_equal_approx(z.hit_distance(origin, Vector3.FORWARD), 2.0 - z.radius))
			var grabbed: bool = z.grab(origin, Vector3.FORWARD, Vector3.FORWARD)
			assert(grabbed)
			z.drag(origin + Vector3.RIGHT, Vector3.FORWARD)
			for i in hz:
				z.tick(Vector3.ZERO, dt)
				assert(z.offset.length() <= z.travel + 0.000001)
			assert(z.offset.x > 0.024)
			var scale: Vector3 = z.squeeze_scale()
			assert(scale.y < 0.9 and is_equal_approx(scale.x * scale.y * scale.z, 1.0))
			z.release()
			for i in 2 * hz:
				z.tick(Vector3.ZERO, dt)
			assert(z.offset.length() < 0.00001)
			assert(z.squeeze_scale().is_equal_approx(Vector3.ONE))
			assert(z.tick(Vector3.RIGHT * 0.01, dt).x < 0.0)
			z.reset(Vector3.ONE)
			assert(z.tick(Vector3.ONE * 2, dt) == Vector3.ZERO)
			assert(z.tick(Vector3.ONE * 3, dt) == Vector3.ZERO)
			z.reset(Vector3.ONE)
			assert(z.tick(Vector3.ONE, dt) == Vector3.ZERO)
			z.tick(Vector3.ZERO, 0.0)
			assert(is_finite(z.hit_distance(origin, Vector3.FORWARD)))
			assert(z.tick(Vector3.RIGHT, dt) == Vector3.ZERO)
	print("Zone checks passed at 30/60/120 Hz.")
	quit(0)
