# Flat low-poly (id `lowpoly`)

Faceted, flat-shaded meshes with colour from one shared palette; chunky, readable silhouettes; no outlines, no pixel
textures. Reference kits: Kenney (CC0), Synty POLYGON (third-party description: faceted geometry, flat colour, minimal
texture; the atlas method is unconfirmed).

## Numbers

| Item | Value | Source |
|---|---|---|
| Kenney asset, typical | under 3,000 tris; Oak tree 196, mushrooms 144, canoe 200 | VibeGamer listing of Kenney kits |
| Kenney mini character | 72-1,100 tris, one 512x512 texture, 32 animations | same |
| Rock, background | 100-500 tris | lexicon (third-party guide, unverified) |
| Prop | 300-1,500 tris | same |
| Hero prop | 2,000-5,000 tris | same |
| Stylised character | 1,000-5,000 tris (lexicon table) up to 10,000 (guide); conflicting, pick by engine | same |
| Palette | 8-32 colours; Kenney ships one colour-map PNG per kit | PolyMason comparison, Kenney pages |

Measured in Blender 5.3 for the recipes below: icosphere `subdivisions=1` 20 tris, `2` 80 tris; 8-sided cone 14 tris
after Triangulate; 6-sided cylinder 20 tris.

## Modelling

1. **Primitives and modifiers first.** Cube, cylinder, cone, icosphere with few segments; Mirror, Array, Bevel only
   where the look has a bevel (Kenney's are mostly crisp).
2. **Decimate for organic shapes** (Wintermute's palette tutorial): Modifier > Decimate, `decimate_type = 'COLLAPSE'`,
   `ratio` 0.1-0.5, `use_collapse_triangulate = True`; or `'DISSOLVE'` with `angle_limit` 5-15 degrees to merge flat
   areas. Aim for **even face size**: decimating one part to 10% and another to 90% looks wrong.
3. **Jittered icospheres for rocks.** Script below; vary the seed for a set. 80 tris at subdivision 2.
4. **Trees:** 6-8 sided trunk (cylinder, 20 tris) + 1-3 stacked 8-sided cones (14 tris each) or a jittered icosphere
   canopy; 60-100 tris total. Vary scale and rotation per instance.
5. **Terrain and water:** a coarse grid with random vertex height offsets (Proportional Edit with random falloff, or a
   Displace modifier on a 20x20 grid), then flat shading; water is one flat plane with a slightly transparent colour.
6. **Characters:** blocky limbs (4-6 sided), a big head, hands as mitts, faces as 2-3 shapes or a small texture. For
   PSX-style detail see `lowpoly-character`.
7. **Flat shading everywhere:** `mesh.shade_flat()` (Mesh method, 5.3). Do not add bevel-and-smooth: it breaks the
   facets.
8. **UVs to the palette** (`palette-texturing.md`): face colours are chosen by UV position, so no texture painting.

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

Result: 80 faces, all flat. Use `assign_palette` (next file) to colour it.

## Lighting and render

`render-presets.md`: one sun with shadows, sky ambient, `Standard` view. Flat shading plus one directional light gives
the three tones (lit, side, shadow) that carry the look.

## Traps

- **Smooth normals** make the low-poly mesh look like a blob; check with a flat-shaded render.
- **Gradients and noise textures** belong to another style; flat colours only.
- **Bevelled everything** turns it into toy plastic; bevel only edges you want to read.
- **Per-asset textures:** one palette per scene; a new texture per asset breaks the kit feel and batching.
- **Uneven density:** a 10-tri rock beside a 400-tri rock.
- **Ignoring scale:** pick a unit (1 m) and keep trees, rocks and characters in proportion before decorating.
