# Ghibli-like painterly scenes

Node idnames, enums and render results checked in Blender 5.3.1 headless (`t9.py`, `t7.py`); the look recipes are from tutorials (single source) and are marked where unverified. Signature of the look: hard-edged cel characters on soft, hand-painted backgrounds with visible brushwork, warm soft light, hue-shifted shadows. There is no single Ghibli house style; backgrounds are painted per film. Ni no Kuni cutscenes are the nearest game reference.

## Plan

| Part | Approach |
|---|---|
| Characters | Cel shading (`cel-shading.md`), thin outline (`outlines.md`), 5,000 to 15,000 triangles, two or three tones, warm lit colour with a cool shadow |
| Backgrounds | Painted image as Emission colour on simple geometry or planes; shadows painted in; no PBR specular |
| Sky and clouds | World colour for the base blue, clouds as painted planes far from the camera for parallax |
| Surface texture | Procedural paint and hatching shaders (below), or the Kuwahara filter in the compositor |
| Colour | View Transform Standard (see `render-presets.md`); AgX mutes painted colour |

## Painted background as Emission

```
Image Texture(Color) -> Emission.Color ; Emission -> Mix Shader.2 ; Transparent BSDF -> Mix Shader.1
Image Texture.Alpha -> Mix Shader.Fac ; Mix Shader -> Material Output.Surface
```

- Emission means the surface ignores light and casts no shading of its own, so the painted shadows are the shadows (BoTW-style grass by Kristof Dedene).
- Keep the textures crisp: Image Texture interpolation `Closest` for line-art style sprites, `Linear` for soft paint.
- Cut-outs (flowers, foliage, clouds, characters as cards): alpha through Mix Shader as above; set Material Properties > Settings > Render Method Dithered (`surface_render_method`). Check shadows and sorting in the final render.
- Parallax: clouds and far foliage as large planes at different depths; keep the camera move small.
- Glow: `scene.eevee` has no bloom property any more (checked). Use a Glare node (`CompositorNodeGlare`, its `Type` is an input socket; Fog Glow or Bloom, option names unverified) with a small size and low threshold.

## Paint shader (from the Nausicaa ink-and-paint breakdown)

Cel base, then paint on top. Each step is a node chain you can add one at a time.

1. Cel: `Diffuse BSDF -> Shader to RGB -> Color Ramp(Constant)`.
2. Hatching: a tileable hatch image, `Mix(Soft Light)` onto the ramp output, `Texture Coordinate -> Mapping(Scale 10)` for density.
3. Paint strokes: `Voronoi(F1 Smooth) -> Color Ramp`, mixed with the shade by `Mix(Soft Light)`, then a second Color Ramp to pick dark green and beige. Scale about 10 for fine strokes.
4. Variable edge: `Noise Texture -> Color Ramp -> Voronoi.Smoothness`, so edges alternate soft and hard like real paint.
5. Speckle: a `Noise Texture` with `noise_type = "MULTIFRACTAL"` (the old Musgrave types now live in Noise Texture), scale 25 to 40, through a ramp, mixed on top.

Procedural hatch (Kristof Dedene, hatching and manga shaders): `Wave Texture (scale 20 to 50) -> Color Ramp(Constant)` for lines; cluster-rotate them by plugging a `Voronoi` colour through `Vector Math(Multiply)` into the Wave Mapping rotation Z; mix a second Voronoi (Distance to Edge) with `Mix(Screen)`. Works with smart UV project or spherical UVs. Screen tones use the **Window** coordinate, which depends on the window ratio: set the pattern's X:Y scale to the render ratio (1080 x 1920 = 3:4).

## Compositor paint look (unverified chain)

`Render Layers -> Kuwahara -> Composite`. Node `CompositorNodeKuwahara` inputs in 5.3: Image, Size, Type, Uniformity, Sharpness, Eccentricity, High Precision. Anisotropic type gives brush-stroke flow; start with Size 4 to 8 on the background render pass only, so character lines stay sharp (render backgrounds and characters in separate view layers). Slow on large frames.

## Rules of thumb

- Painted backgrounds: 1,024 to 2,048 textures (lexicon estimate, unverified). Do not mix in photo textures.
- Unify colour: one warm key, one cool fill; shadows lean blue or violet.
- Keep specular off or tiny on backgrounds; a hard highlight breaks the paint.
- A uniform clean gradient across a big surface looks like 3D: add a paint or hatch layer.
- Characters need the thinnest outline you can stand, or none (Ghibli backgrounds carry the weight).
