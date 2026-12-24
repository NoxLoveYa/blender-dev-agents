# Stylised water motion: drivers, loops and held frames

Timing rules for animated stylised water. The shader chains (Voronoi lines, cel steps) are in `water.md`; this file only covers how to move them. Drivers checked headless on 5.3.1.

## Numbers from the sources

- The Toon Water add-on (Superhive, vendor documentation, Blender 4.5 to 5.2) loops its motion over **4 seconds by default: 96 frames at 24 fps**, and offers **Hold Frames 2 or 3** for anime-style timing (new image every 2 or 3 frames). Loop frames = seconds x fps.
- A free 2019 EEVEE tutorial (ChrisKearford on BlenderNation, Blender 2.8): a plane subdivided into a modest grid, displaced by a cloud texture with strength 0.1 to 0.2, and the texture scrolled by a driver on the Mapping Y location, `frame * 0.001`.

## Drivers (checked)

Put the driver on a Mapping node's `Location` input, index 1:

```python
fc = mapping.inputs["Location"].driver_add("default_value", 1)
fc.driver.type = 'SCRIPTED'
fc.driver.expression = "floor(frame / 3) * 3 * 0.01"      # holds each value for 3 frames
```

| Expression | Result at frames 1 to 7 | Use |
|---|---|---|
| `frame * 0.01` | 0.01, 0.02, ... 0.07 | smooth scroll |
| `floor(frame / 3) * 3 * 0.01` | 0, 0, 0.03, 0.03, 0.03, 0.06, 0.06 | motion on threes; steps land on multiples of 3 |
| `(frame % 96) * 0.01` | frame 96 gives 0.0, frame 97 gives 0.01 | restarts every 96 frames |

## Traps

- **A Stepped F-curve modifier on a driver does not hold frames.** Checked: `fc.modifiers.new('STEPPED')` with `frame_step = 3` made the driver read 0 at every frame, because the modifier steps the driver's value, not the time. Step inside the expression instead.
- **A wrapped scroll still jumps.** `frame % 96` restarts the scroll at frame 97, so the picture jumps unless the texture repeats exactly over the distance scrolled (choose the distance equal to one texture period, or crossfade two copies). A loop that is also meant to tile in the engine: bake one loop to a flipbook (`water.md`).
- Drivers read the scene frame: render an animation, not a still, to judge the motion.
