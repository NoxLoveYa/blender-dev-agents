# Packing, margins, texel density, UDIM (Blender 5.3)

## Texel density in one formula

Texel density (px per metre) = texture size in pixels x sqrt(UV area / 3D area) of a face, with scale applied. Equal density across a model's islands keeps detail the same size everywhere. Texel size = 1000 / density in mm: 512 px/m is about 2 mm per pixel; 4.5 mm per pixel (lowpoly-character body) is about 222 px/m.

Verified function (a 2 m plane unwrapped to the full 1024 texture returned 512.0; scaled to 4 m it returned 256.0):

```
import bpy, bmesh
def texel_density(ob, px):
    bm = bmesh.new(); bm.from_mesh(ob.data); uv = bm.loops.layers.uv.active
    mw = ob.matrix_world; a3 = a2 = 0.0
    for f in bm.faces:
        p = [mw @ l.vert.co for l in f.loops]; u = [l[uv].uv for l in f.loops]
        for i in range(1, len(p) - 1):
            a3 += (p[i] - p[0]).cross(p[i + 1] - p[0]).length * 0.5
            a2 += abs((u[i] - u[0]).cross(u[i + 1] - u[0])) * 0.5
    bm.free(); return (a2 / a3) ** 0.5 * px if a3 else 0.0
```
`ob.matrix_world` is stale until `bpy.context.view_layer.update()`. Run it per object, or per face to find outliers: min and max over faces should differ by less than 20 percent inside one object (practice).

## Targets (px per metre)

| Use | Density | Source |
|---|---|---|
| General props and environments | about 512 | game-industry guides, Crytek-style statement (secondary) |
| Hero or close-up | 1,024 | same |
| FPS AAA walls | 4096 px over 4 m = 1,024 | GameDev.net claim (single source) |
| Low-poly stylised character, 128 to 256 px atlas | roughly 200 to 250 (4 to 5 mm per texel) | `lowpoly-character` and the character pipeline notes |
| PS1 / PS2 pixel style | by the look: islands scaled so each texel is a visible square, atlas 64 to 256 px | `blender-style-retro` |

Consistency across assets matters more than the number (Crytek). Higher density makes tiling textures repeat more. Texture size = density x length in metres, rounded to a power of two.

## Make densities equal

1. Select all faces (UV sync on): UV > Average Islands Scale (`uv.average_islands_scale`, `scale_uv` True, `shear` False). It scales each island by its 3D area, so equal density across islands.
2. Then Pack Islands (below). Pack scales everything uniformly; relative density stays.
3. To give one part (a face, a hero side) more density: scale its island up after averaging and before packing. The Mio3 UV extension offers a texel-density match (shown in donut part 6; its options were not verified here).
4. Verify with `texel_density` above or the Stretch overlay (area mode) plus a UV grid test image.

## Texel density add-ons

Blender has no texel-density readout: no operator in `bpy.ops.uv` or `bpy.ops.mesh` has "texel" or "density" in its name (checked in 5.3.1), so use the function above or an add-on. From their Blender Extensions listings (Blender 4.2 or newer; behaviour not run here):

- **Texel Kit** (Megiste Studio, 1.0.1, 2026-11-11): measures an object or the selected faces, sets each object or island to a target (presets 256 / 512 / 1024 / 2048), units px/m, px/cm, px/in, px/ft, honours scene unit scale, heatmap green (on target), blue (too low), red (too high), and a checker toggle that restores the original materials. https://extensions.blender.org/add-ons/texel-kit/
- **Texel Density Checker** (Ivan Vostrikov, 2026.1.1): calculate, then set a value on selected islands; the Extensions build has no C++ backend. https://extensions.blender.org/add-ons/texel-density-checker
- A Blender News walkthrough shows the overlap trap with such tools: note a reference length, pack, then scale to match the mark (single source). https://www.blendernation.com/2023/04/21/a-texel-density-walkthrough-for-blender-artists

## Pack Islands

UV > Pack Islands (`uv.pack_islands`). Parameters (verified enums):

| Parameter | Values | Default | Note |
|---|---|---|---|
| `margin_method` | `SCALED`, `ADD`, `FRACTION` | `SCALED` | `ADD`: margin is a fixed UV amount added; `FRACTION`: fraction of the image; `SCALED`: relative to island size |
| `margin` | float | 0.001 | gap between islands as UV units. In pixels: margin x texture size (0.004 x 1024 = about 4 px) |
| `rotate` / `rotate_method` | on / `ANY`, `CARDINAL` (90 degrees), `AXIS_ALIGNED`, `AXIS_ALIGNED_X`, `AXIS_ALIGNED_Y` | on, ANY | `AXIS_ALIGNED_X` / `_Y` read Axis-aligned (Horizontal) / (Vertical) in the UI; turn rotation off for pixel textures, text, trim sheets |
| `scale` | bool | on | scale islands to fill the space |
| `merge_overlap` | bool | off | overlapping islands stay overlapped (mirrored parts) |
| `pin`, `pin_method` | `SCALE`, `ROTATION`, `ROTATION_SCALE`, `LOCKED` | off | keep pinned islands in place |
| `shape_method` | `CONCAVE`, `CONVEX`, `AABB` | `CONCAVE` | UI labels Exact Shape (Concave), Boundary Shape (Convex), Bounding Box; concave hugs islands; AABB is the fastest, boxy |
| `udim_source` | `CLOSEST_UDIM`, `ACTIVE_UDIM`, `ORIGINAL_AABB`, `CUSTOM_REGION` | `CLOSEST_UDIM` | 5.0 added Custom Region (`Ctrl+B` in the UV Editor draws one) |

Padding rule of thumb (practice): at least 2^n pixels where n is the number of mip levels you keep; typical 4 to 8 px at 1024 to 2048 for linear filtering with mipmaps; 1 to 2 px for Closest with no mipmaps. Bake margins must be at least the padding (`baking.md`).

Pack all objects that share one texture together: select every object, enter Edit Mode (multi-object editing), select all faces, Average Islands Scale, Pack Islands. Objects sharing a material use one atlas.

## Shared and per-material UVs

- One UV map per mesh for most game assets, named `UVMap`. A second map (`UV2`) is for lightmaps or atlases; glTF and FBX export all maps but engines read one or two.
- Mesh with several materials: each material samples the same UV map; islands for different materials still pack into 0 to 1 unless materials use different image sizes.

## UDIM

- Tiles: 1001 is 0 to 1; 1002 is U 1 to 2; 1011 is V 1 to 2 (number = 1001 + U + 10 x V). Image > New > Tiled (`image.new(tiled=True)`; verified a tiled image starts with tile 1001); add tiles with `image.tile_add` (`number`, `count`, `fill`, `color`, `width`, `height`, `float`, `alpha`, `generated_type`).
- Move islands to a tile: select, `Numpad 6/4/8/2` moves one tile (5.0, `uv.move_on_axis` type UDIM); select a tile's faces: Select > Tile (5.1, `uv.select_tile`).
- Pack into the active tile: `udim_source='ACTIVE_UDIM'`.
- Painting and baking UDIM work (texture paint undo optimised for UDIMs in 5.3). Do not use UDIM for real-time game assets unless the engine supports it; a game engine usually reads one tile.
- File names `name.1001.png`; the image node source becomes `TILED`.

## Image-size picks

| Texture size | Typical use |
|---|---|
| 32 to 128 px | N64 / PS1 props, tiny pixel atlases |
| 256 to 512 | PS2 characters, stylised props |
| 1024 | modern game prop, character |
| 2048 | hero asset, trim sheet |
| 4096 | environment hero, close-up |

Use power-of-two sizes (`image.size`, `image.new(width, height)`). Square is easier for UV packing; non-square images are fine, set `correct_aspect` True.

## Traps

- Packing with Rotate on, then painting text: text is sideways. Turn rotation off.
- Margin too small for mipmaps: coloured seams at distance. Raise margin or turn mipmaps off.
- Scale not applied: texel density computed from `matrix_world` is right, but Average Islands Scale uses mesh data: apply scale first.
- Islands with mirrored overlap but baked normals: bake needs unique islands; copy the object, make unique UVs, bake.
