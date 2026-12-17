# Trunks and branches

Verified in Blender 5.3.1 headless. Trunk sides per style: PS1 6, flat low-poly 5 to 6, toon 6 to 8, hand-painted 8 to 12, realistic 12 to 16 with a taper and root flare.

## Which method

| Method | Use when | Cost |
|---|---|---|
| bmesh cone (`create_cone`) | PS1 / low-poly single trunk | 20 tris at 6 sides with caps |
| Bevelled curve | one trunk with a bend and taper, quick | 6 verts per ring at `bevel_resolution = 0` |
| Geometry-nodes curve to mesh | parametric trees, many variants | see `procedural-trees-gn.md` |
| Skin modifier | branching skeleton made of edges, organic stylized trees | needs radius per vertex |
| Sapling Tree Gen extension | realistic or stylized branching trees, presets | huge by default, must be cut down |

## bmesh trunk (PS1, low-poly)

```python
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6,
                      radius1=0.18, radius2=0.10, depth=1.6, calc_uvs=True)
bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.8))   # base on z = 0
```

Result: 12 verts, 8 faces, 20 tris. Drop the bottom cap for PS1 (a tree never shows its base): 16 tris (computed, not run). Pivot at the base, z up, one object per tree.

## Bevelled curve

`bpy.data.curves.new("c", "CURVE")`, `cu.dimensions = "3D"`, add a `POLY` spline, set `p.radius` per point for the taper, then `cu.bevel_depth = 0.2`, `cu.bevel_resolution = 0`, `cu.resolution_u = 1`, `cu.use_fill_caps = True`. `bevel_resolution` 0 gives 6 verts per ring, 1 gives 9, 2 gives 12 (counted). `bevel_mode` items: `ROUND`, `OBJECT`, `PROFILE`. Convert with Object > Convert > Mesh (`bpy.ops.object.convert(target='MESH')`, not run) when the engine needs a mesh.

## Skin modifier

Edges only: vertices along the trunk and branches. `ob.modifiers.new("Skin", "SKIN")`; radius per vertex: `me.skin_vertices[0].data[i].radius = (rx, ry)`; mark the base vertex `use_root = True`. Settings on the modifier: `branch_smoothing`, `use_smooth_shade`, `use_x/y/z_symmetry`. A 5-vertex, 4-edge skeleton gave 48 verts and 48 faces; follow with a Subdivision Surface only for soft styles (it multiplies tris by 4 per level). In the UI: Properties > Modifiers > Add Modifier > Generate > Skin; Ctrl+A in Edit Mode scales the radius of selected vertices (menu path and hotkey unverified).

## Low-poly trunk and branch notes (written tutorials)

From Japanese and English walkthroughs of 2019 to 2025 (older Blender versions); the node and property names were checked on 5.3.1, the recipes themselves were not rebuilt.

- Trunk profile: `Curve Circle` with `Resolution 5` (radius 0.15) gives a five-sided trunk; `Curve to Mesh` needs the `Radius` node on its `Scale` input to honour the taper (`procedural-trees-gn.md`).
- Branch variety: instance a short curve on points, `Resample Curve` (count 16), then `Delete Geometry` on the point domain with `Selection = Index > 12` to give some branches a shorter length; a `Random Value` (Boolean) gates which points grow a branch. The source also twists the trunk with `Set Curve Tilt` driven by `Spline Parameter` (our reading, not built).
- Joining trunk and branches into one watertight mesh: `Mesh Boolean` Union with solver `EXACT` and **Hole Tolerant** on (a Blender Studio tree-generator compatibility note for 4.5; the node has `Hole Tolerant` and `Self Intersection` inputs in 5.3).
- Leaves by particles (Studio Gone, 2025, about 5,000 vertices): a hair particle system with `render_type = 'OBJECT'` and `instance_object` set to a leaf cluster, density from a vertex group painted in Weight Paint; Object > Apply > Make Instances Real (`bpy.ops.object.duplicates_make_real`) turns the instances into meshes. The operator exists; the whole chain was not run.
- Low-poly Skin trunk (coeleveld, 2019, after a 2.8 series): Skin modifier on a merged skeleton; six-sided cylinder trunks; Knife cuts for notches, F to cap.

## Sapling Tree Gen 1.3.0 (extension, GPL-3.0-or-later)

- Install: Edit > Preferences > Get Extensions > search "Sapling" > Install. It needs Blender 5.2 or newer. Menu: Add > Curve > "Sapling: Add Tree" (operator `bpy.ops.curve.tree_add`). The old 4.x add-on (Add > Curve > Sapling Tree Gen, enable in Add-ons) is a different version: its menu and settings differ.
- Output objects: `tree_curves` (Curves), `tree` (a mesh with a Geometry Nodes modifier until `makeMesh=True` applies it), `leaves` (card quads), and with `useRig=True` an armature `treeArm`, `tree_joints` and wind actions. **`useArm` was renamed `useRig`; passing both raises an error.** The rig of one birch had 1,235 bones: not a game rig.
- Presets are Python dict files in the extension folder `presets/` (29 shipped: acer, apple, balsam_fir, bamboo, black_oak, silver_birch, small_pine, weeping_willow, and more). The preset menu is a UI enum; from a script, read the dict with `ast.literal_eval` and pass it as operator keywords, then override.
- **Raw presets are not game-ready.** `small_pine`: tree 60,736 tris + leaves 98,470 tris. `silver_birch`: tree 1,085,040 tris + leaves 188,208 tris. Cut with `levels=1`, `bevel=True`, `bevelRes=0`, `resU=1`, `leaves=60`, `makeMesh=True`: birch became 80 tris trunk + 84 tris leaves. Raise `levels` to 2 only for hero trees.
- Settings worth knowing: `levels` (branch generations), `branches` (per level), `scale`, `seed`, `bevel`, `bevelRes`, `resU`, `showLeaves`, `leaves`, `leafShape` (`hex`, `rect`, `dFace`, `dVert`), `leafScale`, `makeMesh`, `useRig`, `windAnim`. Method: Weber and Penn, "Creation and Rendering of Realistic Trees".
- It also creates bark and leaf materials and loads bundled textures (bark jpg 1254 to 2048 px, leaf cluster png 512 px). Check the licence of the bundled textures before you ship them (not checked).

## Other tree extensions seen on extensions.blender.org (index read 2026-12-17, not run)

Modular Tree 5.6.0 (GPL-3, nodes-based, Blender 4.5+, platform builds), Tree Wind Paint 0.5.0 (wind vertex paint, 4.5+), Easy Tree 1.0.1, Leaf Gen 1.0.6, Space colonization tree generator 1.0.0. Check each page for 5.3 before recommending.

## Checks

Tris per object; trunk height and base radius in metres (a 3 m trunk 0.15 m radius reads as a tree, 1 m radius reads as a pillar); base at z = 0; no faces under the ground; UVs present if the trunk gets a bark tile.
