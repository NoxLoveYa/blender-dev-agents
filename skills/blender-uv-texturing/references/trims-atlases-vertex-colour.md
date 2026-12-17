# Trim sheets, atlases, palette textures, vertex colours (Blender 5.3)

Four ways to texture many objects cheaply. Pick by look: palette texture = flat low-poly; trim sheet = hard-surface and buildings; atlas = many small props in one draw call; vertex colour = tiny budgets, unlit looks.

## 1. Palette texture (flat low-poly, Kenney or Synty-like)

One small image of swatches. Every face's UVs sit on one swatch, so one material and one image cover a whole asset family.

1. Palette image: 8 x 8 swatches at 64 x 64 or 128 x 128 px (each swatch 8 or 16 px). Keep 1 or 2 rows as flat colours, other rows as gradients if needed. `bpy.data.images.new("palette", 64, 64)` and `img.pixels.foreach_set(list)` writes pixels (verified); `img.filepath_raw = path; img.file_format = 'PNG'; img.save()`.
2. One material: `Image Texture(interpolation Closest) -> Base Color`. Closest keeps swatches crisp and avoids bleeding between cells.
3. Put each face on its swatch: UV centre = `((cx + 0.5) / cells_x, (cy + 0.5) / cells_y)`. Script (verified: 6 cube faces landed on 6 distinct swatch centres):

```
import bpy, bmesh
def assign_palette(ob, cells_x, cells_y, pick):          # pick(face) -> (cx, cy)
    bm = bmesh.new(); bm.from_mesh(ob.data); uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        cx, cy = pick(f)
        for l in f.loops: l[uv].uv = ((cx + 0.5) / cells_x, (cy + 0.5) / cells_y)
    bm.to_mesh(ob.data); bm.free()
```
`pick` can read `f.material_index`, so each material slot maps to a swatch column; assign slot colours first, then bake the mapping.
4. By hand: UV Editor, select faces, scale islands to a point (`S 0`) and `G` onto a swatch with Snap to Pixels (`Shift+S` pie), or use the donut part-6 Mio3 extension; an add-on "Low Poly Palette" (paid, Superhive; default 8 strips x 8 cells, 2 strips flat colour; vendor claims 4.2 LTS+ and 5.2 LTS tested; single source).
5. Decimate-consistency: equal triangle density across objects (decimate by the same ratio) so the palette look stays even (Wintermute tutorial, single source).
6. Cylinder / sphere / box projections onto a palette gradient also work for colour ramps (Wintermute: Cylinder Projection for a torus, Sphere Projection for a sphere, all share one material).

Animating a palette: keyframe a Mapping node offset to switch cells (single source).

## 2. Trim sheets

A single texture of horizontal strips (bevels, panels, pipes, planks) that many meshes sample by UV.

- Plan: strips with straight edges; common sizes are powers of two (256 to 2048 px per strip height), one strip per material feature. Texel density equals across strips (`packing-texel-density.md`).
- Map a mesh face to a strip: Follow Active Quads (`uv.follow_active_quads`, `mode='LENGTH_AVERAGE'`) unrolls a quad run straight, then scale and move the island onto the strip, rotation off. Align edges with `uv.align` (Shift+W).
- Keep strips separated by padding at least equal to your mip padding; set Image Texture `extension = 'EXTEND'` or `CLIP` so edges do not wrap.
- Build the sheet itself in Substance Painter (Adobe guide: "Trim Sheets with Substance Painter", 38 min, free) or in Blender with Geometry Nodes or sculpted strips baked to maps (`baking.md`).
- Combine with a tiling base material (concrete, wood) through a vertex-colour or second-UV mask.

## 3. Atlas for many props

- One image holds several props' islands; one material for all, so the engine batches draw calls.
- Pack: select all prop objects, Edit Mode (multi-object), Select All, Average Islands Scale, Pack Islands with rotation off for text. Texel density equal.
- To merge existing materials: bake each prop's colour into the shared atlas (`baking.md`, `use_clear` off between bakes), or use the Texel density and `uv.pack_islands` approach and re-paint.
- Name the atlas `props_atlas_albedo.png`; keep a second image for normal and a third for ORM if needed.
- Check: no island overlap between props; margin matches the engine's mipmap padding.

## 4. Vertex colours (colour attributes)

| Fact | Detail (verified 5.3.1) |
|---|---|
| Data | `mesh.color_attributes.new(name, type, domain)`; `type` `BYTE_COLOR` or `FLOAT_COLOR`; `domain` `POINT` (per vertex) or `CORNER` (per face corner, hard colour edges) |
| Operator | `geometry.color_attribute_add(name, domain, data_type, color)`; Vertex Paint mode > Paint menu: Set Vertex Colors (`paint.vertex_color_set`, `use_alpha`), Smooth, Dirty Vertex Colors (`paint.vertex_color_dirt`, an AO-like crevice mask), From Weight, Invert, Levels, Hue/Saturation/Value, Brightness/Contrast (menu verified in the 5.3 UI) |
| Active and render | `me.color_attributes.active_color_name`, `render_color_index`, `default_color_name` |
| Shader | `Color Attribute` node (`ShaderNodeVertexColor`, `layer_name`; outputs Color and Alpha) `-> Base Color` or `-> Emission` for unlit |
| Paint | Vertex Paint mode (`Ctrl+Tab` pie); brushes in the vertex essentials file (Paint Hard / Soft, Draw, Blur, Average, Smear, Add, Subtract, Multiply, Darken, Lighten, Mix) |
| 5.3 | Sample Colors reads CORNER domain values exactly; Multires shows colour attributes in Sculpt; Vertex Paint automasking (Topology, Mesh Boundary, Cavity, View Normal, Area Normal) |
| Remesh | voxel remesh keeps colours (interpolated since 5.2) |

Use vertex colours for: flat low-poly with a handful of colours, baked AO, wind masks for foliage, PS1/PS2 unlit lighting. Use `CORNER` for flat colours that must stay sharp at edges, `POINT` for smooth gradients.

glTF export (operator properties and defaults read in 5.3.1): `export_vertex_color` is `MATERIAL` by default, which exports a colour only when the material feeds it into Base Color as a multiplier; an unused colour attribute is dropped. Set `ACTIVE` to export the active colour attribute even when no material uses it, `NAME` (with `export_vertex_color_name`) for a named one, `NONE` for no colours. `export_all_vertex_colors` (default on) adds the other attributes as extra sets (`COLOR_1`, ...); `export_active_vertex_color_when_no_material` (default on) covers objects without a material. FBX has its own colour options (`colors_type`, `prioritize_active_color`; unverified here). The engine's material must read vertex colour (Godot: BaseMaterial3D vertex colour as albedo; Unity: a vertex colour shader). Details: `blender-export`, `character-to-godot`.

Talk worth watching: "Vertex colors: the hidden workhorse of shaders" (Jenny Tirkkonen, Blender Conference 2024; chapters: understanding vertex colours, classic vertex painting, best practices, engine setup, vertex colours as data maps) `https://www.youtube.com/watch?v=-OqRp9o9vQA`.

## Which one

| Need | Choice |
|---|---|
| Flat colours, many parts, engine batching | palette texture |
| Hard-surface buildings, modular kits | trim sheet + vertex colour mask |
| Many small props | atlas |
| No UVs, tiny texture range, unlit retro | vertex colour (CORNER) |
| Hero props with unique detail | unique UVs and baked maps |

## Traps

- Palette cells bleed colour at mip levels: use cell padding (2 px border of the same colour), Closest interpolation, no mipmaps, or leave one empty cell between swatches.
- Atlas islands overlap after Average Islands Scale: re-pack after scaling.
- Vertex colour not visible in Solid view: Viewport Shading > Color > Vertex / Attribute (`View3DShading.color_type = 'VERTEX'`, verified enum); Material Preview and Rendered need a Color Attribute node in the material.
- BYTE_COLOR and FLOAT_COLOR differ in precision, not colour space: through Python both give linear values with `.color` and sRGB with `.color_srgb`. Test: a linear 0.5 written to a BYTE_COLOR read back as 0.5029 (8-bit steps), and 0.123456 on FLOAT_COLOR read back exactly. Use FLOAT_COLOR for data masks (wind, weights); BYTE_COLOR is enough for painted colour.
