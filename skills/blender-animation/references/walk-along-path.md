# A looping walk that travels along a path

For films, previews and cutscenes: the walk stays in place in its action and something else carries the body. Games use root motion or the engine's own movement (`game-export.md`). Checked headless on 5.3.1 (straight 14 m path, 24 fps).

## Recipe

1. Key the walk in place: no travel keys on any control or root bone (`cycle-blocking.md`). Travel keys inside the looped action make the body jump back at every repeat.
2. Push the action down to an NLA track and set the strip's **Repeat** until the strip covers the shot (`strip.repeat`, strip sidebar). Checked: an action of frames 1 to 25 with `repeat = 4` made a strip of frames 1 to 97 (start + 4 x 24); with a range of 1 to 24, Repeat drops one pose per cycle (checked). The default extrapolation is `HOLD`, so the last pose holds after the strip. Details: `actions-nla.md`.
3. Add the route: Add > Curve > Path (or a Bezier curve). Shape it in Edit Mode; the curve's Path Animation panel is on by default (`curve.use_path`, `curve.path_duration` default 100).
4. Select the character object, add a **Follow Path** constraint (Object Constraints tab), target the curve, tick **Follow Curve** (`c.use_curve_follow = True`; off by default). Set the forward axis until the body faces along the route. Checked: `forward_axis = 'TRACK_NEGATIVE_Y'` points the object's -Y axis along the path, right for a character that faces -Y (Blender's front view). Enum values: `FORWARD_X/Y/Z`, `TRACK_NEGATIVE_X/Y/Z`, `up_axis` `UP_X/Y/Z`.
5. Press **Animate Path** on the constraint (`bpy.ops.constraint.followpath_path_animate(constraint=name, owner='OBJECT', frame_start=1, length=240)`), or key `curve.eval_time` yourself. Checked: it adds an `eval_time` F-curve on the curve data with a Generator modifier and no keys; the object moved from x 0 at frame 1 to x 14.0 at frame 351 for `length=350`, at a constant 0.04 m per frame, and stayed at the end afterwards.

The object's own location adds to the path position `(from the manual, not tested)`: keep the armature object at the origin when you add the constraint, or put the constraint on an Empty and parent the armature to it.

## Speed must match the stride

Feet slide when the path speed differs from the stride speed. With a stride (metres per full cycle, `cycles.md`):

`length = path_length / stride x cycle_frames`

Example: 14 m path, 1.4 m stride, 24 frame cycle gives 14 / 1.4 x 24 = 240 frames. Change `length` (or the stride), never the cycle's timing. Check by playing with the floor grid visible: a planted foot must stay fixed on it.

## Straight travel without a path

Key a `movement` action on the root or control bone (position at frame 1, far position at the last frame) on a lower NLA track, linear interpolation (`kp.interpolation = 'LINEAR'`, or set handles to Vector in the Graph Editor) so the speed is even. Keep it on its own track: put the walk and the movement in one action and repeating the strip rewinds the body every cycle (the 2012 tutorial's "walk stops halfway" trap). Same arithmetic for the distance: one stride per cycle.

```python
ad = rig.animation_data_create()
tr = ad.nla_tracks.new(); tr.name = "walk-loop"
st = tr.strips.new("walk-loop", int(act.frame_range[0]), act); st.action_slot = slot
st.repeat = 4
ad.action = None                      # leave the active action empty (actions-nla.md)
```

## Traps

- The body faces sideways or backwards: tick Follow Curve, then change `forward_axis`, then `up_axis`.
- The body keeps travelling but the walk freezes in a pose: the strip is shorter than the travel; raise `repeat`.
- Tested on a straight path only: on a curved path, play it and watch the feet before trusting the speed formula.
- Games: the exporter does not read a Follow Path; bake the travel to the root bone first (`actions-nla.md` Baking) or move the body in the engine.
