# Walk, run, idle and jump cycles

Step-by-step blocking, polish checks and idle: `cycle-blocking.md`; travel along a path: `walk-along-path.md`. Frame layouts are from walk-cycle video excerpts (Crashsune, Blender walk-cycle tutorials) and animation-school timing; the in-between frame numbers marked "derived" are our spacing, not read from a source. Code verified headless on 5.3.1.

## Walk cycle, 24 frames per full stride

At 24 fps a full stride (two steps) is 24 frames = 1 second, about 12 frames per step (Pluralsight, Adobe walk-cycle guides). Faster cycles of 12 to 16 frames read as hurry (Adobe); run tutorials use 12 or 16 frames (`cycle-blocking.md`).

Key poses per step: **contact**, **down**, **passing**, **up**.

| Frame (25-key layout) | Pose | Source |
|---|---|---|
| 1 | Contact, right foot forward | Crashsune (contact at 1) |
| 4 | Down (lowest hip) | tutorial excerpt: "frame 4 = down pose" |
| 7 | Passing | `cycle-blocking.md` |
| 10 | Up | `cycle-blocking.md` |
| 13 | Contact, mirrored: left foot forward | Crashsune, 20-minute tutorial |
| 16, 19, 22 | Down, passing, up of the other leg (derived) | |
| 25 | Copy of frame 1, closes the loop | Crashsune |

Order of work: key frame 1; copy it, paste mirrored at 13 (Pose Mode, Ctrl+C then Ctrl+Shift+V = `pose.paste(flipped=True)`, params `flipped`, `selected_mask`, `factor`); paste frame 1 again at 25. Then down, passing, up for one leg, mirror them for the other. "Fastest method" tutorials start from contact for this reason.

Pose content (starting values, tune by eye):

- Contact: front leg straight, heel down, thigh forward about 30 to 35 degrees, back leg behind with toe down; arms opposite to the legs; hips and shoulders counter-rotate a few degrees.
- Down: the hips drop (about 3 to 5 cm on a human-size rig); the front knee bends, weight on the front foot.
- Passing: the back leg swings through, knee bent and high; the supporting leg is straight under the hips.
- Up: hips at the highest, push off the back toe.

Check the loop in the Graph Editor with the CYCLES modifier (`keyframes-graph.md`) and `loop_seam` (`game-export.md`).

## Code: key poses with one helper (verified)

```python
import math
def key_pose(rig, frame, pose):
    """pose = {bone: (rx, ry, rz) degrees}; keys Euler rotation."""
    for name, deg in pose.items():
        pb = rig.pose.bones[name]; pb.rotation_mode = 'XYZ'
        pb.rotation_euler = [math.radians(a) for a in deg]
        pb.keyframe_insert("rotation_euler", frame=frame)

key_pose(rig, 1,  {"thigh.L": (35, 0, 0), "thigh.R": (-35, 0, 0)})
key_pose(rig, 13, {"thigh.L": (-35, 0, 0), "thigh.R": (35, 0, 0)})
key_pose(rig, 25, {"thigh.L": (35, 0, 0), "thigh.R": (-35, 0, 0)})   # same as frame 1
act = rig.animation_data.action; act.name = "walk-loop"; act.use_fake_user = True
act.use_frame_range = True; act.frame_start = 1; act.frame_end = 25; act.use_cyclic = True
```

The rig must exist with Euler bones; for quaternion bones key `rotation_quaternion` instead. A test with the same 1, 13, 25 layout had first value equal to last, and the exporter followed the manual range (1 to 24 when set to 24).

## Travel and stride

Stride length (metres per full cycle) = speed x cycle seconds. A human walk of about 1.4 m/s over a 1 second cycle moves 1.4 m per cycle (general figure). Feet must not slide in the engine: either set the engine speed to match `stride / cycle seconds`, or key a root bone that carries the travel (root motion, `game-export.md`).

## Run, idle, jump

| Clip | Frames at 24 fps (starting values) | Notes |
|---|---|---|
| Run | 12 to 16 for a full stride (two tutorials: 12 and 16) | Both feet leave the ground (flight pose), body leans forward, arms bent about 90 degrees; layouts in `cycle-blocking.md` |
| Idle | 60 to 120, loop | Breathing on the chest and shoulders, a weight shift every few seconds; first = last |
| Jump | not a loop: anticipation, launch, air, land as separate clips or one clip split by markers | Keep the root in place; the engine moves the body |
| Crouch walk, strafe | as walk, different pose | Name clips by direction for blend spaces |

CGDive's course chapters (looping animations, idle/walk/run/crouch, jump, stretch) cover this order for a game character.

## Overlap and polish

- Follow-through: hair, tail, cloth and hands lag the body by 2 to 3 frames; offset those keys.
- Arms swing opposite to the legs, smaller than the leg swing.
- Keep the head level; counter the hip bob with the neck.
- Slight asymmetry avoids a robot look but must still loop.

## Pose library (reusable key poses)

Pose Mode > select bones > Asset Browser > Create Pose Asset (`bpy.ops.poselib.create_pose_asset`); apply with `apply_pose_asset`, blend with `blend_pose_asset` (mouse-driven; modifier keys `(unverified)`). Also exist: `poselib.asset_modify`, `copy_as_asset`, `paste_asset`, `pose_asset_select_bones`, `restore_previous_action`. Use it for idle variants and facial or hand poses.

## Shape-key and object animation

Key shape key values in the Shape Key Editor (Dope Sheet mode) or `key_blocks["blink"].keyframe_insert("value", frame=...)`; they land in an action on the Key data-block. Object-level animation (doors, pickups) uses `obj.keyframe_insert("location")` and one action per clip like a rig.
