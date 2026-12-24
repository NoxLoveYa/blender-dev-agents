# Hand-painted textures

Light and form painted into the colour texture, on an almost unlit material. Operators, enums and node names checked in Blender 5.3.1 headless; workflow steps come from the sources named inline. Numbers not marked "measured" are starting values.

## Pipeline

1. **Blockout**: box-model the large shapes. A 1 to 2 loop bevel or a Bevel modifier gives an edge band to paint highlights on.
2. **Optional sculpt and retopo** for organic or ornate props; chisel contact points in sculpt, then retopo (hand-draw quads, even density), as in the WoW tower devlog.
3. **UV**: one uniform texel density across pieces. Use two texture sets when the detail differs (stone body, gold trims); each set stays at the same density (Dimitrov). 1,024 to 2,048 for heroes, 256 to 512 for small props (estimate, unverified). Straight, rectangular islands for bands keep painted lines crisp.
4. **Bake the helpers**: ambient occlusion from the sculpt or the low mesh. Blender: Cycles, Bake type AO (`bpy.ops.object.bake(type="AO", target="IMAGE_TEXTURES")` or `target="VERTEX_COLORS"` into a `BYTE_COLOR` corner attribute; both enums verified, the vertex-colour AO bake ran). Use it as a dark layer: the right darkness and a soft blur beat dense noise and give instant depth (Dimitrov).
5. **Base**: a neutral flat colour or a tiling base material. Trick (Dimitrov): take a realistic PBR concrete, scale its UV tiling very small so details are oversized, keep only Base Color, drop the normal, roughness and height channels. It gives blurry, stylized stone to paint over.
6. **Paint** in layers: greyscale value first, then colour; then big lights and darks, then cracks, edge highlights and the focal details. Use a hard-edged brush and large arm-driven strokes for energy; avoid too many small brushes (Dimitrov).
7. **Adjust the whole**: levels or hue shift to move from warm to cold when it clashes with the scene; lower the base value if the base is too light; compare against the concept art and in-game references often.
8. **Preview in the target lighting** as early as possible; tweaks come from seeing the texture on the real geometry.

## Painting in Blender

- Material with a Principled BSDF; add a paint slot (Texture Paint mode, Tool Settings > Texture Slots > Add, menu path unverified), or
  `bpy.ops.paint.add_texture_paint_slot(type="BASE_COLOR", slot_type="IMAGE", name="color", width=1024, height=1024, color=(0.5, 0.5, 0.5, 1.0), alpha=False, generated_type="BLANK", float=False)`. Run in Texture Paint mode with an active object and a material (ran, adds an Image Texture node; image is lost unless saved: Image > Save).
- `slot_type="COLOR_ATTRIBUTE"` paints a vertex colour instead (`domain` `POINT` or `CORNER`, `data_type` `BYTE_COLOR` or `FLOAT_COLOR`); good for low-poly and large flat props.
- Texture Paint mode: viewport mode menu, or `bpy.ops.paint.texture_paint_toggle()`; use X symmetry for characters and Stabilize Stroke for clean lines.
- Round trip to an external painter (Substance Painter, Krita, Photoshop) is common in WoW-style devlogs; see `blender-uv-texturing` for the export and bake steps.
- Painting into a Grease Pencil-style comic look is separate: `outlines.md` and `halftone-and-stepped.md`.

## Material setups

| Setup | Nodes | Use |
|---|---|---|
| Painted, lit softly | `Image Texture.Color -> Principled.Base Color`; Roughness 1; Specular IOR Level 0 (identifier `Specular IOR Level`) | Props that should take the scene light a little |
| Fully painted, unlit | `Image Texture.Color -> Emission.Color -> Material Output` | Light baked entirely into the paint; use with care in a lit scene |
| Tint under a baked AO | `Image Texture -> Mix(Multiply)(B = AO colour attribute via ShaderNodeVertexColor)` | Keep painted colour and add a live AO layer |
| Fresnel accent | `Layer Weight.Facing -> Color Ramp(Constant) -> Mix(Add)` on the base colour | Rim of bright colour (single source: 80.lv) |

## Colour and light

- Test on Standard view first; AgX flattens saturated colour (measured: red 0.906 to 0.784). If the image looks washed, switch to Standard or Khronos PBR Neutral (`sc.view_settings.view_transform`).

## Checks

- Greyscale render: the form still reads without hue.
- Painted light agrees with the scene light; lock the light direction before painting shadows.
- Flat-light render (Workbench Flat, `flat-render.md`): what you see is only paint.
