# Procedural buildings with geometry nodes

Geometry-nodes fundamentals, fields, zones and node assets: `blender-geometry-nodes`. This file is the building recipe and the 5.3 traps. Modules come from your kit (`modular-kit.md`): the generator's module width and height must equal the wall piece's, or pieces gap and overlap (Buildify note).

## Idea

A building is rows of points, one module instanced per point, stacked per floor. Wall variants come from a collection of modules picked per instance. Realize at the end only when the target needs one mesh; keep instances for engines that import them, or when exporting through a bake.

```
Group Input(Modules X, Module Width) -> Combine XYZ(X) -> Mesh Line(Offset, Count) -> Instance on Points(Pick Instance) -> Instance on Points (floors) -> Realize Instances -> Group Output
Group Input(Modules) -> Collection Info(Separate Children, Reset Children, Relative) -> Instance on Points(Instance)
Random Value(Integer, Max = variants - 1) -> Instance on Points(Instance Index)
Group Input(Floors, Floor Height) -> Combine XYZ(Z) -> Mesh Line(Offset, Count) -> Instance on Points (floors)(Points)
```

## Verified builder (Blender 5.3.1)

```python
import bpy

def set_input(mod, ident, value):
    """5.3: modifier inputs are IDPropertyGroups; set ["value"], then tag the object."""
    mod.properties.inputs[ident]["value"] = value
    mod.id_data.update_tag()

def build_facade_group(name="Facade"):
    tree = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    it = tree.interface
    it.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    for label, kind, default in (("Modules X", 'NodeSocketInt', 6), ("Floors", 'NodeSocketInt', 3),
                                 ("Module Width", 'NodeSocketFloat', 2.0), ("Floor Height", 'NodeSocketFloat', 3.0)):
        it.new_socket(label, in_out='INPUT', socket_type=kind).default_value = default
    it.new_socket("Modules", in_out='INPUT', socket_type='NodeSocketCollection')
    n, L = tree.nodes, tree.links.new
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    row = n.new("GeometryNodeMeshLine"); row.mode = 'OFFSET'; row.count_mode = 'TOTAL'
    ox = n.new("ShaderNodeCombineXYZ")
    L(gi.outputs["Module Width"], ox.inputs["X"]); L(ox.outputs["Vector"], row.inputs["Offset"])
    L(gi.outputs["Modules X"], row.inputs["Count"])
    col = n.new("GeometryNodeMeshLine"); col.mode = 'OFFSET'; col.count_mode = 'TOTAL'
    oz = n.new("ShaderNodeCombineXYZ")
    L(gi.outputs["Floor Height"], oz.inputs["Z"]); L(oz.outputs["Vector"], col.inputs["Offset"])
    L(gi.outputs["Floors"], col.inputs["Count"])
    ci = n.new("GeometryNodeCollectionInfo"); ci.transform_space = 'RELATIVE'
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    L(gi.outputs["Modules"], ci.inputs["Collection"])
    pick = n.new("FunctionNodeRandomValue"); pick.data_type = 'INT'
    for s in pick.inputs:
        if s.type == 'INT' and s.name == "Max": s.default_value = 1     # indices 0..1: two variants
    inst_row = n.new("GeometryNodeInstanceOnPoints"); inst_row.inputs["Pick Instance"].default_value = True
    L(row.outputs["Mesh"], inst_row.inputs["Points"]); L(ci.outputs["Instances"], inst_row.inputs["Instance"])
    L([o for o in pick.outputs if o.type == 'INT'][0], inst_row.inputs["Instance Index"])
    inst_col = n.new("GeometryNodeInstanceOnPoints")
    L(col.outputs["Mesh"], inst_col.inputs["Points"]); L(inst_row.outputs["Instances"], inst_col.inputs["Instance"])
    rz = n.new("GeometryNodeRealizeInstances")
    L(inst_col.outputs["Instances"], rz.inputs["Geometry"]); L(rz.outputs["Geometry"], go.inputs["Geometry"])
    ids = {i.name: i.identifier for i in it.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT'}
    return tree, ids

# host: any object (a plane); kit: a collection of wall modules (each 2 m wide, origin at its floor centre)
tree, ids = build_facade_group()
mod = host.modifiers.new("Facade", 'NODES'); mod.node_group = tree
set_input(mod, ids["Modules"], kit)       # a bpy.types.Collection
set_input(mod, ids["Modules X"], 10); set_input(mod, ids["Floors"], 5)
```

Result with two wall modules of 8 verts each: 6 x 3 gave 144 verts, 10 x 5 gave 400 (as many modules as points, all instances realized). With `Module Width` 4.0 the modules stay 2 m wide and sit 4 m apart: always set Module Width to the kit's real module width.

The module's origin decides placement: a module with its origin at its floor centre starts half a width left of the host origin (x extent -1.0 to 11.0 for six 2 m modules).

## 5.3 API traps (verified)

- `modifier["Socket_1"]` no longer works: `TypeError ... doesn't support IDProperties`. Inputs live at `mod.properties.inputs[identifier]`, and each value is a group (keys `value`, `type`, `attribute_name`). Set `...[identifier]["value"] = x`.
- Do not write `mod.properties.inputs[identifier] = x` directly. It replaced the group with a plain value the modifier ignored (the mesh did not change); a second such assignment raised `Cannot assign a 'int' value to the existing 'Socket_1' Group IDProperty`; assigning an Object this way hung a headless run when the object sat in a child collection.
- Re-evaluation needs a tag: `obj.update_tag()` after changing values, then fetch a fresh `evaluated_depsgraph_get()`.
- Look sockets up by name, not number: build `ids = {name: identifier}` from `tree.interface.items_tree` after creating the sockets.
- Objects and collections can also be set in the node itself (`ci.inputs["Collection"].default_value = col`); that worked in headless runs too.
- Instance on Points inputs: `Points, Selection, Instance, Pick Instance, Instance Index, Rotation, Scale`. Collection Info: `Collection, Separate Children, Reset Children`; property `transform_space` is `ORIGINAL` or `RELATIVE`. Realize Instances: `Geometry, Selection, Realize All, Depth, Preserve Normals` (5.3 adds Preserve Normals for mirrored instances).

## Extending the facade

- Ground floor variants: a second collection picked only for floor 0: feed the point `Index` through Compare and Switch, or use two facades and join (node chain unverified).
- Corners and ends: separate pieces at the first and last column (`Index` equals 0 or `Count - 1`, via Compare and Switch on Instance Index) (unverified).
- Roof: Mesh Line along X and Z, or Grid points on the top plane (`Mesh Grid` inputs `Size X, Size Y, Vertices X, Vertices Y`), instance roof modules.
- Randomness: Random Value (Seed input) per instance for variant picks, small rotations or colour via Store Named Attribute on instances.
- Rooms inside: Boolean or separate interior kit; do not instance furniture at generation time unless asked.

## Game export

Realize Instances and apply to one mesh per building only if budgets allow; otherwise export modules and a placement table, or bake with the Bake node (path templates new in 5.3). Check `check_kit` on the module collection and tris per realized building against the style row. Rules for baked GN outputs: `blender-geometry-nodes/references/bake-and-export.md`.

## Add-ons and learning (research)

Buildify (free), Procedural Building Generator 2, BRiCKiTECT and fulm3d's Geometry Nodes Architecture Toolkit are paid or free generators; Blender 5.3 compatibility not confirmed for each; match their module sizes to the kit. Tutorials: Procedural Sci-Fi (Dune) Buildings, Joe Pavitt (beginner); Kammerbild's procedural-buildings series (version caveats from forum users); CG Boost's dynamic-fence GN lesson for modular repetition.
