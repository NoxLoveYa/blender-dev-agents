# Flat-colour low-poly: build recipes

Faceted, flat-shaded meshes that take their colour from one shared palette image.

## Numbers

| Item | Value | Source |
|---|---|---|
| Kenney asset, typical | under 3,000 tris; Oak tree 196, mushrooms 144, canoe 200 | VibeGamer listing of Kenney kits |
| Kenney mini character | 72-1,100 tris, one 512x512 texture, 32 animations | same |
| Rock 100-500, prop 300-1,500, hero prop 2,000-5,000, character 1,000-10,000 tris | rough ranges | third-party guides (unverified) |
| Palette | 8-32 colours; Kenney ships one colour-map PNG per kit | PolyMason comparison, Kenney pages |

Measured in Blender 5.3 for the recipes below: icosphere `subdivisions=1` 20 tris, `2` 80 tris; 8-sided cone 14 tris
after Triangulate; 6-sided cylinder 20 tris.

## Modelling

1. **Primitives and modifiers first.** Cube, cylinder, cone, icosphere with few segments; Mirror and Array;
   Kenney's kits mostly have no bevels.
2. **Decimate for organic shapes** (Wintermute's palette tutorial): Modifier > Decimate, `decimate_type = 'COLLAPSE'`,
   `ratio` 0.1-0.5, `use_collapse_triangulate = True`; or `'DISSOLVE'` with `angle_limit` 5-15 degrees to merge flat
   areas. Aim for **even face size**: decimating one part to 10% and another to 90% looks wrong.
3. **Jittered icospheres for rocks.** Script below; vary the seed for a set. 80 tris at subdivision 2.
4. **Trees:** 6-8 sided trunk (cylinder, 20 tris) + 1-3 stacked 8-sided cones (14 tris each) or a jittered icosphere
   canopy; 60-100 tris total. Vary scale and rotation per instance.
5. **Terrain and water:** a coarse grid with random vertex height offsets (Proportional Edit with random falloff, or a
   Displace modifier on a 20x20 grid), then flat shading; water is one flat plane with a slightly transparent colour.
6. **Characters:** `blender-characters/references/lowpoly-build.md`.
7. **Flat shading:** `mesh.shade_flat()` (Mesh method, 5.3).
8. **UVs to the palette** (`blender-uv-texturing/references/palette-texturing.md`): face colours are chosen by UV position, so no texture painting.

## Script: faceted rock (verified)

```python
import bpy, bmesh, random

def make_rock(name, seed=1, subdivisions=2, radius=1.0, rough=0.25):
    rnd = random.Random(seed)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    for v in bm.verts:
        v.co *= 1.0 + rnd.uniform(-rough, rough)       # jitter each vertex radially
    bm.to_mesh(me)
    bm.free()
    me.shade_flat()
    return me

me = make_rock("rock", seed=3)                           # 80 tris
obj = bpy.data.objects.new("rock", me)
bpy.context.scene.collection.objects.link(obj)
```

Result: 80 faces, all flat. Colour it with `assign_palette` (`blender-uv-texturing/references/palette-texturing.md`).

## Lighting and render

`blender-npr/references/flat-render.md`: one sun with shadows, sky ambient, `Standard` view. Flat shading plus one directional light gives
the three tones (lit, side, shadow) that carry the look.

## Traps

- **Smooth normals** make the low-poly mesh look like a blob; check with a flat-shaded render.
- **Per-asset textures:** one palette per scene; a new texture per asset breaks batching and the match between assets.
- **Uneven density:** a 10-tri rock beside a 400-tri rock.
- **Ignoring scale:** pick a unit (1 m) and keep trees, rocks and characters in proportion before decorating.
