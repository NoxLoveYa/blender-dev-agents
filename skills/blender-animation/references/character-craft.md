# Character animation craft

Checked headless on 5.3.1 unless marked. Cycles, frame counts and the pose library: `cycles.md`. Keys and the Graph Editor: `keyframes-graph.md`. Rigs, IK and drivers: `blender-rigging`.

## Blocking to splining

1. **Plan**: thumbnails and a timed reference (your own video: use it for timing and silhouette only; do not import footage you may not reuse).
2. **Block** key poses with stepped keys. Make new keys constant: `bpy.context.preferences.edit.keyframe_new_interpolation_type = 'CONSTANT'` (Edit > Preferences > Animation > Keyframes, label `(unverified)`). Pose, hold, pose: the timing reads before any motion exists.
3. **Spline** when the blocking holds up:

```python
for fc in channelbag(rig).fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    fc.update()
```

UI: Graph Editor, select keys, T > Bezier. Then fix spacing curve by curve and offset overlapping parts by 2 to 3 frames.

4. **Polish**: arcs, overlap, holds, the face.

Mark key poses `EXTREME` and in-betweens `BREAKDOWN` (`keyframes-graph.md`).

## Arcs: motion paths (checked)

Pose Mode, select the bone, Pose > Motion Paths > Calculate. By script (pose context needed):

```python
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.paths_calculate(display_type='RANGE', range='SCENE', bake_location='TAILS')
pts = [p.co for p in rig.pose.bones["hand.R"].motion_path.points]      # one point per scene frame
bpy.ops.pose.paths_clear()
```

Settings live on `rig.pose.animation_visualization.motion_path` (`type, frame_start, frame_end, frame_step, bake_location, show_frame_numbers, use_camera_space_bake`). A good arc is a smooth curve through the dots; a kink is a bad key.

## The 12 principles in Blender

| Principle | In Blender |
|---|---|
| Timing, slow in and out | frame counts per move; ease handles in the Graph Editor |
| Squash and stretch | render: Stretch To or Maintain Volume (`squash-stretch.md`); game: no bone scale (`blender-rigging`), use shape keys |
| Anticipation | a short opposite pose before the main move; keep it 3 to 6 frames at 24 fps (starting value) |
| Follow-through, overlap | children keyed 2 to 3 frames late, or spring bones (`blender-simulation`) |
| Arcs | motion paths above |
| Straight ahead and pose to pose | block pose to pose; use straight ahead (key every frame) only for fluid, hair, tails |
| Staging, appeal, exaggeration | silhouette check in Workbench flat, push the key poses 10 to 20 % past natural |
| Secondary action | one small extra (a blink, a swaying tail) that never competes with the main action |

## IK/FK switch with a snap (checked)

Control bones `FK.*` and `IK.*`, deform bones `DEF.*` that copy both: the FK copy at influence 1, the IK copy blended by a driver from a custom property.

```python
for d, src in (("up", "IK.up"), ("fore", "IK.fore"), ("hand", "IK.target")):
    c1 = P["DEF." + d].constraints.new('COPY_TRANSFORMS'); c1.target = arm; c1.subtarget = "FK." + d
    c2 = P["DEF." + d].constraints.new('COPY_TRANSFORMS'); c2.target = arm; c2.subtarget = src
    drv = c2.driver_add("influence").driver; drv.type = 'AVERAGE'
    v = drv.variables.new(); v.name = "sw"; v.type = 'SINGLE_PROP'
    v.targets[0].id = arm; v.targets[0].data_path = 'pose.bones["switch"]["ik"]'
```

Snap IK to FK **before** switching, or the hand jumps (0.62 m in the test):

```python
W = arm.matrix_world
elbow = W @ P["FK.fore"].head
P["IK.target"].matrix = W.inverted() @ (W @ P["FK.hand"].matrix)
mid = ((W @ P["FK.up"].head) + (W @ P["FK.hand"].head)) / 2
P["IK.pole"].matrix = W.inverted() @ Matrix.Translation(elbow + (elbow - mid).normalized() * 0.4)   # beyond the elbow
def err(deg):                                                # roll the pole until the IK elbow sits on the FK elbow
    ik.pole_angle = math.radians(deg); arm.update_tag(); bpy.context.view_layer.update()
    return ((W @ P["IK.fore"].head) - elbow).length          # ik = the IK constraint on IK.fore
ik.pole_angle = math.radians(min(range(-180, 181, 15), key=err))
```

Test: hand error 0.0000 m, elbow 0.013 m after the 15 degree scan (1 degree steps around the best give less).

- **A driver does not re-evaluate when a script sets the custom property.** Call `arm.update_tag()` then `bpy.context.view_layer.update()` (changing the frame also works).
- **A straight IK chain cannot bend:** give the IK bones a slight bend at rest (6 degrees here) or the reach error stays 5.6 cm.
- Key both rigs on the same frames; bake the DEF bones for games (`blender-rigging/references/deform-rig-method.md`).

## Lip sync

Rhubarb Lip Sync NG (Blender add-on, MIT, v1.8.1, Blender 5.x; paid listing on SuperHive, price per research) maps audio to 5 to 8 mouth shapes on shape keys, bones or action sheets. The Rhubarb tool writes cues as JSON `mouthCues` (`start`, `end`, `value`) `(format from memory)`. Without the add-on, key your own shape keys from cues (checked):

```python
SHAPES = "ABCDEFGHX"                                  # Rhubarb mouth shapes; X = rest
for t, shape in cues:                                 # [(0.25, "B"), (0.40, "C"), ...] seconds
    fr = round(t * fps) + 1
    for s in SHAPES:
        kb["mouth_" + s].value = 1.0 if s == shape else 0.0
        kb["mouth_" + s].keyframe_insert("value", frame=fr)
# then set every key CONSTANT: frame 8 read B, 12 read C, 20 read D with no blend between shapes
```

Low-poly faces swap a texture instead (`blender-characters/references/lowpoly-build.md`). Shape keys export as glTF morph targets (`blender-export/references/godot.md`).

## Facial and body acting

- Face: shape keys plus drivers (`blender-rigging/references/shape-keys-drivers.md`); keep the eyes leading the head by 2 to 3 frames.
- Mouth: lower the smile keys while the mouth opens, or it gets wider than the closed mouth allows. Run `mouth_width.py` on the animated file (`blender-characters/references/eyes-mouth.md` section 4).
- Body: weight shift and pantomime before dialogue; hold key poses at least 4 frames so the read lands.

## Learn more

- *3D Animation* chapter (bouncing ball, keyframes, Graph Editor, Action Editor, bones and constraints; 5.2 content, .blend files CC-BY), Blender Studio, https://studio.blender.org/training/blender-fundamentals-45-lts/chapter/blender-5_2-animation/, beginner, free.
- *Animation Fundamentals*, Blender Studio, https://studio.blender.org/training/animation-fundamentals, beginner to intermediate, subscription (7 h; free CC-BY practice rigs in the course page).
- *Mastering Facial Animation*, Blender Studio, https://studio.blender.org/training/, intermediate (free status unverified).
- *Alive!*, Pierrick Picaut (P2Design), https://p2design-academy.com/p/alive-animation-course-in-blender, intermediate, paid ($89 per research).
