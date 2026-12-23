# Displacement and heightmaps

Verified in Blender 5.3.1 headless unless marked. A heightmap is a grey image: value = height. Engines need the pair (image, real-world min and max in metres, width in metres).

## Bit depth (measured on a 257 x 257 terrain, 41.66 m range)

| Format | Step | Result |
|---|---|---|
| 8-bit PNG | 0.163 m | 215 distinct levels: visible terraces on slopes |
| 16-bit PNG / R16 | 0.00064 m | 13,360 levels, round-trip error 0.0003 m |
| 32-bit float EXR | none | exact (error 0.0) |

Use 32-bit EXR as master, 16-bit PNG or R16 for engines that need it. Never save a heightmap as 8-bit or JPEG. Godot reads PNG as 8-bit only (Terrain3D docs): give Godot EXR or R16.

## Write the three formats from a height array

`H` is (ny, nx) in metres, row 0 = smallest y (south). Get it from a mesh with `np.lexsort((x, y))` (see `gn-terrain-erosion.md`) or from ray casts (`sculpted.md`).

```python
img = bpy.data.images.new("hm", nx, ny, alpha=False, float_buffer=True, is_data=True)
rgba = np.ones((ny, nx, 4), np.float32); rgba[..., :3] = ((H - zmin) / (zmax - zmin))[..., None]
img.pixels.foreach_set(rgba.ravel())
s = scene.render.image_settings
s.file_format, s.color_mode, s.color_depth = "PNG", "BW", "16"
img.save_render("hm16.png", scene=scene)                      # 16-bit grayscale, header says depth 16

img_m = bpy.data.images.new("hm_m", nx, ny, alpha=False, float_buffer=True, is_data=True)
rgba[..., :3] = H[..., None]                                  # metres, not 0-1
img_m.pixels.foreach_set(rgba.ravel())
s.file_format, s.color_mode, s.color_depth = "OPEN_EXR", "BW", "32"   # use "RGB" for Terrain3D
img_m.save_render("hm32.exr", scene=scene)

u16 = np.round((H - zmin) / (zmax - zmin) * 65535).astype("<u2")
np.flipud(u16).tofile("hm.r16")                                # no header: 257 x 257 x 2 = 132,098 bytes
```

Rules:
- **Create the image with `is_data=True` and never change `colorspace_settings.name` after writing pixels**: that wiped a generated image to zeros (EXR came out at 1.8 KB, all zero). With `is_data=True` (Non-Color) the saved 16-bit PNG matched the source under the default AgX view transform, error 7.6e-6 of full scale.
- `image_settings.file_format` items include `PNG`, `OPEN_EXR`, `TIFF`, `HDR`; `color_depth` `'8'`, `'16'`, `'32'`; `color_mode` `BW`, `RGB`, `RGBA`.
- Normalise with the real min and max, write both numbers to a sidecar JSON (`{"min": 0.0, "max": 41.66, "size_m": 1000, "px": 257}`): R16 and PNG keep no height range.
- Orientation: image row 0 saved by Blender is the bottom row, so rows increasing with +y give a north-up image. Raw files (R16) have row 0 = top: flip (`np.flipud`). Unity's import has a `Flip Vertically` option.
- Pixel size: width in metres / (px - 1) is the vertex spacing: 1000 / 256 = 3.906 m.

## Displace modifier (mesh terrain from an image)

```python
bm.loops.layers.uv.new("UVMap"); bmesh.ops.create_grid(bm, x_segments=nx-1, y_segments=ny-1, size=500, calc_uvs=True)
tex = bpy.data.textures.new("hm", "IMAGE"); tex.image = img          # img colourspace Non-Color
md = ob.modifiers.new("Displace", "DISPLACE")
md.texture, md.texture_coords, md.direction = tex, "UV", "Z"
md.mid_level, md.strength = 0.0, zmax - zmin
```

- **`mid_level` defaults to 0.5**: at 0.5 the terrain z range was -20.8 to +20.8 instead of 0 to 41.7. Set 0.0.
- `calc_uvs=True` alone makes no UVs: create the UV layer on the bmesh first (`texture_coords` items: `LOCAL`, `GLOBAL`, `OBJECT`, `UV`).
- A 257 x 257 grid displaced from its own heightmap reached 41.5 m of 41.66 m: UV 0..1 spans the image edge to edge, so border vertices sample half a texel inside. Use a plane with one more vertex row, or accept 0.4 %.
- Strength = the real height range in metres (the map is 0..1). For a Gaea map normalised over 0..2500 m, strength 2500.

## Render displacement (Cycles)

Material: `Image Texture (Non-Color) -> Displacement(Midlevel 0.0, Scale = height range m) -> Material Output.Displacement`. `ShaderNodeDisplacement` inputs: `Height`, `Midlevel`, `Scale`, `Normal`; property `space` (`OBJECT`, `WORLD`).

- **`mat.displacement_method` defaults to `BUMP`, which moves no geometry.** Set `'DISPLACEMENT'` or `'BOTH'` (items: `BUMP`, `DISPLACEMENT`, `BOTH`). In 5.x it is on the material, not `mat.cycles`.
- Adaptive subdivision (render time, Cycles): on the Subdivision Surface modifier, `use_adaptive_subdivision = True`, `adaptive_space` (`PIXEL` default, `OBJECT`), `adaptive_pixel_size`, `adaptive_object_edge_length`. Make it the last modifier. Scene side, `scene.cycles`: `dicing_rate` (render), `preview_dicing_rate`, `max_subdivisions`, `dicing_camera`, `offscreen_dicing_scale`. `subdivision_type = "SIMPLE"` (default `CATMULL_CLARK`) for displacement on a flat base (Catmull-Clark rounds hard edges). Render itself not run here.
- **Changed since 4.x:** `ob.cycles.use_adaptive_subdivision` no longer exists (AttributeError) and `scene.cycles.feature_set` is gone: no Experimental switch is needed. Older tutorials set both.
- Eevee has no adaptive subdivision: use a dense grid or the Displace modifier.

## Units and scale

Scene Properties > Units: Unit System Metric, Length Meters, Unit Scale 1.0, so 1 Blender unit = 1 m and engine imports stay in metres. A 5000 x 5000 m plane with Scale 2500 is Gaea's default (their Blender page: heightmap 0..1 maps 0 m to 2500 m). Apply scale (Ctrl+A) before baking or exporting.

## Checks

Read back the exported file (`bpy.data.images.load`, `foreach_get`) and print max error in metres; print z min and max of the displaced mesh against `zmin`, `zmax`; confirm the PNG header bit depth (byte 24 of the file is 16).
