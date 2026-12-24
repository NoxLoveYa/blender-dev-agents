extends RefCounted
## One world-space handle. Pass a unit ray in the camera's viewport.
## Tick with a fixed physics step and a fresh, unsimulated anchor.

var radius := 0.06
var travel := 0.025
var omega := 20.0 # radians / second
var damping := 0.65 # ratio, (0, 1]
var inertia := 0.35
var offset := Vector3.ZERO
var velocity := Vector3.ZERO
var pressure := 0.0
var held := false
var _anchor := Vector3.ZERO
var _previous_speed := Vector3.ZERO
var _have_speed := false
var _ready := false
var _plane := Plane()
var _grab_delta := Vector3.ZERO
var _goal := Vector3.ZERO

func reset(anchor: Vector3) -> void:
	_anchor = anchor
	_have_speed = false
	offset = Vector3.ZERO
	velocity = Vector3.ZERO
	pressure = 0.0
	held = false
	_ready = true

func invalidate() -> void:
	reset(Vector3.ZERO)
	_ready = false

func hit_distance(origin: Vector3, ray: Vector3) -> float:
	if not _ready or radius <= 0.0 or not ray.is_normalized():
		return INF
	var v := _anchor + offset - origin
	var along := v.dot(ray)
	var h2 := radius * radius - v.cross(ray).length_squared()
	if h2 < 0.0 or along + sqrt(h2) < 0.0:
		return INF
	return maxf(0.0, along - sqrt(h2))

func grab(origin: Vector3, ray: Vector3, camera_forward: Vector3) -> bool:
	var distance := hit_distance(origin, ray)
	if not is_finite(distance) or not camera_forward.is_normalized() or absf(camera_forward.dot(ray)) < 0.001:
		return false
	var hit := origin + ray * distance
	_plane = Plane(camera_forward, hit)
	_goal = _anchor + offset
	_grab_delta = _goal - hit
	held = true
	return true

func drag(origin: Vector3, ray: Vector3) -> void:
	if held:
		var hit = _plane.intersects_ray(origin, ray)
		if hit != null:
			_goal = hit + _grab_delta

func release() -> void:
	held = false

## Bone-local Y compression. Use on a dedicated leaf OR drive a corrective by pressure.
func squeeze_scale() -> Vector3:
	var y := 1.0 - 0.12 * pressure
	var side := 1.0 / sqrt(y)
	return Vector3(side, y, side)

func tick(anchor: Vector3, dt: float) -> Vector3:
	if not _ready or dt > 0.1:
		reset(anchor)
		return offset
	if dt <= 0.0:
		if anchor != _anchor:
			_anchor = anchor
			_have_speed = false
		return offset
	assert(omega > 0.0 and damping > 0.0 and damping <= 1.0 and travel > 0.0)
	pressure = lerpf(pressure, 1.0 if held else 0.0, 1.0 - exp(-18.0 * dt))
	var speed := (anchor - _anchor) / dt
	var accel := (speed - _previous_speed) / dt if _have_speed else Vector3.ZERO
	_previous_speed = speed
	_have_speed = true
	_anchor = anchor
	var target := _goal - anchor if held else -inertia * accel / (omega * omega)
	target = target.limit_length(travel)
	# Exact damped spring for a constant target over this step.
	var a := omega * damping
	var b := omega * sqrt(1.0 - damping * damping)
	var c := cos(b * dt)
	var s := sin(b * dt) / b if b > 0.00001 else dt
	var decay := exp(-a * dt)
	var x := offset - target
	offset = target + decay * (x * c + (velocity + a * x) * s)
	velocity = decay * (velocity * c - (a * velocity + omega * omega * x) * s)
	if offset.length_squared() > travel * travel:
		offset = offset.limit_length(travel)
		var normal := offset.normalized()
		velocity -= normal * maxf(velocity.dot(normal), 0.0)
	return offset
