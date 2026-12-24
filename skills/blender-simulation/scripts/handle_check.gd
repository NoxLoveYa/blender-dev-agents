extends SceneTree

var sk := Skeleton3D.new()
var handle := preload("res://handle.gd").new()
var last := Vector3.ZERO
var size := Vector3.ONE

func _init() -> void:
	create_timer(3.0).timeout.connect(func(): quit(1))
	call_deferred("exercise")

func exercise() -> void:
	root.add_child(sk)
	sk.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	sk.add_bone("Parent")
	sk.add_bone("Test")
	sk.set_bone_parent(1, 0)
	sk.set_bone_rest(0, Transform3D(Basis(Vector3.FORWARD, PI / 2), Vector3.ZERO))
	sk.set_bone_rest(1, Transform3D(Basis.IDENTITY, Vector3.UP))
	sk.reset_bone_poses()
	sk.position = Vector3.LEFT
	handle.bone_name = "Test"
	sk.add_child(handle)
	sk.skeleton_updated.connect(func():
		last = sk.global_transform * sk.get_bone_global_pose(1).origin
		size = sk.get_bone_pose_scale(1))
	sk.advance(0.01)
	await sk.skeleton_updated
	await process_frame
	var origin := Vector3.BACK
	var grabbed := handle.zone.grab(origin, Vector3.FORWARD, Vector3.FORWARD)
	assert(grabbed, "Expected anchor at zero, got %s (pose %s)" % [handle.zone._anchor, last])
	handle.zone.drag(origin + Vector3.RIGHT, Vector3.FORWARD)
	for i in 12:
		sk.advance(1.0 / 60)
		await sk.skeleton_updated
		await process_frame
	assert(last.distance_to(Vector3.RIGHT * 0.025) < 0.0001, str(last))
	assert(size.y < 0.9)
	handle.rebase()
	assert(is_inf(handle.zone.hit_distance(origin, Vector3.FORWARD)))
	sk.advance(0.01)
	await sk.skeleton_updated
	assert(last.length() < 0.0001 and size.is_equal_approx(Vector3.ONE))
	await process_frame
	sk.set_bone_pose_scale(0, Vector3(1, 0, 1))
	sk.advance(0.01)
	await sk.skeleton_updated
	assert(not handle.zone._ready)
	print("Rotated parent, world-space grab, squeeze and rebase passed.")
	quit()
