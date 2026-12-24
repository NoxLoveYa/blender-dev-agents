# Blocking walk, run and idle cycles by hand

How to key a looping clip on a hand-built humanoid rig (`blender-rigging/references/hand-rig-workflow.md`). Frame layouts for a 24 frame walk: `cycles.md`; interpolation and Graph Editor: `keyframes-graph.md`; actions and NLA: `actions-nla.md`. Properties and operators checked headless on 5.3.1, hotkeys from the 5.3 default keymap. The step order and the pose notes come from a 2012 to 2017 tutorial series (see `SOURCES.md`); frame numbers are one animator's choices, tune by eye.

## Set up once

1. New action named for the clip (`walk-loop`), fake user on (`act.use_fake_user = True`). Work in Pose Mode with the Dope Sheet in Action Editor mode.
2. Keys for location and rotation only: Edit > Preferences > Animation > Default Key Channels (`prefs.edit.key_insert_channels`; the 5.3 default also keys Scale and Custom Properties). I then keys only what the pose needs.
3. Hide the `root` bone and extra controls while posing: they cover the feet.
4. Chest bone: turn off Inherit Rotation (`bone.use_inherit_rotation = False`, Bone Properties > Relations). The upper body then stays level while the hips rotate.
5. Block with stepped keys: select all, T > Constant, or set the preference `keyframe_new_interpolation_type = 'CONSTANT'`. Poses snap on their frames and the timing reads. Switch to Bezier before judging in-betweens: constant hides spacing errors.

## Cycle lengths in the source series

| Clip | Frames | Poses (frame numbers in the cycle) | Loop closes |
|---|---|---|---|
| Walk, 2016 and 2017 videos | 24 (12 per step) | contact 1, down 4, passing 7, up 10, mirrored contact 13 | frame 25 = frame 1, action range 1 to 25 |
| Walk, 2015 video | 16 (8 per step) | contact 1, passing 9, up about 13, mirrored contact 17 | end frame 16 |
| Run, 2016 video | 12 (6 per side) | contact 1, down 2, passing 4, mirrored contact 7 | ends on frame 12 |
| Run, 2017 video | 16 (8 per side) | contact 1, down 3, passing 5, up 8, mirrored contact 9 | ends on frame 16 |
| Idle | about 100 | neutral pose, breathing pose halfway | last key = first, range includes the repeated last key |

A run differs from a walk by an airborne frame where both feet are off the ground; keep the up pose close to the contact height.

## Order of work

1. Contact pose on frame 1: heel down, feet apart, torso tilted slightly forward, spine and hips rotating against each other, neck counter-rotated so the head looks ahead. Turn the feet a few degrees outward (about 7 deg each side in the source). Key all bones (I).
2. Copy the pose (Ctrl+C), go one step on, paste flipped (Shift+Ctrl+V, `pose.paste(flipped=True)`), key it. In the Dope Sheet the same keys paste flipped with `action.paste(flipped=True)`; keep the mouse over the editor you mean, the two panes bind these keys differently.
3. Passing pose: clear the swinging foot's rotation (Alt+R), put the foot under the body, raise the body a little. Down pose: foot flat, body lowest. Up pose: body highest, the lifting foot on the ball.
4. Close the loop: the first pose again one cycle later.
5. Edit only the first half; delete the copied second half first and re-copy it flipped when the first half is done. This keeps the two steps from drifting apart.
6. Work one arm at a time (hide the other); the opposite arm is the same keys shifted by half a cycle.
7. Duplicate the action (`act.copy()`, `walk-loop.001`, fake user) before the polish pass, so the blocking is kept.
8. Polish with Bezier keys and the checks below.

## Polish checks

- **Knee pop:** a straight leg at the passing or up pose pops; raise the passing foot a little and key a small bend on the frames around it (frames 8 and 11 in the 24 frame layout).
- **Toes:** slightly up at contact, trailing (floppy) on the down pose, bent back on the passing pose, straight again by the up pose. In a run the supporting toes stay on the ground, not under it, until the airborne frame.
- **Foot placed flat** within 2 or 3 frames of contact; check the feet never go through the floor: print the lowest point of the evaluated shoe mesh on every frame, the bones alone hide it. Pivots for heel-up and toe-up: `blender-characters/references/shoes.md` section 5.
- **Hands:** a small rotation at the start and the mirror at the end; let them trail behind the arm on the backswing with an extra key.
- **Foot slides** on the IK control's X (and Y) channel: remove every key between the first and the last, then key again only where needed:

```python
pts = fc.keyframe_points                      # the control's X location F-curve
for k in range(len(pts) - 2, 0, -1):
    pts.remove(pts[k])                        # checked: 8 keys became 2
fc.update()
```

- **Weight shift in a run:** delete the hips' X location keys except first and last, key a shift over the supporting leg on the down pose, back to centre by the passing pose. Small.
- **Head sway:** delete the head rotation keys and key a gentler one.
- **Arcs:** the old armature ghosting is gone in 5.3 (no ghost properties on `Armature`; onion skinning exists only for Grease Pencil and annotations). Use motion paths (Pose > Motion Paths > Calculate, Selected bones only, `character-craft.md`). Foot arcs that are too straight in the first frames: lower the keys and move them back.
- Mark review keys with a key colour (`kp.type = 'JITTER'`, `keyframes-graph.md`) so they are easy to find.

## Idle

New action `idle-loop`. Reset the pose (Alt+G, Alt+R, Alt+S), set a neutral stance with one foot a little forward, key frame 1; key a breathing pose (hips down a few cm, chest up) about a quarter to half of the loop later; copy frame 1 to the last key. Select all keys and scale them in time (S in the Dope Sheet, `transform.transform(mode='TIME_SCALE')`, pivot on frame 1) until the loop is about 100 frames long, so the breath is slow. Set the action range one frame before the repeated pose.

## Clips an engine imports

Keep a T-pose action next to the loops when the engine wants a rest pose (some Unity humanoid imports do): `game-export.md` for names and ranges.

## Learn more

- *Create a Walk Cycle animation in Blender*, Pierrick Picaut, https://www.youtube.com/watch?v=SLh3hUIxv1s, beginner to intermediate, free.
