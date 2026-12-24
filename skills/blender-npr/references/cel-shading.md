# Cel shading in Eevee: two routes

Verified in Blender 5.3.1 headless. Eevee only: in Cycles the Shader to RGB chain renders flat colour, the light nodes render black, only Toon BSDF (Cycles, `ShaderNodeBsdfToon`, inputs Color, Size, Smooth, component DIFFUSE or GLOSSY) gives bands.

## Route A: Shader to RGB (classic)

```
Diffuse BSDF -> Shader to RGB -> Color Ramp(Constant) -> Emission(Color) -> Material Output.Surface
```

- Ramp: stop 0 = shadow colour, second stop at position 0.45 to 0.5 = lit colour. Measured: two flat tones, hard edge.
- Texture: multiply the base texture by a shadow tint (a light violet such as `E7DDF3`) for the shadow side, then Mix the lit and shadow versions with the ramp output as factor. Lit side keeps the texture colour.
- Shade Smooth on the mesh first (`bpy.ops.object.shade_smooth()`).
- It sees **every light and the world light**, summed before the ramp. Two lights merge into one lit area; add lights and the terminator moves. Ambient is free: world colour lifts the shadow tone (measured: world only, no sun, still gives a tone).
- Limits: Shader to RGB breaks Alpha Clip/Hashed, SSS and screen-space effects on the upstream shader. Passes (Diffuse Light and so on) do not hold the toon result.
- Python: `ShaderNodeShaderToRGB` (in `Shader`, out `Color`, `Alpha`), `ShaderNodeValToRGB` (`color_ramp.interpolation = "CONSTANT"`).

## Route B: 5.3 Material Lighting nodes

New in 5.3, Eevee only. Eevee runs the node tree once per light and sums the results; everything per-light must end in **Light Accumulation**.

```
Light Evaluation(Diffuse).Factor -> Color Ramp(Constant) -> Mix(RGBA, Multiply).A
Light Info.Color                                          -> Mix.B
Mix.Result -> Light Accumulation.Diffuse Light
image or colour -> Light Accumulation.Diffuse Color
Light Accumulation.Shader -> Material Output.Surface
```

Measured: two hard tones, lit colour follows the light colour. Node idnames and sockets (identifier names):

| Node | Idname | Inputs | Outputs |
|---|---|---|---|
| Light Info | `ShaderNodeLightInfo` | | Color, Power, Position |
| Light Evaluation | `ShaderNodeLightEvaluation` (`mode` DIFFUSE or GLOSSY) | Position, Normal, Roughness (glossy) | Factor, Mask, Direction, Distance |
| Shadow Raycast | `ShaderNodeShadowRaycast` | Position, Softness | Color (RGBA) |
| Light Accumulation | `ShaderNodeLightAccumulation` | Diffuse Light, Diffuse Color, Glossy Light, Glossy Color, Transmission Light, Transmission Color | Shader |
| Attribute | `ShaderNodeAttribute`, `attribute_type = "LIGHT"` | | Color, Vector, Fac, Alpha |
| Vector Transform (Light Space) | `ShaderNodeVectorTransform`, `convert_from` / `convert_to` accept `'LIGHT'` besides WORLD, OBJECT, CAMERA | Vector (and a `LightIndex` socket that stayed disabled in a LIGHT to WORLD test) | Vector |

- Direction is a unit vector from the surface **to** the light, in world space (measured).
- Factor is a smooth N.L-like gradient. To make the band edge independent of light size and distance, use `Vector Math(Dot Product)(Direction, Geometry.Normal) -> Math(Greater Than, 0.3)`, then multiply by Mask for spot cones.
- Shadows: multiply by Shadow Raycast (Softness 0 = razor edge; its Color is RGBA, so take one channel with Separate Color). **Leave it out** for no self-shadow (faces, skin).
- Brightness: multiply Light Info.Color by Power if lamp wattage should change brightness; skip it to keep the authored colours locked.
- Specular or rim: a second Light Evaluation in Glossy mode -> Ramp(Constant) -> Light Accumulation.Glossy Light.
- Per-light looks: a custom property on a light object, read by Attribute (Light mode) (single source).
- Vector Transform (Light Space) converts coordinates to or from the local space of the light being evaluated (5.3 release notes). Untested idea: it could replace the hand-built World to Object maths in the SDF face chain (`face-normals.md`), because the light's own axes would be the frame. An 80.lv write-up of a 5.3 anime shader (per-light softness, mixed hard and soft shadows, halftone and brush strokes inside the lighting) shows the route is used in practice: https://80.lv/articles/how-to-build-an-anime-toon-shader-with-blender-5-3-s-lighting-nodes (tutorial summary, not a Blender source).
- Shader to RGB evaluates connected BSDFs the way a Blended material does and inherits that material's limits; Transparent BSDF works through it and returns the radiance behind the object (5.3 manual, Supported Nodes). Toon BSDF is listed as unsupported in EEVEE (5.1 manual); use ramps or the light nodes.
- 5.2: lights can be hidden from camera rays in EEVEE with `object.visible_camera` (property verified on objects; the 5.2 notes describe it for lights).
- **Outside Light Accumulation nothing is lit**: Light Evaluation straight into an Emission renders flat white (measured). 5.3 docs and one video say black; check your build.
- **No world light**: world-only illumination renders black (measured). Add ambient yourself: Mix(Add) a constant colour into Diffuse Light.
- Several lights: each light is hard-stepped, then summed (measured two-suns difference against route A). This is the fix for gradients appearing when a second light is added.
- Sockets: look them up by identifier, never by display name (`Mix` has several sockets called Factor):

```python
S = lambda n, i: next(s for s in n.inputs if s.identifier == i)   # Mix: Factor_Float, A_Color, B_Color
O = lambda n, i: next(s for s in n.outputs if s.identifier == i)  # Mix: Result_Color
mix = nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
```

## Choosing

| | Route A | Route B |
|---|---|---|
| Blender | 2.8 to 5.3 | 5.3 and later |
| Lights | summed, one terminator | per light |
| World light | yes | no |
| Shadows | Eevee shadows, always | Shadow Raycast, optional, soft or hard |
| Passes | Shader to RGB breaks upstream passes | Diffuse and Glossy passes survive (single source) |

Use A for files that must open in 4.x or for quick previews; use B for multi-light shots and when shadows must be controlled. Do not mix them without a reason.

## Shading ingredients (both routes)

- **Tones**: one Constant stop per tone. A third stop between lit and shadow gives a half tone on hair, cloth or metal without touching the skin material.
- **Painted shadows and AO**: bake or paint a shadow/AO image and multiply it into the base colour so folds stay when the light moves. With all folds painted in, only one shadow edge moves and no cast shadow is needed on the body.
- **Threshold offset from vertex colour** (Guilty Gear Xrd): add a Color Attribute channel to the ramp factor so artists can force areas lit or dark (0 = always shaded).
- **Two-texture tint**: base map = lit colour, tint map = shade colour; Multiply gives the shaded colour. Flat colour blocks are enough.
- **Rim**: Layer Weight.Facing (not Fresnel) -> Color Ramp(Constant, edge at 0.25 to 0.33) -> Mix(Add). The facing term follows the camera; for a rim that follows a lamp use route B.
- **Metal**: matcap-style image from the normal, or an inverted Fresnel (bright centre) (single source).
- **Hair shine**: a painted mask, hard-stepped, that fills in and out with the view angle. See `hair-eyes.md`.
- **Soft occlusion**: Lightning Boy-style character shaders add AO only in the shadowed area; do it by multiplying AO by the inverted lit mask.
