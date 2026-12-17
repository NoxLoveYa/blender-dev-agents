# Set dressing: scatter by rule, density, composition

Plants and grass: `blender-vegetation`. Scatter add-ons (Geo-Scatter, BagaPie): `blender-addons`. Props to dress with: `blender-props`. Kit pieces: `blender-architecture`.

## Layers of a dressed scene

1. Ground and big forms (terrain, cliffs, buildings).
2. Large rocks, trees, ruins: hand-placed hero elements (3 to 12).
3. Mid-size scatter: rocks, stumps, crates, bushes by rule.
4. Small scatter: pebbles, grass tufts, debris, leaves by rule.
5. Hero clutter near the camera: hand-placed, unique, detailed.

Vary scale between layers (each layer about a third to half the size of the one above) so the eye reads depth.

## Geometry-nodes scatter (verified, 5.3.1)

```python
def scatter_group(col, slope_min=0.8):
    tree = bpy.data.node_groups.new("ScatterOnGround", 'GeometryNodeTree')
    it = tree.interface
    it.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    it.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    s_d = it.new_socket("Spacing", in_out='INPUT', socket_type='NodeSocketFloat'); s_d.default_value = 1.0
    s_seed = it.new_socket("Seed", in_out='INPUT', socket_type='NodeSocketInt')
    n, L = tree.nodes, tree.links.new
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    nrm = n.new("GeometryNodeInputNormal")
    dot = n.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = (0, 0, 1)
    L(nrm.outputs["Normal"], dot.inputs[0])
    flat = n.new("ShaderNodeMath"); flat.operation = 'GREATER_THAN'; flat.inputs[1].default_value = slope_min
    L(dot.outputs["Value"], flat.inputs[0])
    dp = n.new("GeometryNodeDistributePointsOnFaces"); dp.distribute_method = 'POISSON'
    dp.inputs["Density Max"].default_value = 5.0
    L(gi.outputs[0], dp.inputs["Mesh"]); L(gi.outputs["Spacing"], dp.inputs["Distance Min"]); L(gi.outputs["Seed"], dp.inputs["Seed"])
    L(flat.outputs[0], dp.inputs["Selection"])
    ci = n.new("GeometryNodeCollectionInfo"); ci.transform_space = 'RELATIVE'
    ci.inputs["Collection"].default_value = col
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    iop = n.new("GeometryNodeInstanceOnPoints"); iop.inputs["Pick Instance"].default_value = True
    L(dp.outputs["Points"], iop.inputs["Points"]); L(ci.outputs["Instances"], iop.inputs["Instance"])
    ri = n.new("FunctionNodeRandomValue"); ri.data_type = 'INT'
    for s in ri.inputs:
        if s.type == 'INT' and s.name == "Max": s.default_value = 2          # three variants: 0..2
    L([o for o in ri.outputs if o.type == 'INT'][0], iop.inputs["Instance Index"])
    rr = n.new("FunctionNodeRandomValue"); rr.data_type = 'FLOAT_VECTOR'
    for s in rr.inputs:
        if s.type == 'VECTOR' and s.name == "Max": s.default_value = (0, 0, 6.2832)
    L([o for o in rr.outputs if o.type == 'VECTOR'][0], iop.inputs["Rotation"])   # random yaw
    rs = n.new("FunctionNodeRandomValue"); rs.data_type = 'FLOAT'
    for s in rs.inputs:
        if s.type == 'VALUE' and s.name == "Min": s.default_value = 0.6
        if s.type == 'VALUE' and s.name == "Max": s.default_value = 1.4
    L([o for o in rs.outputs if o.type == 'VALUE'][0], iop.inputs["Scale"])        # random scale
    L(iop.outputs["Instances"], go.inputs[0])
    return tree, {i.name: i.identifier for i in it.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT'}
```

Chain: `Normal -> Vector Math(Dot Product, (0,0,1)) -> Math(Greater Than, slope) -> Distribute Points on Faces(Selection)`; `Distribute(Poisson; Distance Min, Density Max, Seed) -> Instance on Points(Pick Instance; Instance Index from Random Value INT; Rotation random yaw; Scale random 0.6 to 1.4) <- Collection Info(Separate Children, Reset Children, Relative)`.

Tested on a 20 m hill (40 x 40 grid, peak 4 m) with 3 rocks in a collection: 302 instances without a slope limit, 179 with `slope_min 0.95` (slope mask works); the mesh itself stays empty because the output is instances. Count them from the depsgraph: `sum(1 for i in dg.object_instances if i.is_instance and i.parent and i.parent.original == host)`. Set values through `mod.properties.inputs[id]["value"]` and `host.update_tag()` (5.3 API, see `blender-architecture/references/procedural-buildings.md`).

Output stays as instances (cheap, engines instance them) until you Realize Instances for a single-mesh export; check tris afterwards.

## Rules that read as natural

- Poisson distribution (`distribute_method 'POISSON'`, `Distance Min`) keeps spacing even; `'RANDOM'` clumps.
- Density follows a mask: Noise Texture -> Map Range -> Density Factor for patches; a vertex-group or painted attribute for authored areas; Geometry Proximity (distance to water or a path) to clear paths and fringe shores.
- Slope: rocks like steep and flat; grass and props like flat. Height: snow line, tree line.
- Clusters, not lines: scatter a coarse set of cluster centres, then a dense scatter around each (two Distribute nodes in a chain: second on the first's points).
- Odd counts and triangles beat evenly spaced rows. Leave negative space.
- Align to the surface: use `Distribute Points on Faces` output `Rotation`, or `Align Rotation to Vector(Normal)` (inputs `Rotation, Factor, Vector`, axis X/Y/Z) for objects that should lean with the slope; trees stay vertical.
- Sink instances 5 to 20% into the ground (Set Position -Z by a fraction of height).
- Variation: 3 to 5 meshes per type, random scale 0.6 to 1.4 (non-uniform lightly), random yaw; slight random tilt for rocks.
- Seed: expose `Seed`; re-roll until a composition works, then lock it.

## Hand-placed passes

- Hero rocks and trees at the thirds (see `environment-shots.md`), unique rotations, one overhang.
- Story clutter: a campfire ring, footprints, a broken cart; a few precise props beat many random ones.
- Leading lines: paths, rivers, fences point at the focal point.

## Kits and instancing

- Keep a `Scatter` collection per biome with 3 to 5 variants each; asset-mark it (`blender-asset-libraries`).
- Collection instances (`bpy.data.objects.new(name, None)` with `instance_type = 'COLLECTION'`, verified) for hand-placed groups.
- Instancing keeps the file small; engines render hundreds of instances cheaply, but each distinct material adds a draw call: share one material or an atlas.

## Per style

- PS1: a few dozen billboards and 10 to 30 tri rocks; vertex-colour; fog hides pop-in.
- Low-poly flat: faceted rocks and cones in 3 to 5 colours; palette; very low density with clear silhouettes.
- Toon and painted: fewer, larger, cleaner shapes; painted gradients; outline.
- Realistic: layered density, decals, ground cover; plan instance counts by LOD.

## Traps

- Perfectly even spacing or identical rotation: reads as a pattern; add yaw and scale.
- Scattering on a mesh with unapplied scale: the density changes with the transform.
- Realizing 100,000 instances for an engine: huge meshes; keep instances or merge in clusters.
- Instances inside the camera frustum only matter; test in the final view.
- Rocks floating on slopes: sink more on steep faces.
