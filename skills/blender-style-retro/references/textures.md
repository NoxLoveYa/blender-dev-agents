# Retro textures: size, palette, dither, vertex colours, atlases

## Sizes and colours per era

| Era | Texture sizes | Colour model | Alpha |
|---|---|---|---|
| PS1 | 64-128, page limit 256x256 | 16 or 256-colour palettes or 15-bit; 5 bits per channel after dither | 1-bit cut-out, additive |
| N64 | 32x32 to 64x64 (see `n64.md`) | 4 / 8-bit palettes or RGBA16 (5/5/5/1) | 1-bit |
| PS2 | many pieces of 64-256 per model; modern one-atlas recreation 512 or less, 1,024 when needed (`ps2.md`) | 8-bit palettes common, 16-bit colour in some games | smooth alpha for hair and leaves |
| DC / GC | 128-256 | RGB565 / RGB5A3 / DXT1 | 1-4 bit |

Use powers of two. Keep one texel size per scene: a 64 px prop beside a 256 px prop shows. Era-independent mechanics (Closest filter, pixel-snapped UVs, margins) are in `blender-uv-texturing/references/pixel-textures.md`.

## Painting

1. Paint **at final size**, 1 brush pixel = 1 texel. Never paint large and shrink: it blurs the hard pixel edges that
   define PS1.
2. In Blender: Texture Paint mode, Tool Settings > Image Paint `interpolation = 'CLOSEST'` (property
   `scene.tool_settings.image_paint.interpolation`, values `LINEAR` / `CLOSEST`, verified) so the view matches the render,
   and a hard brush with no falloff. For pixel work an external pixel editor (Aseprite, Krita, GIMP pencil) is easier.
3. Straight lines: horizontal and vertical texel lines stay crisp, diagonals blur under filtering. Lay bands out as
   straight strips (`lowpoly-character/references/style-psx-anime.md`).
4. Limit the palette: 4-6 values per hue; keep hue shifts in shadows. Check a flat-colour render for mud.
5. Paint light in: edge highlights on top faces, darker bottoms, ambient occlusion in creases. These are the "lighting".
6. For PS2, stencil-paint from photographs for skin and cloth (see `ps2.md`), then push contrast.
7. Layer order that works for characters (KeyframeChef): greyscale values first (carry detail you did not model), a flat
   colour layer in Hard Light on top, then an overpaint layer. Give each region one dominant hue (WUSHIN).
8. Painted light is the lighting: with an unlit material (`render-presets.md`, `make_unlit_material`) every shadow and
   highlight must be in the texture; the Kingdom Hearts / FFX models have no real-time light at all.

## PS1 dither (script)

The console added a 4x4 offset by screen position to each 8-bit channel, then kept 5 bits. This applies the same to a
rendered PNG. Needs `_load_bytes` and `_save_bytes` from `render-presets.md`. Verified: output uses exactly the 32
levels a 5-bit channel allows (`(v << 3) | (v >> 2)`), and no pixel moves more than 8 levels.

```python
_PSX_DITHER = ((-4, 0, -3, 1), (2, -2, 3, -1), (-3, 1, -4, 0), (3, -1, 2, -2))

def psx_dither(path_in, path_out):
    import numpy as np
    px = _load_bytes(path_in)
    h, w = px.shape[:2]
    rgb = np.rint(px[:, :, :3] * 255).astype(np.int32)
    ys, xs = np.mgrid[0:h, 0:w]
    off = np.array(_PSX_DITHER)[(h - 1 - ys) % 4, xs % 4]      # image rows run bottom-up
    q = np.clip(rgb + off[:, :, None], 0, 255) >> 3            # 5 bits per channel
    px[:, :, :3] = ((q << 3) | (q >> 2)) / 255.0
    _save_bytes(px, path_out)
```

Offset table from the psx-spx GPU page. Dither the **low-res** render, then upscale (dither before upscale keeps the
4x4 pattern one texel wide). To dither a texture instead, run the same function on the texture PNG; the pattern then
follows the texture, not the screen (cheaper, less accurate).

Heavy dither reads as screen-door noise: on authored textures keep it light, as the character skill advises (about 0.2).
Other options: Blender's own `render.dither_intensity` is random noise, not ordered (set it to 0); the compositor has no
ordered-dither node; PSX Retro Tools and DitherNote are add-ons with Bayer, Floyd-Steinberg and Atkinson (see
`blender-addons`, not tested here).

## Vertex colours as lighting

- Add: `mesh.color_attributes.new("Color", 'BYTE_COLOR', 'CORNER')` (types and domains verified; `FLOAT_COLOR` with
  `'POINT'` also works). Paint in Vertex Paint mode, or bake ambient occlusion straight into them:

```python
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32
sc.render.bake.target = 'VERTEX_COLORS'           # also 'IMAGE_TEXTURES'
ca = obj.data.color_attributes.new("Color", 'FLOAT_COLOR', 'POINT')
obj.data.color_attributes.active_color = ca       # the bake writes the active attribute
bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True)
bpy.context.view_layer.objects.active = obj       # object needs a material slot
bpy.ops.object.bake(type='AO')
```

  Result on a subdivided floor with a cube on it: values from 0.0 (under the cube) to 1.0; re-render in EEVEE with the
  unlit material (`gain=2` treats 0.5 as neutral, so use `gain=1` for baked AO).
- Vertex colour is **linear** in Blender; a "128 grey" console value is 0.5 sRGB, about 0.21 linear.
- Gouraud look = the colour gradient across a big triangle; do not bake it into the texture.

## Atlases

- One atlas per character or room; pack islands (`blender-uv-texturing`), keep a 1-2 texel gap, and keep all islands
  axis-aligned.
- PS1 hardware used 256x256 pages; one page per object keeps a draw call cheap. For stills this does not matter, but the
  limit is part of the look.
- PSX Retro Tools can bake a whole scene to one low-res atlas (add-on page; not tested).
- Characters from PS1 up to PS2: equal texel density everywhere except the face (about double) and the back of the head
  (smaller). One atlas, or two 128 px maps, is enough for the style; extra texture sets were overkill (KeyframeChef).
  Original PS2 games used many small textures (64-256); a modern single atlas of 512 or less, 1,024 when the detail
  needs it, is the practical stand-in (WUSHIN, ikamu64). Eyes and mouth used as stickers can sit on their own
  full-resolution texture (ikamu64).

Sources: *How I Learned to Create Retro Game Characters*, KeyframeChef, https://www.youtube.com/watch?v=1FteWqBSg4c;
*How To Make PS2 Graphics*, WUSHIN, https://www.youtube.com/watch?v=L5K6BovdOsc; model workflow page, ikamu64,
https://ikamu64.neocities.org/pg/ikamu3dmodelworkflow.
