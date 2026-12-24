extends SkeletonModifier3D
## Godot 4.8. Attach under Skeleton3D; use one per dedicated deform leaf.

var zone := preload("zone.gd").new()
@export var bone_name: String:
	set(value):
		if value != bone_name:
			bone_name = value
			rebase()
@export var squeeze := true

func rebase() -> void:
	zone.invalidate()

func _skeleton_changed(_old: Skeleton3D, _new: Skeleton3D) -> void:
	rebase()

func _process_modification_with_delta(delta: float) -> void:
	var sk := get_skeleton()
	if sk == null or bone_name.is_empty():
		rebase()
		return
	var index := sk.find_bone(bone_name)
	var parent := sk.get_bone_parent(index) if index >= 0 else -1
	if parent < 0:
		rebase()
		return
	var frame := sk.global_transform * sk.get_bone_global_pose(parent)
	var base := sk.get_bone_pose_position(index)
	if not frame.is_finite() or not base.is_finite() or absf(frame.basis.determinant()) < 1e-10:
		rebase()
		return
	var displacement := zone.tick(frame * base, delta)
	sk.set_bone_pose_position(index, base + frame.basis.inverse() * displacement)
	if squeeze:
		sk.set_bone_pose_scale(index, sk.get_bone_pose_scale(index) * zone.squeeze_scale())
