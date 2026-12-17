# Palette textures, gradient atlases and vertex colours

Flat low-poly and voxel assets get colour from **where a face's UVs sit on a small image**, not from painting. One
palette image per scene; every asset uses one material; a recolour is a palette swap.

## Method (Wintermute's palette tutorial, plus the script)

1. Pick 8-32 colours (LOSPEC palettes such as bubblegum16 are the tutorial's example) and write them as a one-row
   image, each colour a flat cell of 4x4 texels or more.
2. Material: `Image Texture(Closest) -> Principled Base Colour`, Roughness 1, Specular IOR Level 0. Keep Closest so cell
   borders never blend.
3. Each face's UVs go to the centre of its cell (script) - or in the UV Editor: select faces, `G` the UVs onto a cell.
4. Faces of one colour can share UV positions; overlapping UVs are fine here.
5. Shade flat. Done: no texture painting, no baking.

## Script (verified in 5.3: all 15 cells of a 5x3 gradient atlas render to their exact bytes)

```python
import bpy, bmesh
import numpy as np

def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def palette_image(name, hex_colors, cols=None, cell=4):
    """Flat cells, row-major from the bottom row, `cols` per row (default: one row). sRGB hex colours."""
    n = len(hex_colors)
    cols = cols or n
    rows = -(-n // cols)
    px = np.ones((rows * cell, cols * cell, 4), np.float32)
    for i, h in enumerate(hex_colors):
        r, c = divmod(i, cols)
        px[r * cell:(r + 1) * cell, c * cell:(c + 1) * cell, :3] = np.array(hex_rgb(h), np.float32) / 255.0
    img = bpy.data.images.new(name, cols * cell, rows * cell)
    img.pixels = px.ravel().tolist()               # byte image: floats are stored as plain bytes
    img.pack()
    return img

def gradient_atlas(name, ramps, steps=8, cell=4):
    """One row per ramp: (dark_hex, light_hex) blended in `steps` cells (blend on sRGB bytes)."""
    colors = []
    for dark, light in ramps:
        d, l = np.array(hex_rgb(dark), float), np.array(hex_rgb(light), float)
        for s in range(steps):
            c = d + (l - d) * s / (steps - 1)
            colors.append('#%02x%02x%02x' % tuple(int(round(x)) for x in c))
    return palette_image(name, colors, cols=steps, cell=cell)

def palette_material(name, img, roughness=1.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Specular IOR Level'].default_value = 0.0
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image, tex.interpolation = img, 'Closest'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return mat

def assign_palette(obj, face_colors, cols, rows=1):
    """Point every face's UVs at the centre of its palette cell; flat shading.
    face_colors: list (one cell index per face) or callable face -> index; index = row * cols + col."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        i = face_colors(f) if callable(face_colors) else face_colors[f.index]
        r, c = divmod(i, cols)
        for l in f.loops:
            l[uv].uv = ((c + 0.5) / cols, (r + 0.5) / rows)
    bm.to_mesh(me)
    bm.free()
    me.shade_flat()
```

Use:

```python
img = palette_image("pal", ['#e63946', '#457b9d', '#f1faee', '#1d3557'])
mat = palette_material("pal", img)
obj.data.materials.append(mat)
assign_palette(obj, lambda f: 0 if f.normal.z > 0.5 else 1, cols=4)   # roof colour 0, walls colour 1
```

For a gradient atlas pass `cols=steps, rows=len(ramps)` and an index of `row * steps + shade`, where `shade`
could come from face height (`f.calc_center_median().z`) or a normalised light direction (`f.normal.z`).

## Gotchas found while testing

- Writing `image.pixels` stores plain bytes in an sRGB byte image, so hex colours come back exact. **Do not** flip
  `colorspace_settings.name` after assigning pixels: on a generated image it resets the buffer to black.
- Rendering a palette must go through `Standard` view; AgX shifts hues, so the palette hexes would not match.
- Pack the image (`img.pack()`) or save it next to the `.blend`; an unsaved generated image vanishes on reload.
- The palette needs margin only when filtering is on; with `Closest` a 4x4 cell is enough, and a 1-2 texel cell
  works too if every face UV sits at the cell centre.
- Export: glTF should carry the image and UVs unchanged; set the texture filter to nearest in the engine
  (not tested; see `blender-export`).

## Vertex colours (no texture)

`mesh.color_attributes.new("Color", 'BYTE_COLOR', 'CORNER')`, paint in Vertex Paint mode, material: `Color Attribute
-> Principled Base Colour`. Good for terrain tint and per-instance variation; bad for one-colour-per-face art because
colour is stored per corner (an engine may smooth it). Whether glTF export includes them is not tested here.

## Add-ons (not tested here)

- **Low Poly Colorizer** (Blender Extensions): per-face palette colours, exports a Godot shader. Free.
- **Low Poly Palette** (Superhive, paid): palette atlas of 8 strips x 8 cells with 2 flat-colour strips; vendor says
  4.2 LTS and newer, tested to 5.2.
Check Blender 5.3 support before recommending either (`blender-addons`).

## Traps

- A per-asset texture sized 1024 for flat colours: wasted memory and no kit consistency.
- A gradient inside a cell with `Linear` filtering bleeds into the neighbour cell; use `Closest` or add a gutter.
- Two palettes in one scene: lighting and tone disagree; keep one and extend it.
