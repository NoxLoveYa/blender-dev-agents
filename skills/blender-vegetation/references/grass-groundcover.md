# Grass, flowers and ground cover

Verified in Blender 5.3.1 headless unless marked. Videos are marked (video, not run).

## Per style

| Style | Blade / tuft | Texture | Light |
|---|---|---|---|
| PS1 | 2 crossed cards per tuft | 32 to 64 px alpha 0/1 | vertex colour, no wind or a 2-frame sway |
| Flat low-poly | faceted tuft, 3 to 6 tris | none | flat colour, vertex colour |
| Toon / anime | single blade, about 16 tris, pivot at the root | none or a detail normal | cel ramp, normals from a plane (flat shading) |
| Hand-painted | cards with painted shadow | painted | baked shadow in the texture |
| Realistic | alpha cards or modelled blades, wind | PBR | real normals |

A blade for scatter: pivot at the root (z = 0), height 0.25 to 0.5 m, 2 sides so it shows from both faces, applied transforms (Ctrl+A > All Transforms). Test blade: 5 verts, 3 tris, 0.5 m. Toon blades: give them a flat-shaded look with a Data Transfer of custom normals from a plane (same modifier as in `leaves-canopy.md`, source = a flat plane), apply, delete the plane (video).

## Scatter on Surface (Blender 5.x essentials asset)

A geometry-nodes group shipped with Blender: `<Blender>/5.3/datafiles/assets/nodes/geometry_nodes_essentials.blend`, group `Scatter on Surface` (modifier type). It also has `Instance on Elements`, `Randomize Transforms`, `Smooth by Angle`. UI: Properties > Modifiers > Add Modifier, then the asset entries (exact menu name unverified). Script:

```python
with bpy.data.libraries.load(path, link=False) as (src, dst):
    dst.node_groups = ["Scatter on Surface"]
ng = dst.node_groups[0]
md = ground.modifiers.new("Scatter", "NODES"); md.node_group = ng
ids = {i.name: i.identifier for i in ng.interface.items_tree
       if i.item_type == "SOCKET" and i.in_out == "INPUT"}
inp = md.properties.inputs
getattr(inp, ids["Object"]).value = blade          # Input Type = Data-Block, Instance Type = Object
getattr(inp, ids["Density Method"]).value = "Amount"   # menus take the label string
getattr(inp, ids["Amount"]).value = 150
```

Inputs (names): Mesh, Selection, Density Method (`Density` | `Amount`), Distribution Method (`Random` | `Poisson Disk`), Amount (1000), Density (1.0 per m2), Distribution Mask, Minimum Distance, Keep Surface, Scatter on Instances, Seed; panels Instancing (Input Type `Data-Block` | `Geometry`, Instance Type `Object` | `Collection`, Object, Collection, Instance, Viewport Visibility, Realize Instances), Pick Instance, Transform (Surface Offset, Align Rotation, Alignment Axis, Scale), Randomize (Offset, Rotation, Scale Axes, Scale, Flipping, Seed), Masking (Image Mask, UV Map).

Counts measured: a 10 x 10 m grid at Density 1.0 gave 99 instances; Density 60 gave 5,998; `Amount` 150 gave 150. 6,000 blades of 3 tris is 18,000 tris if realized, but only the 3-tri blade is stored while they stay instances. Changing a socket by script re-evaluates; setting a field input's `attribute_name` (the Distribution Mask) did not change the counts in my run: for a mask use your own `Distribute Points on Faces` with `Selection` (see `blender-terrain/references/texturing.md`), or the Masking panel with an image `(unverified)`.

## Wind

Realized geometry (verified): `Set Position` with `Offset` = `noise(Position + Scene Time Seconds * Speed) - 0.5`, times `Strength`, times `(z / Height)^2` so the root stays still, horizontal components only. Nodes: `GeometryNodeInputPosition`, `GeometryNodeInputSceneTime` (outputs `Seconds`, `Frame`), `ShaderNodeTexNoise` (3D, Scale 0.8), `ShaderNodeVectorMath` (`ADD`, `SUBTRACT`, `SCALE`), `ShaderNodeSeparateXYZ`, `ShaderNodeCombineXYZ`, `GeometryNodeSetPosition`. Strength 0.15 gave tip movement up to 0.056 m between frames 1 and 48 and 0.0 at the base.

Instanced grass: instance points cannot be offset per vertex. Rotate the instances instead: add a wind field to the `Rotation` input of `Instance on Points`, using two layers, a slow large sway and a fast small flutter, and an `Empty` arrow for direction through `Object Info` (video: Trung Duy Nguyen, not run). Multiply the wind by a mask so grass at the field edge stays still (edge grass leaning catches the light differently and looks dark).

## Masks and variation (video, not run)

- Where grass grows: a vertex colour attribute on the ground (Properties > Data > Color Attributes > +), painted in Vertex Paint, drives `Density`. Realizing instances to read the mask costs more than 100,000 tris against about 1,000 for the same patch as instances.
- Cheap fix from the video: bake the mask to a 1K image (Cycles, Emission bake, UV Project From View (Bounds)), read it with an object-space texture coordinate from a Lattice or Empty that matches the ground's bounding box. Instances share geometry, but a shader texture works on instances.
- Flowers: a second Scatter on Surface with Collection input; to make yellow more common than purple, list the yellow instance twice. Density about 50 per patch in the video.
- Scatter on Instances lets grass grow on a scattered rock or tree.

## Old method (2.8x to 4.x videos)

Hair particle systems with `Render As > Path`/strip, 5,000 hairs, Children Simple, Clump, and an Emission shader with a pre-shaded grass texture (Kristof Dedene, 2020). Not rerun in 5.3 `(unverified)`; it needs render-time children and does not export. Prefer Scatter on Surface.

## Game

Grass is rendered by the engine's instancer from one blade or tuft mesh plus a density map. Export the tuft (see `game-ready.md`) and the mask as an image; do not export 6,000 blades.
