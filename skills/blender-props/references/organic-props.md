# Soft and organic props

Food, sacks, cushions, pots, fruit, gems, mushrooms, simple rocks as props. Hard edges are rare here; the silhouette is a soft volume.

## Pick the route

| Route | Use for | Numbers |
|---|---|---|
| Box-model + Subdivision | pots, cushions, bread, bottles | base 50 to 300 faces, Subsurf 1 to 2 levels in games (apply), 2 to 3 for renders |
| Sculpt + bake or decimate | hero food, stylised sacks, realistic fabric folds | high 100k to millions, low 1k to 10k |
| Low-poly blob | PS1 to flat low-poly styles | a few dozen to a few hundred tris |

## Box-model + Subdivision

1. Block out a cube, subdivide once (`Ctrl+R` loop cuts or Subdivide), shape with Proportional Editing (`O`).
2. Add Mirror (clip + merge) for symmetric props; model one half.
3. Subdivision Surface: `levels` 1 to 2, `render_levels` 2 to 3, `use_limit_surface` on.
4. Keep 4-sided faces; poles (5+ edges) go on flat areas. Add a loop near hard corners (or a `crease_edge` attribute) to keep a crisp edge.
5. Shade Smooth. For flat low-poly styles Shade Flat after applying one subdivision level.

## Sculpt route

1. Start from a quad sphere (cube + Subdivision, apply) with even topology; an ordinary UV sphere pinches at the poles (Digital Art Hub's rock tutorial).
2. Multiresolution modifier (subdivide 3 to 5 times), sculpt with the Scrape, Clay Strips and Smooth brushes for cracks, folds and wear (Grant Abbitt's Multires lesson).
3. Low mesh = the base or a retopo; bake Normal (and Displacement) from the multires to it (`game-ready.md`).

## Low-poly blob (rock, fruit, gem)

Verified recipe for a rock-like prop in 5.3.1:

```python
import bpy
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
o = bpy.context.object
o.scale = (1.2, 1.0, 0.65); bpy.ops.object.transform_apply(scale=True, location=False, rotation=False)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.transform.vertex_random(offset=0.2, seed=3)               # Mesh > Transform > Randomize
bpy.ops.mesh.convex_hull(join_triangles=False)                    # removes dents; keep tris flat
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.bisect(plane_co=(0, 0, -0.25), plane_no=(0, 0, 1), use_fill=True, clear_inner=True)  # flat base
bpy.ops.object.mode_set(mode='OBJECT'); o.data.shade_flat()
```

Result: 84 tris, 44 verts. Subdivisions 1 gives about 20 tris before the cut. Randomize at 0.15 to 0.2 for subdivision 2, up to 0.4 for subdivision 1 (PolyMason). Keep Join Triangles off so faces stay flat. A rock that touches the ground at one point looks dropped: cut the base flat and sink it a little.

## Texture and shading per style

- PS1: vertex colours, 32 to 64 px texture, nearest filtering, 20 to 80 tris for a food blob.
- Flat low-poly: palette texture or one colour per face, Shade Flat.
- Stylised or hand-painted: painted diffuse, soft gradients baked in, no pore noise.
- Realistic: subsurface on food and wax, roughness variation, normal map from the sculpt.

Style specifics live in `blender-style-lexicon`; target ranges in `budgets-lods.md`.

## Traps

- Subdivision on a mesh with n-gons or tris near the silhouette: wobble. Fix topology first.
- Sculpting before the proportions are blocked: the volume ends wrong and cannot be moved.
- Scale not applied before Multires or Solidify: uneven thickness.
- Convex Hull with Join Triangles on: bent quads that split on export, so the shape may no longer be convex.
