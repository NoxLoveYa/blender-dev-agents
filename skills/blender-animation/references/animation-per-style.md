# Animation that matches the art style

Checked headless on 5.3.1 unless marked. The look of each style: `blender-style-lexicon`. Cycles, loops and root motion for games: `cycles.md`, `game-export.md`.

| Style | Frame rate and keying | Blender setup |
|---|---|---|
| Anime, limited | 24 fps on twos or threes, holds, fast moves on ones | Constant keys or the Stepped modifier |
| Spider-Verse mix | characters on twos, camera smooth or stepped per shot | `blender-style-toon/references/spiderverse.md` |
| Stop motion, clay | 12 poses a second (twos at 24) | Stepped plus a boiling texture: `blender-style-stylized/references/clay.md` |
| PS1 | rigid segments or hard skinning, 15 to 30 fps clips | one bone per vertex, few bones |
| PS2 | smooth skinning, 30 fps `(no source)` | normal weights, game rates |
| Cartoon 3D | smooth 24 fps, big squash and stretch | scale keys on controls (render) |
| Realistic, mocap | 24 fps film, 30 fps game | retarget and clean, Bezier |
| Game | 30 fps clips, loops, in place or root motion | `game-export.md` |

## Anime and limited: twos, holds, smears

Two ways to the same look:

- **Keys every 2 frames, interpolation Constant** (the "traditional" way): pose, hold, pose. Turn motion blur off for this look (`scene.render.use_motion_blur = False`).
- **Stepped modifier** on every F-curve: the animation stays smooth in the keys and plays stepped.

```python
for fc in channelbag(rig).fcurves:                  # slotted actions: blender-scripting/references/api-changes.md
    m = fc.modifiers.new('STEPPED'); m.frame_step = 2.0; m.frame_offset = 1.0
```

Measured on a straight line 0 to 24 over frames 1 to 25: `frame_offset = 1` read 0, 0, 2, 2, 4, 4, 6, 6 for frames 1 to 8 (frames 1-2, 3-4 hold); `frame_offset = 0` read 0, 1, 1, 3, 3, 5, 5, 7 (frame 1 alone, then 2-3, 4-5). Properties: `frame_step`, `frame_offset`, `use_frame_start`, `frame_start`, `use_frame_end`, `frame_end`. The glTF exporter samples every frame, so the steps survive (25 samples, same values); the modifier itself is Blender-only. A strip's Stepped modifier exists only in the UI (NLA sidebar > Modifiers): `NlaStrip.modifiers` has no `new()`, so add it to the curves by script.

- Hold poses longer (4 to 8 frames) and key fast moves, impacts and mouth shapes on ones: one Stepped step size per whole action cannot do this, so use Constant keys for those parts.
- **Smear**: a one-frame distorted in-between (stretched mesh, a smear shape key) keyed Constant for 1 frame between two poses. Guilty Gear Xrd goes further: no interpolation, every frame a deliberate pose, about 500 bones per character, a small mesh deform on every key (`blender-style-toon/references/spiderverse.md`).
- 12 fps from a 24 fps scene: Output > Frame Range > Time Stretching, `render.frame_map_old = 100`, `frame_map_new = 50`, or step the keys `(Blender Artists thread, single source)`.
- Lip sync on ones with Constant shape keys: `character-craft.md`.

## PS1 and PS2

Sourced facts: FFVII characters were segments each 100 % weighted to one bone, and some rigs were only linked pivots (Polycount). PS1 skinning is one bone per vertex; a homebrew PS1 engine bakes bone matrices at 15 fps by default, 10 to 20 bones per character (SplashEdit docs). Crash Bandicoot instead stored every vertex of every frame at 30 fps, compressed, which allowed squash and stretch and per-frame faces (Andy Gavin). FF battles ran at 15 fps (ResetEra, single source).

In Blender:

- Weights: each vertex 1.0 to one bone (`blender-rigging/references/weights.md`, then Limit Total 1). Do not smooth across joints; build the mesh so the joint reads (`blender-style-retro/references/psx.md`).
- Rate: key on twos in a 30 fps scene for 15 poses a second; keep moves big and short.
- No blending in the engine is our assumption `(no source)`: design clips to start and end from the same pose.
- Vertex animation: bake shape keys per frame (`blender-simulation/references/bake-for-export.md`).

## Cartoon squash and stretch

Scale along the motion by k, the other axes by `1/sqrt(k)` to keep volume (arithmetic; for example 1.3 and 0.877). Render: scale keys on control bones or a Stretch To constraint. Game: no bone scale (`blender-rigging`), so use a shape key per squash pose, or bake. Exaggerate timing before shape (`character-craft.md`).

## Realistic and mocap

Retarget (`mocap-retarget.md`), fix foot contacts with IK, then clean (`action.clean`, threshold 0.001 to 0.01) and keep Bezier. Constant only where the story wants a hold. Sources and licences: `motion-libraries.md`.

## Game clips: root motion or in place (checked)

Decide per character before keying (`blender-animation` rule 5). To turn a travelling clip into an in-place one, flatten the travel axis of the hips curve and keep sway and bob:

```python
fy = [f for f in channelbag(rig).fcurves if f.data_path.endswith("location") and f.array_index == 1][0]
travel = fy.keyframe_points[-1].co[1] - fy.keyframe_points[0].co[1]
for kp in fy.keyframe_points:
    kp.co[1] = fy.keyframe_points[0].co[1]; kp.handle_left[1] = kp.handle_right[1] = kp.co[1]
fy.update()
speed = travel / clip_seconds                       # 1.344 m in 1.00 s -> engine speed 1.34 m/s
```

Quaternius' animation library ships both versions, and Mixamo offers "In Place" (`motion-libraries.md`). Clip rate 30 fps; loops close on the first key (`game-export.md`).

## Learn more

- *Bouncing ball and the principles*, in *Animation Fundamentals*, Blender Studio, https://studio.blender.org/training/animation-fundamentals, subscription.
- *Inbetweening and stepped animation in Blender*, TURNA, https://geturna.com/en/guides/inbetweening-blender, guide, free.
