# Spider-Verse-like 2D look

3D that reads as hand-made: graphic shading, halftone, drawn lines, motion on twos, compositor offsets. The film builds the look per shot, not with one shader. Node chains and the stepped modifier below were run in Blender 5.3.1 headless (`t7.py`, `t14.py`); compositor chains are marked (unverified).

## 1. Graphic shading

Cel ramp as in `cel-shading.md`. Spider-Verse-like variant (Swift Blender): `Diffuse -> Shader to RGB -> Color Ramp(Constant, black to grey, white stop slid left) -> Mix(Multiply) with the texture`.

### Halftone dots in the shadow (verified render)

```
Texture Coordinate.Window -> Mapping(Scale 40,40,40; Rotation Z 45 deg) -> Voronoi(2D, F1, Euclidean, Randomness 0).Distance
shade       = Separate Color(Shader to RGB.Color).Red
radius      = (1 - shade) * 0.75
dots        = Math(Less Than)(Voronoi.Distance, radius)
colour      = Mix(RGBA)(Factor = dots, A = lit colour, B = dot colour) -> Emission -> Material Output
```

Measured on a sphere: dots grow where the surface is dark and shrink to nothing where it is lit, in a 45 degree grid (Window-space scale 40, 256 px render). Use Randomness above 0 for a printed, uneven look. For dots only in a chosen band, put a `Math(Greater Than)` plus ramp mask in front (Class Creatives) and multiply the result onto the base colour.

- The **Window** coordinate stays fixed to the screen: the dots do not swim, but they ignore the camera moving. Use Generated or Object for dots that stick to the model. Set the X:Y scale to the render aspect or the dots become ovals.
- Halftone in the 5.3 route: use Light Evaluation Factor in place of the shade, then multiply by Light Info Color (unverified).

## 2. Animate on twos

Keys on every other frame: Graph Editor > Sidebar (N) > Modifiers > Add Modifier > Stepped Interpolation. In Python:

```python
from bpy_extras import anim_utils
cb = anim_utils.action_get_channelbag_for_slot(obj.animation_data.action, obj.animation_data.action_slot)
for fc in cb.fcurves:
    m = fc.modifiers.new("STEPPED"); m.frame_step = 2; m.frame_offset = 1
```

- Measured on a 1-to-25 key pair: `frame_offset = 1` holds frames 1-2, 3-4, 5-6 (values `0, 0, 0.2, 0.2, 0.74, 0.74`); `frame_offset = 0` holds 2-3, 4-5 and changes on the first frame. Use offset 1 if the shot starts on frame 1.
- In 5.x the action has no `fcurves` attribute; fcurves live in a channelbag per slot (as above). Older scripts break.
- Step rotations and limbs. Do **not** step the camera or the position of anything the camera follows: it stutters (Swift Blender; Arc System Works did the same, backgrounds move at the full rate).
- Hold impact frames longer or skip frames for hits ("impact frames", Class Creatives).
- Limited animation (Guilty Gear Xrd): no interpolation between keys, every frame a deliberate pose, about 500 bones per character so every feature can move per key, scale animation for squash and stretch, deform the mesh a little every key so it does not look like a perfect rigid 3D shape, and no simulation.
- `scene.frame_step` is the render step (which frames are rendered), not the stepped look.

## 3. Lines

- **Line Art** in Grease Pencil gives the most control (`outlines.md`): separate Grease Pencil objects per element (character, bridge, vehicle) so each gets its own thickness, with Tint, Offset, Length, Thickness and Noise modifiers (`GREASE_PENCIL_NOISE`, `GREASE_PENCIL_OFFSET`, `GREASE_PENCIL_LENGTH`, `GREASE_PENCIL_THICKNESS`, `GREASE_PENCIL_TINT`) and lowered opacity for an organic line.
- Freestyle outlines everything evenly and has no per-object control; the film look is not Freestyle.
- 5.0 rewrote Grease Pencil (v3, node-based modifiers). 5.0 added render-time motion blur for Grease Pencil (not shown in the viewport); 5.2 made Delaunay the default fill and added Fill Strokes on Line Art.
- Keep one layer for outlines on top, colour in the middle, base at the bottom, all materials lit (not unlit) so the drawing still reacts to light. Avoid painting hard shadows into the model if the light will move.

## 4. Compositor (unverified chains)

Verified node idnames in 5.3: `CompositorNodeLensdist` (inputs Image, Type, Distortion, Dispersion, Jitter, Fit), `CompositorNodeTranslate` (Image, X, Y), `CompositorNodeGlare` (Type is a socket), `CompositorNodeAlphaOver`, `CompositorNodeBlur`, `CompositorNodeDisplace`, `CompositorNodePixelate`, `CompositorNodePosterize`. Mix and Color Ramp are `ShaderNodeMix` and `ShaderNodeValToRGB` inside a compositor tree (`scene.compositing_node_group`).

- Colour misregistration: duplicate the image, Translate each copy 1 to 3 px in opposite directions, tint them blue and purple, combine with Mix(Screen), and weight by the Mist pass so the offset grows with distance (Swift Blender; the film has no depth of field but has chromatic aberration in the background).
- Bokeh dots around lights: Glare (Fog Glow) mixed with a dotted texture as factor.
- Comic grain: Pixelate or Posterize at low strength on a background layer.

Motion on twos, holds and smears per style: `blender-animation/references/animation-per-style.md`.

## Mistakes

Smooth shading with no lines; continuous 24 fps; perfectly clean renders (add halftone, offset, wobble); stepping the camera; AgX washing the flat colours.
