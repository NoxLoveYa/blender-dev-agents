# Zones: Repeat, For Each Element, Simulation, Closure, Bake

API and results checked in Blender 5.3.1 headless. A zone is an Input node plus an Output node joined by `pair_with_output`; items (extra data carried through) live on the Output node.

## Repeat zone

Runs the body N times; the Geometry and every item flow round.

```
Group Input(Geometry) -> Repeat Input(Geometry); Repeat Input.Iterations = 3
Repeat Input(Geometry) -> Transform Geometry(Translation (0,0,1)) -> Repeat Output(Geometry) -> Group Output
```

Verified: a unit cube ends at z 2.5 to 3.5 after 3 iterations.

```python
ri = tree.nodes.new('GeometryNodeRepeatInput'); ro = tree.nodes.new('GeometryNodeRepeatOutput')
ri.pair_with_output(ro)                      # returns True; sockets: Iterations, Geometry, then items
ro.repeat_items.new('FLOAT', 'Acc')          # extra item, shows on both nodes
```

`Repeat Input` also outputs `Iteration` (0-based index). Use it for growing sizes, tree-branch generations, relaxation (move points toward neighbours' average each pass). Cost multiplies with iterations: keep the body light and the count exposed. 5.3 added link-drag-search on the Iterations socket.

## For Each Element zone

Runs the body once per element of a domain and joins the results.

```
Mesh Line(Count 3) -> Mesh to Points -> For Each Element Input(Geometry)
Index (zone output "Index") -> Math(MULTIPLY 3) -> Combine XYZ(X) -> Transform Geometry(Translation)
Cube -> Transform Geometry -> For Each Element Output(generation item "Geometry")
For Each Element Output(output 3, the generation geometry) -> Group Output
```

Verified: 3 elements give 3 cubes, 24 vertices.

```python
fi = tree.nodes.new('GeometryNodeForeachGeometryElementInput'); fo = tree.nodes.new('GeometryNodeForeachGeometryElementOutput')
fi.pair_with_output(fo); fo.domain = 'POINT'   # POINT, EDGE, FACE, CORNER, CURVE, INSTANCE, LAYER
fo.input_items.new('FLOAT', 'Scale')            # passed in from outside
fo.main_items.new('FLOAT', 'Val')               # written back onto the input geometry
fo.generation_items.new('GEOMETRY', 'Geo')      # new geometry, joined across elements
```

Defaults on a fresh node: one generation item named Geometry. Sockets by position: inputs `[main (empty), Geometry (generation), extend]`; outputs `[Geometry (the input, with main items applied), main extend, Geometry (generation result, identifier Generation_0), extend]`. Link by identifier or index, not by name: two outputs are both called Geometry.

Use it for per-face building floors, per-point unique pieces, per-curve different profiles. Prefer a field (Instance on Points with Pick Instance) when the variation is only choosing among a few pieces; the zone is slower.

## Simulation zone

Keeps state from one frame to the next. Modifier only (not in tools).

```
Group Input(Geometry) -> Simulation Input(Geometry); Simulation Input.Delta Time -> Combine XYZ(Z) -> Transform Geometry(Translation)
Simulation Input(Geometry) -> Transform Geometry -> Simulation Output(Geometry) -> Group Output
```

```python
si = tree.nodes.new('GeometryNodeSimulationInput'); so = tree.nodes.new('GeometryNodeSimulationOutput')
si.pair_with_output(so); so.state_items.new('FLOAT', 'Vel')   # Geometry item exists by default
```

Sockets: input outputs `Delta Time`, Geometry, items; the Output node has a `Skip` boolean input.

Verified behaviour (translate by Delta Time at 24 fps, frames 1 to 48):

- Stepping frame by frame: mean z 0.0 (f1), 0.042 (f2), 0.5 (f13), 1.0 (f25).
- Jumping from frame 1 straight to 25 gave 0.042: one step, not the result. In a script, call `scene.frame_set(f)` for every frame in order.
- Rewinding to the start frame resets the state.

Bake so the owner can scrub and so renders are deterministic:

```python
bpy.ops.object.simulation_nodes_cache_bake(selected=True)   # object selected + active
# after the bake: frame_set(25) -> z 1.0 even when jumping; verified
bpy.ops.object.simulation_nodes_cache_delete(selected=True)
```

Bake settings per simulation: `mod.bakes[i]` has `frame_start`, `frame_end`, `use_custom_simulation_frame_range`, `bake_target`, `bake_mode`, `directory`, `use_custom_path`. `mod.bake_target` is `PACKED` (inside the blend file) or `DISK` (`mod.bake_directory`, empty by default). Also `simulation_nodes_cache_calculate_to_frame`.

Physics in 5.2 and later: an experimental physics system on top of simulation zones (hair and cloth assets under `datafiles/assets/nodes/geometry_nodes_dynamics_assets.blend`: Collider, Custom Force, Hair Dynamics, Cloth Dynamics (Experimental)), and in 5.3 an XPBD Solver node (`GeometryNodeXPBDSolver`). Treat as experimental (unverified in use).

## Bake node (any frame, any tree)

`GeometryNodeBake` stores whatever you link once and replays it: no simulation needed. Use it to freeze an expensive scatter or tree, or to keep a result while you edit around it. Items: `bake.bake_items`. Operators: `bpy.ops.object.geometry_node_bake_single(session_uid=..., modifier_name=..., bake_id=...)`, `geometry_node_bake_delete_single`, `geometry_node_bake_pack_single`, `geometry_node_bake_unpack_single`. 5.3: the bake path accepts a template (Bake node path-template support in the release notes).

## Closures, bundles, lists (5.0 to 5.3)

- **Closure zone** (`NodeClosureInput` / `NodeClosureOutput`) plus `NodeEvaluateClosure`: pass a snippet of nodes into a node group and run it there; closures may recurse up to a limit (5.2). Operator `node.add_closure_zone`.
- **Bundles**: Combine / Separate / Join Bundle (5.0), Get / Store Bundle Item with `/`-separated paths (5.1), Set / Get Geometry Bundle attaches a bundle to a geometry (5.2).
- **Lists** (5.2): Field to List, Closure to List, Get List Item, List Length, Filter List, Sort List, Combine List (5.3). Math nodes work on lists directly.
- Not evaluated here; use them for node-group APIs and tools, not for first scatter work.

## Traps

- Inside a For Each zone the body sees one element as geometry (the `Element` output), so Position and Index there are relative to that element, not the whole mesh.
- Link every item through the body to the Output node; an item left unlinked passes its initial value on (general behaviour, not tested here).
- Bake with the final settings; a bake made before a change in the tree is stale and must be deleted and redone.
