# Pixel-art textures, pixel-snapped UVs, retro low-poly (Blender 5.3)

For PS1 / PS2 / N64 and pixel-art 3D. Look rules per console are in `blender-style-retro` (era ranges, dither, vertex snap, render presets). This file covers the texture and UV mechanics.

## Sizes and usual ranges (community defaults, recommendations, no single source)

| Look | Texture | Notes |
|---|---|---|
| PS1 character or prop | 64 to 256 px, one shared atlas, few colours | PSX Retro Tools bakes everything to one atlas |
| PS2 character | original pieces 64 to 256 px; modern one atlas 512 or less, 1,024 when needed (`blender-style-retro/references/textures.md`) | mid-poly geometry carries shape (phatboislumped) |
| N64 | 32 to 64 px, 4 bpp style | see style skill |
| Flat low-poly | 8 to 16 swatch palette | `trims-atlases-vertex-colour.md` |

Texture sizes are powers of two. Keep colours few: palette first, then paint with it. Better-sourced per-era sizes: `blender-style-retro/references/textures.md` (wins where the two differ).

## Filtering: Closest everywhere

1. Image Texture node `interpolation = 'Closest'` (enum verified: `Linear`, `Closest`, `Cubic`, `Smart`).
2. Texture Paint: `tool_settings.image_paint.interpolation = 'CLOSEST'` so strokes show square pixels.
3. Viewport: Preferences > System > `gl_texture_limit` = `CLAMP_OFF` (default) so images are not downscaled; Anisotropic Filtering irrelevant for Closest. Cycles: Render > Simplify > Textures limit must stay off (`scene.render.use_simplify`, `scene.cycles.texture_limit` and `texture_limit_render`; property names verified, "off" value is `'OFF'` (unverified)). `scene.render.anisotropic_filter` exists for the render.
4. Engine side: Nearest filter, no mipmaps, no anisotropic. Godot: `texture_filter = Nearest`; set on the material or Project Settings (see `character-to-godot`). The pixel look dies if the engine filters.
5. Render output: upscale with nearest-neighbour; Film Filter Size (`scene.render.filter_size`, default 1.5 px, verified) lower or 0 gives harder pixels (research note: the effect is unverified).
6. View transform `Standard` for flat colours (`blender-render`).

## Pixel-snapped UVs

A UV vertex sits on a texel border when `u * width` and `v * height` are integers. Snapped UVs stop colour smear from filtering and keep a pixel region exactly one face.

| Way | How |
|---|---|
| By menu | UV Editor > select all > UV > Snap > **Selected to Pixels** (`uv.snap_selected(target='PIXELS')`, in the `Shift+S` UV snap pie). Needs the image loaded in the UV Editor |
| While dragging | enable UV snapping `Shift+Tab`, `snap_uv_element = 'INCREMENT'` (enum has `INCREMENT`, `GRID`, `VERTEX`) and `use_snap_grid_absolute = True` (Absolute Grid Snap), all on `scene.tool_settings`; properties verified, effect in the UV editor unverified (no GUI) |
| Grid guide | UV Editor Overlays popover > Guides > grid shape **Pixel** (`SpaceUVEditor.grid_shape_source = 'PIXEL'`, enum `DYNAMIC`, `FIXED`, `PIXEL`) so grid lines sit on texel borders; `show_grid_over_image` draws it over the image. Menu wording unverified |
| By script | `u = round(u * W) / W`, `v = round(v * H) / H` for every loop UV |
| Cursor | UV > Snap > Cursor to Pixels |

Script (rounding UVs on a mesh; texture size W x H; verified on the default cube at 64 x 64, all UVs ended on texel borders):

```
uv = me.uv_layers.active.data
for d in uv:
    d.uv.x = round(d.uv.x * W) / W
    d.uv.y = round(d.uv.y * H) / H
```
To spot warping after snapping, assign a generated grid (`images.new(...).generated_type = 'COLOR_GRID'` or `'UV_GRID'`, enum verified) and look for squares that shear; straighten the topology rather than the UVs (KeyframeChef, https://www.youtube.com/watch?v=1FteWqBSg4c; the creator uses a grid without numbers).
Checks: `SpaceUVEditor.pixel_round_mode` (`DISABLED`, `CORNER`, `CENTER`; verified enum) controls how the UV editor rounds display and moves, so pick `CORNER` to align to texel corners. Islands then sit on integer boundaries.

## UV layout for pixel assets

1. Unwrap with seams as usual (`uv-unwrap.md`); rotation may stay on but rotating by non-90 degrees makes diagonal pixels: use `rotate_method='CARDINAL'` or `AXIS_ALIGNED`.
2. Average Islands Scale, then scale the whole set so one pixel density is a whole number of texels per face.
3. Pack with `margin_method='ADD'` and a margin of 1 to 2 px divided by the image size (e.g. 2 / 128 = 0.0156), rotation off. The 2.8-era tutorial value `margin 0.05` is a UV-space value: check against your texel size (single source, 2.8).
4. Snap to pixels. Re-check the stretch overlay: pixel snapping moves vertices by up to half a texel.
5. Padding of 1 to 2 px is enough with Closest and no mipmaps (`lowpoly-character` notes).
6. Face texture (characters): a front projection onto a 128 x 64 strip with the centre line at u = 0.5 and eye rows on pixel rows; tilt an eye by moving UV vertices a pixel or two (character pipeline).
7. Painted PS2 faces (Kingdom Hearts / FFX look): select the face polygons, front view `Numpad 1`, `UV > Project from View` (`uv.project_from_view(orthographic=True)`), so the face is painted as drawn; give it about twice the texel density of the body (`blender-style-retro/references/ps2.md`).

## Painting pixels

- Blender: Image Editor Paint mode with the **Paint Pixel Art** / **Erase Pixel Art** brushes (5.0; they work only in the Image Editor, not the 3D view), image 64 to 128 px, Closest interpolation, size 1 to 3 px, no soft brushes (`texture-painting.md`).
- Aseprite (pixel art editor, paid / source-available; price unverified), Krita (free, has a pixel brush), GIMP: paint, export **PNG** (RGBA, no colour profile, no dithering unless wanted), then in Blender: Image > Reload (`image.reload`) after each save. Point the image at the file with a relative path so the reload sees updates.
- Palette: pick a small palette (LOSPEC palettes such as bubblegum16 are used in the Wintermute tutorial, single source). Keep palette strips as the texture in a palette workflow.
- Dithering: bake a Bayer or checker dither into the texture if needed; a render-time dither is the style skill's job.
- ArmorPaint 1.0 lists pixel-perfect painting as a requested future feature, not a current one (CGinterest, Oct 2026): not for pixel work yet.

## Transparency without blur

Alpha cut-outs (fences, leaves): image Alpha into Principled Alpha with `Math(GREATER_THAN, 0.5)` for hard edges; Material Render Method `DITHERED`; Image `alpha_mode = 'STRAIGHT'`; leave a 1 to 2 px colour border around cutouts so Closest sampling does not pull black into the edge.

## Exports

glTF: texture sampler settings (nearest) are an exporter and engine issue: check the engine's import. Embedded textures keep the PNG; relative paths for FBX. For Roblox and Godot specifics: `character-to-godot`, `character-to-roblox`, `blender-export`.

## Traps

- Texture looks blurry in the viewport: `interpolation` still `Linear`, or Viewport Shading Texture filter; check the node.
- Texture looks blurry in Eevee render but not in the viewport: Film Filter Size or Simplify Texture Limit.
- Pixels uneven in size across a model: texel density differs; Average Islands Scale.
- Islands shift half a pixel after snapping: use `pixel_round_mode='CORNER'` and snap again.
- A pixel-art texture drawn at 1024 px "looks sharp but is huge": scale the image down; low resolution is the style.
