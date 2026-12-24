# Clay material and stop-motion timing

Built and rendered in Blender 5.3.1 headless and the render was inspected; the numbers are starting values from that one test, not from a production. Third-party notes are marked single source.

## Material

```
Texture Coordinate.Object -> Noise A (Scale 6, Detail 3, Roughness 0.6) --------\
Texture Coordinate.Object -> Noise B (Scale 90, Detail 1) -> Math(Multiply 0.25) -> Math(Add) -> Bump(Strength 0.35, Distance 0.02).Height
Bump.Normal -> Principled.Normal ; Principled.BSDF -> Material Output.Surface
Principled: Base Color a muted, slightly desaturated tone, Roughness 0.65, Subsurface Weight 0.15, Specular IOR Level 0.3
```

- Verified idnames: `ShaderNodeTexNoise` (`noise_dimensions` 1D to 4D; inputs Vector, W, Scale, Detail, Roughness, Lacunarity, Offset, Gain, Distortion), `ShaderNodeBump` (Strength, Distance, Filter Width, Height, Normal), `ShaderNodeBsdfPrincipled` (`Subsurface Weight`, `Roughness`, `Specular IOR Level`).
- Result: matte, soft dents and fine grain visible in Eevee and in Cycles with AgX (rendered and viewed). The fine grain should stay small: the large, low-frequency noise makes the clay, the fine one only breaks the highlight. High-frequency noise at full strength reads as dirt.
- Three bump scales are common: big dents, fingerprints, small surface imperfections (CG Boost lesson, single source).
- **Fingerprints**: either an image of a fingerprint as a bump (best), or a procedural stand-in: `Wave Texture (wave_type RINGS, rings_direction SPHERICAL, wave_profile SIN, scale 20, distortion 4)` multiplied by a low-frequency Noise mask, fed into a second Bump node at low strength (idnames verified, look unverified). Use a few scattered prints rather than everywhere.
- Use Object coordinates (or UV) so the bump stays on the model when it moves; Generated also works on stretched models.
- Real displacement (Cycles) gives true silhouette wobble: Displacement node (`ShaderNodeDisplacement`, inputs Height, Midlevel, Scale, Normal) plus the material's displacement method set to Displacement and Bump (setting name unverified); keep it subtle. One artwork thread used subsurface plus subtle true displacement alongside bump (single source).
- SSS: `Subsurface Weight` 0.1 to 0.2 softens shadow edges; raise Scale only for thin parts; Radius slightly warmer than the base colour. Subsurface is rendered with Cycles; Eevee approximates it (unverified for 5.3).
- Add small lumps with a Displace modifier or sculpt; make the object slightly asymmetric on purpose.
- Joints: pressed-together clay is a surface effect. Keep the body one closed mesh and sculpt or bump a crease and a small dent where limb and torso would meet; hat, hair and clothes are their own pieces with a small overlap.

## Stop-motion timing

1. **Animation on twos or threes**: add a Stepped F-curve modifier to every fcurve, `frame_step = 2`, `frame_offset = 1` (holds frames 1-2, 3-4; verified in `t7.py`). Same step for the whole character. In 5.x the fcurves are in a channelbag per slot: `anim_utils.action_get_channelbag_for_slot(action, slot).fcurves` (see `blender-npr/references/halftone-and-stepped.md`).
2. **Change the noise with the pose**: make the Noise Texture 4D and drive its `W` input with a driver so the grain "boils" every 2 frames:

```python
no.noise_dimensions = "4D"
w = next(s for s in no.inputs if s.identifier == "W")
d = w.driver_add("default_value").driver
d.type = "SCRIPTED"; d.expression = "floor((frame - 1) / 2)"   # steps with the pose pairs
```

Measured with `floor(frame/2)`: the evaluated W was `0, 1, 1, 2, 2, 3, 3, 4` for frames 1 to 8 (read through `material.evaluated_get(depsgraph)`; reading the original datablock returns 0). Use `(frame - 1)` so pairs start on frame 1. Match the step to the pose step so bump and shape stay in sync (Kin Klei docs, single source).
3. **Wobble**: add a second small stepped change to the shape: stepped shape keys or a Displace modifier with a stepped texture offset (unverified).
4. Render at 24 fps; the holds come from the keys, not the frame rate.

## Light, camera, colour

- Light: one large soft area or Sun with a large `angle`, plus a bounce fill; low contrast, a little warm. Avoid crisp specular on the clay.
- Camera: miniature scale (small objects, short distance), shallow depth of field (`camera.dof.use_dof = True`, `aperture_fstop` about 2.0 to 4.0), a warm slightly dusty tint.
- Engine: Cycles (subsurface, soft light); Eevee works for previews.
- View transform: AgX or Khronos PBR Neutral (see `painted-clay-presets.md`); under Standard the highlights clip and the surface looked like plastic.

## When it looks wrong

Plastic: roughness too low or a small hard light. Dirt: fine noise too strong. Wax: subsurface too high. Swimming surface: noise not on Object coordinates. Flicker against the motion: pose step and noise step differ.
