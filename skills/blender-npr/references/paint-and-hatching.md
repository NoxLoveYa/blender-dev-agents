# Painted backgrounds, paint shaders and hatching

Node idnames, enums and render results checked in Blender 5.3.1 headless; the recipes come from tutorials (single source) and are marked where unverified.

Usual split of a painterly scene: characters with a cel shader (`cel-shading.md`) and their own view layer; backgrounds as painted images on simple geometry or planes; sky in the world colour; clouds and far foliage on planes at several depths.

## Painted background as Emission

```
Image Texture(Color) -> Emission.Color ; Emission -> Mix Shader.2 ; Transparent BSDF -> Mix Shader.1
Image Texture.Alpha -> Mix Shader.Fac ; Mix Shader -> Material Output.Surface
```

- Emission means the surface ignores light and casts no shading of its own, so the painted shadows are the shadows (grass method by Kristof Dedene).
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

## When it looks wrong

- Characters soften too: the Kuwahara filter ran on the full image instead of the background layer.
- A large clean gradient gives the 3D away: add a paint or hatch layer to it.
- A hard highlight breaks the paint: Specular IOR Level 0 or Emission on backgrounds.
- Colours look muted: the view transform is still AgX (`render-presets.md`).
