# Rocks and cliffs

Props that are rocks (a gem, a single stone prop) also use `blender-props/references/organic-props.md`. Terrain-scale cliffs and scatter on terrain: `blender-terrain`.

## By style (lexicon rows)

| Style | Rock |
|---|---|
| PS1 | 10 to 30 tris, baked vertex AO, shared 64 px texture |
| N64 / PS2 | low-poly with Gouraud / 100 to 300 tris, tiled texture |
| Dreamcast / GameCube, toon | cel shading, no texture, outline |
| Flat low-poly | faceted, flat colour per face, 100 to 500 tris |
| Hand-painted | painted, no grunge, soft gradient |
| Voxel | cube rock |
| Realistic game | 5 to 20k tris, normal map, AO |
| Photoreal | scanned or sculpted with displacement |

## Five routes

### 1. Model low-poly (hand)
Ico sphere (Subdivisions 1 to 2) -> squash (1.2, 1.0, 0.65) -> Mesh > Transform > Randomize -> Convex Hull (Join Triangles off) -> Bisect for a flat base -> Shade Flat. Verified: 84 tris, 44 verts. Full script: `blender-props/references/organic-props.md`.

### 2. Displace + Decimate
Ico sphere (Subdivisions 5, 2562 verts) + Displace modifier (`texture` = Voronoi, `noise_scale` 0.6, `strength` 0.5, `mid_level` 0.5, `direction` `NORMAL`) + Decimate Collapse (`ratio` 0.05): 256 tris, about 2.1 m across (verified). Then Edit Mode: select flat-ish faces and Limited Dissolve (Ctrl+X) to make planes. Texture types for the Displace modifier: `CLOUDS`, `VORONOI`, `NOISE`, `MUSGRAVE`, `DISTORTED_NOISE`, `STUCCI`, `MARBLE`, `WOOD`, `MAGIC`, `BLEND`, `IMAGE`.

### 3. Sculpt
Quad sphere (subdivided cube) -> Multires (3 to 5 levels) -> Scrape and Clay Strips brushes for planar facets, Smooth to calm -> bake normals to a low mesh (`blender-props/references/game-ready.md`). A UV sphere pinches at the poles; use a quad sphere. Layered desert rocks: squash several ico spheres, duplicate, then a Remesh modifier merges them (The Blend).

### 4. Remesh (voxel)
Duplicate and overlap squashed ico spheres, Remesh `mode 'VOXEL'`, `voxel_size` 0.1 -> merged organic mass (1848 verts in the test); modes available: `BLOCKS`, `SMOOTH`, `SHARP`, `VOXEL`. Follow with Displace and Decimate.

### 5. Geometry-nodes rock (variants from a seed)

```python
def rock_group():
    tree = bpy.data.node_groups.new("Rock", 'GeometryNodeTree')
    it = tree.interface
    it.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    s_sub = it.new_socket("Subdivisions", in_out='INPUT', socket_type='NodeSocketInt'); s_sub.default_value = 4
    s_amt = it.new_socket("Roughness", in_out='INPUT', socket_type='NodeSocketFloat'); s_amt.default_value = 0.4
    s_seed = it.new_socket("Seed", in_out='INPUT', socket_type='NodeSocketFloat')
    n, L = tree.nodes, tree.links.new
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    ico = n.new("GeometryNodeMeshIcoSphere"); L(gi.outputs["Subdivisions"], ico.inputs["Subdivisions"])
    noise = n.new("ShaderNodeTexNoise"); noise.noise_dimensions = '4D'; noise.inputs["Scale"].default_value = 1.5
    L(gi.outputs["Seed"], noise.inputs["W"])
    pos = n.new("GeometryNodeInputPosition"); L(pos.outputs["Position"], noise.inputs["Vector"])
    nrm = n.new("GeometryNodeInputNormal")
    c = n.new("ShaderNodeMath"); c.operation = 'SUBTRACT'; c.inputs[1].default_value = 0.5; L(noise.outputs["Fac"], c.inputs[0])
    m = n.new("ShaderNodeMath"); m.operation = 'MULTIPLY'; L(c.outputs[0], m.inputs[0]); L(gi.outputs["Roughness"], m.inputs[1])
    v = n.new("ShaderNodeVectorMath"); v.operation = 'SCALE'; L(nrm.outputs["Normal"], v.inputs[0]); L(m.outputs[0], v.inputs["Scale"])
    sp = n.new("GeometryNodeSetPosition"); L(ico.outputs["Mesh"], sp.inputs["Geometry"]); L(v.outputs["Vector"], sp.inputs["Offset"])
    sm = n.new("GeometryNodeSetShadeSmooth"); sm.inputs["Shade Smooth"].default_value = False
    L(sp.outputs["Geometry"], sm.inputs["Mesh"]); L(sm.outputs["Mesh"], go.inputs["Geometry"])
    return tree, {i.name: i.identifier for i in it.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT'}

tree, ids = rock_group()
mod = host.modifiers.new("Rock", 'NODES'); mod.node_group = tree           # host: any mesh object
mod.properties.inputs[ids["Seed"]]["value"] = 3.0; host.update_tag()       # 5.3 input API
```

Chain: `Ico Sphere(Subdivisions) -> Set Position(Offset) -> Set Shade Smooth(off) -> Output`, with `Offset = Normal x ((Noise(Position, W = Seed) - 0.5) x Roughness)`. Seeds 0, 1, 2 gave different bounding boxes (2.03 x 2.04 x 2.04, 2.08 x 1.97 x 2.07, 1.98 x 2.03 x 2.01); Subdivisions 1 gave 20 tris. Low-poly flat: Subdivisions 1 to 2, shade flat. For realistic: Subdivisions 5 to 6 plus a second noise at a smaller scale, shade smooth, Smooth by Angle 30 to 40 degrees. The 5.3 modifier-input API is explained in `blender-architecture/references/procedural-buildings.md`. Seed variants worth caching: apply 3 to 5 seeds into separate objects and place them in a collection `Rocks` for scattering (`set-dressing.md`).

## Cliffs

A cliff is a large slab with relief at three scales: big masses, strata, cracks.

1. A vertical grid (`primitive_grid_add(x_subdivisions=80, y_subdivisions=80, size=20)` rotated 90 degrees about X, rotation applied) or a subdivided box.
2. Displace 1, Clouds texture (`noise_scale` 2, `noise_depth` 3), `strength` 3, `direction 'NORMAL'`, `texture_coords 'OBJECT'` with a scaled Empty as `texture_coords_object` (Z scale 3 stretches features into layers).
3. Displace 2, Voronoi texture (`noise_scale` 0.6), `strength` 0.6 for cracks.
4. Result on the test: 6561 verts, relief about +-1.1 m; Decimate Collapse `ratio 0.1` reduced it to 1279 tris. Decimate Dissolve (8 degrees) barely helped on noisy relief.
5. Break the grid: sculpt overhangs, add boolean cuts, overlap two or three slabs, bury the bottom in the ground.
6. Strata look: stretch the mapping empty in Z; add a Wave texture band in the shader for sediment colour.

## Shading

- Flat low-poly styles: Shade Flat, one colour per face via a palette texture or vertex colour.
- Painted styles: soft diffuse gradient, painted AO.
- Realistic: Image Texture with `projection 'BOX'` and `projection_blend` about 0.2 (triplanar, verified setting), `interpolation 'Closest'` for pixel styles; Normal + AO; slope mask for moss: Geometry (Normal) -> Vector Math(Dot Product with (0,0,1)) -> Map Range -> Mix (verified chain).
- Procedural rock material (Jen S Abbott, a 4.0.2 written tutorial): Color Ramp between two greys (stops `#868686` and `#353535`); a second ramp on roughness (moving its white stop left raises roughness); relief from `Texture Coordinate (Object) -> two Noise Textures -> two Bump nodes chained`. True displacement needs Cycles: `Voronoi -> Displacement -> Material Output (Displacement)` and `material.displacement_method` `DISPLACEMENT` or `BOTH` (enum `BUMP`, `DISPLACEMENT`, `BOTH` verified; EEVEE behaviour not checked).
- Geometry-nodes cliff extras (OmniKit, vendor blog, single source): after the Normal x Noise offset add a second Set Position driven by Voronoi; `Store Named Attribute` a float `cavity` for the material to read; Wave Texture bands along Z for strata. If a displaced mesh tears, `Mesh to Volume (Voxel Size, Interior Band Width) -> Volume to Mesh (Threshold)` rebuilds a closed surface (node sockets verified, result not tested).
- Vertex-colour AO for retro looks: `mesh.color_attributes.new("AO", 'BYTE_COLOR', 'CORNER')` (verified) read by a Color Attribute node (layer_name property).

## Placement and game output

- Bury 10 to 30% (a rock touching the ground at one point looks dropped; PolyMason). Lean it onto neighbours; group 3 rocks in a cluster, not a line.
- Collision: a convex hull (`blender-props` `collision_hull`); cliffs: simplified mesh or boxes.
- LODs: Decimate Collapse 0.5 / 0.25; far rocks as billboards or removed.
- Origin at the base centre; apply scale; share one material across the rock family.
