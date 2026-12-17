# NLA layering, tweak mode and track controls

Data-API behaviour checked on Blender 5.3.1 headless. Hotkeys and editor menus come from the 4.4 to 5.3 manuals and were not run (headless has no editor): tagged "manual". Actions, slots, baking: `actions-nla.md`.

## Layer a partial action over a clip (checked)

An action that keys only some channels (a grip pose on the finger bones, a head turn) sits on a **higher track** than the clip. A REPLACE strip overrides only the channels its action keys; every other channel falls through to the strips below.

```python
ad = rig.animation_data                        # rig.animation_data_create() first
t1 = ad.nla_tracks.new(); t1.name = "walk"
s1 = t1.strips.new("walk", 1, walk);  s1.action_slot = walk_slot
t2 = ad.nla_tracks.new(); t2.name = "grip"     # later tracks sit above earlier ones
s2 = t2.strips.new("grip", 1, grip);  s2.action_slot = grip_slot
s2.extrapolation = 'HOLD'; s2.blend_type = 'REPLACE'   # a 1-frame grip action now holds for the whole clip
ad.action = None
```

Result with a walk action (body location, finger rotation) under a grip action (finger rotation only): body location followed the walk at frames 1, 12 and 24, the finger channels read the grip at every frame. The test grip action keyed frames 1 and 2 (a lone key was not tried); give it `use_fake_user`.

- `blend_type` values: `REPLACE COMBINE ADD SUBTRACT MULTIPLY`. REPLACE for poses, COMBINE or ADD for offsets on top of a clip (a head turn, a breathing layer). `influence` (0 to 1, key it with `use_animated_influence`) fades a layer in and out.
- Put the hand-hold or grip layer above every locomotion strip. Attack and idle clips go on one lower track each, one strip per clip (`weapon-grips.md`).
- The same trick turns on and off other partial layers: keep each layer's action limited to the bones it owns.

## Tweak mode (checked)

```python
ad.use_tweak_mode = True       # the selected strip's action becomes ad.action ('grip' in the test)
ad.use_tweak_mode = False      # ad.action is empty again
```

Operators: `bpy.ops.nla.tweakmode_enter(isolate_action=False, use_upper_stack_evaluation=False)` and `tweakmode_exit(isolate_action=False)` (parameters checked; they need an NLA editor context).

Manual (not run): Tab starts tweaking the strip's action with the whole stack still evaluating; the "Lower Stack" variant mutes the tracks above the tweaked one; Shift+Tab edits a stashed action with the track soloed. Pin (Tweak Mode only) keeps keys at their original times. Push Down is unavailable in Tweak Mode.

## Track and strip controls

- Track: `mute`, `lock`, `is_solo` (header: speaker, padlock, star). Object-level "Disable NLA stack": `ad.use_nla = False` `(assumed to be the same switch, not compared in the UI)`.
- Shift+T adds a transition strip between two adjacent action strips for a crossfade (`bpy.ops.nla.transition_add`, manual for the key). A hand blend: overlap two strips and set `blend_in` and `blend_out` frames.
- Ctrl+A applies a strip's scale into its action, Alt+S clears it (`nla.apply_scale`, `nla.clear_scale`); Sync Action Length resets a strip to its action's first and last key (`nla.action_sync_length`, `use_sync_length`); U makes a strip's action single-user (`nla.make_single_user`); keys per the manual.
- Evaluation order is bottom to top; hold the pose at the end of a one-shot with `extrapolation = 'HOLD_FORWARD'` on the last strip (it holds after, not before; only a track's first strip holds backwards).
- The manual frame range (`use_frame_range`) is a hint for exporters and tools; it does not change evaluation (manual).

## Action Editor and slot operators (manual, 5.3)

- Replace Action swaps the action for every user of the active object's action and ignores NLA strips and action constraints. Merge Animation and Separate Slots skip actions that strips reference. Operators found in 5.3.1: `anim.separate_slots`, `anim.slot_channels_move_to_new_action`, `anim.slot_new_for_id`, `anim.slot_unassign_from_id`, `anim.slot_unassign_from_nla_strip`.
- Two characters can share one slot; the slot menu lists only slots of the matching ID type. Assigning an action with no slot, then keying, creates one.
- `ANIM_OT_convert_legacy_action` is gone in 5.1: all actions are layered.

## Traps

- A grip layer on the **same** track as the clip cannot overlap it: use a second track.
- Strip `action_slot` unset means the strip plays nothing (`actions-nla.md`).
- Leaving `ad.action` set while strips exist plays the action on top of the whole stack.
