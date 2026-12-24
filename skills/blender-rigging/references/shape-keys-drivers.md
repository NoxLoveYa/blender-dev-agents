# Shape keys and drivers

Verified headless on 5.3.1 unless marked.

## Shape keys

Object Data > Shape Keys > + adds `Basis` first, then each further key.

```python
ob.shape_key_add(name="Basis", from_mix=False)
k = ob.shape_key_add(name="squash", from_mix=False)   # key copies the basis; edit k.data[i].co
for v in k.data: v.co.z *= 0.5
k.value = 0.0; k.slider_min = 0.0; k.slider_max = 1.0
k.relative_key.name        # 'Basis' by default
k.vertex_group = "face"    # limits the key to a vertex group
```

- Key interpolation enum: `KEY_LINEAR KEY_CARDINAL KEY_CATMULL_ROM KEY_BSPLINE`. Keep `KEY_LINEAR` for engines.
- Operators exist: `object.shape_key_add(from_mix)`, `shape_key_remove(all, apply_mix)`, `shape_key_mirror(use_topology)`, `shape_key_clear`, `shape_key_move`.
- Edit a key: select it in the list and enter Edit Mode (shows that key), or sculpt on it. Pin it with the pin icon (`ob.show_only_shape_key`) to see it alone.
- Shape keys need vertex order to stay fixed: adding or deleting vertices after keys exist breaks them. Finish topology first.
- Modifiers that change vertex count (Subdivision, Mirror, Decimate) must sit after the keys in the stack. Keep Armature and shape keys together: Armature deforms the result of the keys.
- Apply a key to the basis: remove with `apply_mix=True` (`shape_key_remove`), never delete a key you want kept.

## Where engines read them

- glTF: `export_morph=True` (default), `export_morph_normal=True`, `export_morph_tangent=False`; keys become morph targets with their names (`extras.targetNames`). Sparse accessors are on by default (`export_try_sparse_sk`).
- Godot needs `export_def_bones=True` when a mesh has blend shapes, otherwise shading is wrong (Godot docs). It drops socket bones: the character pipeline keeps `False` and checks in Godot (`blender-character-pipeline/references/export.md`).
- FBX exports them as blend shapes; Unity needs Import BlendShapes on.
- Roblox has no generic blend-shape import.

## Drivers (shape key or property follows a bone)

```python
fc = ob.data.shape_keys.key_blocks["squash"].driver_add("value")   # drivers live on the Key datablock
d = fc.driver
d.type = 'SCRIPTED'                                               # AVERAGE SUM SCRIPTED MIN MAX
var = d.variables.new(); var.name = "rot"; var.type = 'TRANSFORMS'  # SINGLE_PROP TRANSFORMS ROTATION_DIFF LOC_DIFF CONTEXT_PROP
t = var.targets[0]
t.id = rig; t.bone_target = "forearm.L"
t.transform_type = 'ROT_X'; t.transform_space = 'LOCAL_SPACE'      # LOC_/ROT_/SCALE_ X Y Z W AVG; WORLD_SPACE TRANSFORM_SPACE LOCAL_SPACE
d.expression = "max(0.0, min(1.0, rot / radians(90)))"
```

Test: a bone rotated 45 degrees gave `value = 0.5` after a depsgraph update (headless). The driver `data_path` is `key_blocks["squash"].value`.

- Prefer **simple expressions** (`rot / radians(90)`, `var * 2`, `max`, `min`): Blender evaluates them without Python, so they keep working in files opened with script auto-run off `(manual behaviour, not run)`. The test above evaluated with `preferences.filepaths.use_scripts_auto_execute` False.
- `SINGLE_PROP` reads any property by path, for example `pose.bones["forearm.L"].rotation_euler[0]` with `id_type = 'OBJECT'`.
- Drivers stay in Blender. For a fixed clip, bake the resulting values to an action on an export copy and remove the competing driver there. For live sliders, rebuild the dependency in the engine. Check the combined result (`references/mixed-keys.md`).
- Angle drivers on Euler rotation flip at +-180 degrees; use `ROT_*` with `rotation_mode = 'AUTO'` or `ROTATION_DIFF` between two bones.

## Corrective keys

Fix pinched joints (elbow, shoulder, knee) with a key that turns on as the bone rotates `(workflow from the Picaut muscle-driver and intermediate-shape-key videos, not run end to end)`.

1. Pose the joint at its worst angle (about 90 degrees for an elbow).
2. Add a new key (`shape_key_add(name="elbow_corr", from_mix=False)`) and edit it in Edit Mode with the pose showing, so the fix is made against the deformed joint.
3. Drive its `value` from the bone angle (driver above): 0 at rest, 1 at the worst angle.
4. Check the 50 percent pose too. A second, intermediate key (a blink key at 50 percent) handles a joint whose fix is not linear.

Cheaper options first: more edge loops, better weights, a Corrective Smooth modifier after the Armature modifier `(not run here)`.

## Face rig basics (eyes, jaw, face keys)

Verified headless: an `eye.L` bone with a `DAMPED_TRACK` constraint (`target` = an empty, `track_axis = 'TRACK_Y'`) points its Y axis at the target (dot product 1.0 after `view_layer.update()`).

- **Eye aim:** one `look` empty (or bone) in front of the face, a `DAMPED_TRACK` on each eye bone (bone Y along the pupil direction), eye bones parented to the head. A rigid eyeball is parented to its bone; a skinned eye is weighted 1.0 to it. New bones deform by default: untick `use_deform` on bones that only aim (the look target).
- **Jaw:** a `jaw` bone parented to the head, tail toward the chin; it weights the lower teeth, tongue and chin. Rotate X only, with a limit-rotation constraint (about 0 to 25 degrees, a starting value). Drive a `mouth_open` key from the same angle (driver above) so lips follow.
- **Mouth keys stack:** smile + open + vowel add their widths. Check with `mouth_width.py` (`blender-characters/references/eyes-mouth.md` section 4).
- **Face keys:** blink (L and R apart), smile, frown, brow up, mouth open, vowel shapes; each key moves only its region (`vertex_group`) and starts at 0. Whole designed faces as one key: `blender-characters/references/expression-keys.md`. Keys export as morph targets: see `blender-export/references/godot.md` when the mesh also has socket bones. Painted-face characters swap a face texture instead (`blender-character-pipeline`).

## Fit keys for wearables

The character pipeline uses fit keys (`hair_tuck`, `hair_pack`) that the engine switches by name when a hat or backpack is worn. See `blender-character-pipeline/references/props-keys-checks.md`.
