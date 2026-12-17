# Actions, slots and the NLA

Verified headless on 5.3.1. Slotted actions arrived in 4.4; the legacy `action.fcurves` API was removed in 5.0.

## Model

```text
Action
  slots     : one per animated data-block, identifier 'OB' + object name ('OBRig'), target_id_type 'OBJECT'
  layers[0] -> strips[0] -> channelbags (one per slot) -> fcurves (data_path, array_index, group)
```

An action is a clip; a slot says which object it drives. One action can animate several objects (one slot each). For game clips keep **one slot per action** so exporters and engines see a plain clip.

## Assign and create

```python
from bpy_extras import anim_utils
act = bpy.data.actions.new("walk-loop")
slot = act.slots.new(id_type='OBJECT', name="Rig")          # identifier becomes 'OBRig'
cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
fc = cb.fcurves.new('pose.bones["thigh.L"].rotation_euler', index=0, group_name="thigh.L")
fc.keyframe_points.insert(1, 0.5, options={'FAST'}); fc.update()

ad = rig.animation_data_create()
ad.action = act; ad.action_slot = slot                     # set both: see "Slot auto-assign" below
[s.identifier for s in ad.action_suitable_slots]           # slots that fit this object
cb = anim_utils.action_get_channelbag_for_slot(act, slot)  # read curves back
```

`anim_utils` also has `action_get_first_suitable_slot(action, target_id_type)` (call it as `(act, 'OBJECT')`), `animdata_get_channelbag_for_assigned_slot(animation_data)`, `bake_action`, `BakeOptions`. `fcurves.new` takes `group_name`, not `action_group`.

**Slot auto-assign (checked, 5.3.1).** Setting `ad.action` alone picks a slot only when a slot identifier equals `'OB' + object name` (a fresh object `Hero` and a slot `OBHero`: assigned; the same action on `Villain`: `action_slot` stayed `None`, though `action_suitable_slots` listed it). An action with two slots and a non-matching object: `None`. Script-made NLA strips differ: `tracks.strips.new(name, start, act)` took the first slot of a fitting type even when the name did not match. A rig with `action_slot = None` does not move, so set the slot every time.

Action properties: `use_cyclic`, `use_frame_range`, `frame_start`, `frame_end` (manual range), `frame_range` (read-only effective range), `curve_frame_range`, `use_fake_user`. Set the range for every clip:

```python
act.use_frame_range = True; act.frame_start = 1; act.frame_end = 25
```

The glTF exporter honoured it: keys outside were not exported.

## NLA (Nonlinear Animation editor)

Tracks stack bottom to top; strips on a track hold actions with start frame, scale, repeat, blend and extrapolation.

```python
ad = rig.animation_data
tr = ad.nla_tracks.new(); tr.name = "walk-loop"            # glTF NLA_TRACKS mode names the animation after the track
st = tr.strips.new("walk-loop", int(act.frame_range[0]), act)
st.action_slot = slot                                      # strips carry a slot too
ad.action = None                                           # leave the active action empty, or it plays on top
```

| Strip property | Values / meaning |
|---|---|
| `extrapolation` | `NOTHING HOLD HOLD_FORWARD` |
| `blend_type` | `REPLACE COMBINE ADD SUBTRACT MULTIPLY` |
| `repeat`, `scale` | loop count, speed scale |
| `use_sync_length`, `action_frame_start`, `action_frame_end` | strip follows the action range, or trims it |
| `blend_in`, `blend_out`, `influence`, `mute`, `use_reverse` | crossfades and layering |
| Track: `mute`, `is_solo`, `lock` | solo one clip to preview it |

UI: Action Editor > Push Down button (or NLA > Push Down) turns the active action into a strip (`bpy.ops.nla.action_pushdown`; the data API above does the same headless). Stash (`action.stash`) parks an action on a muted track; New Action on an object that has an active action stashes the old one (`action.stash_and_create`; manual, 5.3). Push Down and Stash both leave the Action Editor empty. Tab edits a strip's action (tweak mode). Operators `nla.tracks_add`, `nla.actionclip_add`, `nla.make_single_user`, `nla.action_sync_length`, `nla.transition_add`, `nla.apply_scale`, `nla.clear_scale` exist. Tweak mode, layering a one-bone action over a clip, crossfades and track controls: `nla-layering.md`.

## Baking

Two ways, both verified to bake constraint results onto a rig:

```python
# data API, headless-safe
opts = anim_utils.BakeOptions(only_selected=False, do_pose=True, do_object=False, do_visual_keying=True,
    do_constraint_clear=True, do_parents_clear=False, do_clean=True, do_location=True, do_rotation=True,
    do_scale=False, do_bbone=False, do_custom_props=False)
act = anim_utils.bake_action(rig, action=None, frames=range(1, 26), bake_options=opts)
act.name = "walk-loop"                                     # a new action named 'Action'; rename it
```

Operator (needs a window context): Object > Animation > Bake Action, or `bpy.ops.nla.bake(frame_start, frame_end, step=1, only_selected=True, visual_keying=False, clear_constraints=False, clear_parents=False, use_current_action=False, clean_curves=False, bake_types={'POSE'}, channel_types={...})`; `bake_types` are `POSE` or `OBJECT`. Turn Visual Keying and Clear Constraints on when baking IK or Copy constraints.

After a bake the control constraints are gone from the target rig; bake into a **copy** (`blender-rigging/references/deform-rig-method.md`) when you still need the control rig.

## Rules for game work

- One clip = one action = one NLA track named for the engine clip. Exporters read the track name (NLA mode) or the action name (Actions mode).
- Give every action a fake user: glTF Actions mode exported the fake-user action that was not assigned to the rig; an action with zero users is dropped on save.
- Leave `ad.action` empty after pushing everything down (the NLA export tests ran that way); an extra active action may export as a duplicate or play on top `(not tested)`.
- Rename baked actions: `Action`, `Action.001` reach the engine otherwise.
- Shape-key animation lives in a separate action on the Key data-block (the FBX test showed `Key.001|walk-loop` takes next to the armature ones).

## Traps

- Old tutorials key then press the Push Down button; scripts that call `action.fcurves` crash (`AttributeError`).
- Assigning `ad.action` without `ad.action_slot` leaves the rig static unless the slot name matches the object (see above).
- A strip with the wrong slot plays nothing; check `st.action_slot.identifier` matches the object.
- Pre-4.4 files open fine: their actions get one slot named after the object on load `(unverified)`.
