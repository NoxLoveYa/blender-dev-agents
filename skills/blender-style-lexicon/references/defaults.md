# Cross-style Blender defaults (5.3)

Settings that hold whatever the style, then the per-style switches. Every property path below was run headless in
Blender 5.3.1 unless marked (unverified). Settings of a whole render preset live in `blender-render/references/presets.md`: "EEVEE final" = `EEVEE_FINAL`, "Pixel / PSX" and "Toon / NPR" are its per-style rows (PSX / PS2, Toon / anime). Cycles: `CYCLES_DEFAULT`, then ask the user (`blender-render/references/cycles.md`).

## Always

- Units: `scene.unit_settings.system = 'METRIC'`, `scale_length = 1.0` are the defaults; 1 unit = 1 m. Model at real
  size, then apply scale (Object > Apply > Scale, Ctrl+A) before export or modifiers that read scale.
- Engine ids in 5.3: `'BLENDER_EEVEE'` (the old `BLENDER_EEVEE_NEXT` is rejected), `'CYCLES'`,
  `'BLENDER_WORKBENCH'`. `RenderSettings.engine` under-reports its enum in a background run: assign and catch TypeError.
- View transform default is `AgX`. Assignable values seen in 5.3.1: `Standard`, `AgX`, `Filmic`, `Khronos PBR Neutral`,
  `Raw`, `False Color`. Looks are named `AgX - Punchy`, `AgX - High Contrast`, ... (no bare "High Contrast").
- Data textures (roughness, metallic, normal, masks, ramps) are Non-Color; colour textures sRGB.
- Check every style by looking, not by reading settings: render the likely fault view and compare with a reference.

## Colour view per style

| View | Styles |
|---|---|
| `Standard` | psx, n64, dc-gc, lowpoly-anime, lowpoly, voxel, pixel-3d, anime, toon, ghibli, spiderverse (flat colours stay as painted; AgX compresses and shifts hues) |
| `Standard` or `AgX`, test one frame | ps2, handpainted, cartoon, clay |
| `AgX` | realistic-game, photoreal; `Khronos PBR Neutral` for product colour accuracy |

## Texture filter

- Image Texture node `interpolation` values: `Linear`, `Closest`, `Cubic`, `Smart`. `Closest` for psx, voxel, pixel-3d,
  sprites and palette atlases; `Linear` for n64, ps2, dc-gc and painted looks. Mipmaps are an engine import setting, not
  a Blender image setting.
- Check Simplify > Texture Limit is off in Cycles, or textures render downsampled.

## Normals and shading

- Flat: `bpy.ops.object.shade_flat()`; smooth: `shade_smooth()`; by angle:
  `shade_smooth_by_angle(angle=..., keep_sharp_edges=...)`. A flat mesh carries the `sharp_face` attribute.
- Auto Smooth was removed in 4.1. Old tutorials that tick it are outdated.
- Flat: psx, lowpoly, voxel, lowpoly-anime props. Smooth with controlled normals: anime faces (edit normals), n64,
  ps2, realistic.

## Render size and look of pixels

- Low-res styles: `scene.render.resolution_x/y = 320, 240`, `resolution_percentage = 100`. Upscale in the compositor
  with a Scale node (`CompositorNodeScale`, sockets `Type`, `X`, `Y`, `Interpolation` = `Nearest`), never a linear
  resize. In 5.x the compositor tree is `scene.compositing_node_group` (there is no `scene.node_tree`).
- `scene.render.filter_size` defaults to 1.5 px; set 0 for hard pixel edges.
- Workbench render: `scene.display.shading.light = 'FLAT'` (also `STUDIO`, `MATCAP`), `color_type` `'VERTEX'` or
  `'TEXTURE'`, and `scene.display.render_aa = 'OFF'` for hard pixels.
- EEVEE has no bloom switch: add a Glare node, input `Type` = Bloom (verified in the 5.3 compositor).
- Transparency: `material.surface_render_method` = `'DITHERED'` (default, crisp, no sorting) or `'BLENDED'`.

## Vertex colour (psx, n64, lowpoly)

- `mesh.color_attributes.new(name="Col", type='BYTE_COLOR', domain='CORNER')`, then a Color Attribute node
  (`ShaderNodeVertexColor`, outputs Color and Alpha) -> Principled `Base Color` or Emission. Bake AO into it.

## Outlines (details in `blender-style-toon`)

- Inverted hull: Solidify modifier `thickness` negative (e.g. -0.02), `use_flip_normals = True`, `material_offset = 1`;
  the outline material has `use_backface_culling = True` and an Emission black shader. Material "Shadow Mode" no
  longer exists in 5.3 (only `use_backface_culling_shadow`): turn shadows off on the object instead,
  `obj.visible_shadow = False`.
- Freestyle: `scene.render.use_freestyle` (False by default) and `view_layer.use_freestyle` (True); the view layer has
  one line set and `linestyle.thickness` (default 3.0). Freestyle draws on renders only, not in the viewport.
- Line Art is the `LINEART` modifier type (Grease Pencil; 5.0 rewrote Grease Pencil, so 2.9x and 3.x tutorials differ).

## Shadows, lights, fog

- Characters in psx, n64, dc-gc and anime cast no real-time shadow: `obj.visible_shadow = False`. Lamps: `light.use_shadow`.
- Sun lamp default `angle` 0.00918 rad (0.526 deg): crisp; raise for soft.
- Fog: `view_layer.use_pass_mist = True` and `world.mist_settings` (`start`, `depth`, `falloff`), mixed in the compositor.
- 5.3: a Sky Texture sun disc now lights the scene (single source); `sun_disc = False` restores old lighting.

## Not in Blender (unverified)

PS1 vertex snap, affine warp and ordered dither have no native 5.3 setting. Options: geometry-nodes recipes, the
PSX Retro Tools add-on (Fawkek, free), or a compositor pixel pattern (Kenny Pang). Check `blender-addons` first.
