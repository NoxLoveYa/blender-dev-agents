# What changed from 4.x to 5.3 (read before trusting a tutorial)

Source: the official 5.0, 5.1, 5.2 and 5.3 geometry-nodes and Python API release notes, plus node checks in 5.3.1. Older rows are marked (from memory) where no 5.x note covers them.

## Tutorial traps

| You see in a tutorial | In 5.3 |
|---|---|
| Point Distribute, Rotate Points | Gone. Use `Distribute Points on Faces` / `Distribute Points in Volume`, `Rotate Instances`. Creating them raises (checked) |
| Auto Smooth checkbox | Gone since 4.1. Use the `Smooth by Angle` asset or `Set Shade Smooth` plus `Set Mesh Normal` (from memory for the date; asset present in 5.3) |
| Rotate Euler, Align Euler to Vector | Still creatable but superseded: use `Rotate Rotation`, `Align Rotation to Vector`; rotation sockets are a Rotation type (Instance on Points `Rotation`) |
| Curve to Tube as a node | It is a node-group asset in Essentials, not a built-in node |
| `mod["Socket_2"] = 5` in a script | TypeError since 5.2. Use `mod.properties.inputs.Socket_2.value` |
| Compare / Random Value sockets by `Socket_n` or fixed index | 5.2 changed their identifiers; address by name |
| Viewer only shows geometry | Since 5.0 it shows any field or value, with dynamic inputs |
| Realize Instances is a plain node | Has `Selection`, `Realize All` and `Depth` inputs (checked); 5.3 adds `Preserve Normals` for mirrored instances |
| Scatter by particles | Use Distribute + Instance on Points or the `Scatter on Surface` asset |

## By release

- **4.x** (from memory, check the course outline): Simulation zone (3.6), Repeat zone (4.0), node tools (4.0), Bake, Index Switch and Menu Switch (4.1), matrix sockets and interactive tools (4.2), gizmos and For Each Element (4.3).
- **5.0**: Bundles (Combine, Separate, Join), Closure zone and Evaluate Closure, volume-grid nodes (Store / Get Named Grid, Mesh to SDF Grid, Points to SDF Grid, Mesh to Density Grid, Grid to Mesh, Voxelize, Prune, Field to Grid, curl, divergence, Laplacian, gradient, SDF boolean and filters, Advect Grid), Viewer for any data, UV Tangent node (MikkTSpace), more Essentials assets, `id` is a generic attribute, Random Value draws large integers differently (old seeds give new numbers), menu inputs on more nodes, optional Manage panel on modifiers, node tools keep shape keys.
- **5.1**: Get Bundle Item / Store Bundle Item with `/` paths, Bone Info, per-tool operators (tools must be re-saved in 5.1), Fill Curve `Fill Rule`, UV Unwrap minimum stretch and No Flip, Pack UV Islands custom region, Matrix SVD, ctrl+F search over warnings.
- **5.2 LTS**: experimental physics (hair, cloth) in dynamics assets, Geometry Bundles (Set / Get Geometry Bundle), Lists (Field to List, Closure to List, Get List Item, List Length, Filter List, Sort List), Collection Children, Sample Sound Frequencies, Geometry Nodes modifiers on Empty objects and collection instances, Merge Points / Cluster by Distance / Cluster by Connected, **Mesh Bevel** node, Capture Attribute `Selection`, Rename Attribute, Get Attribute Names, **Transfer Attributes**, 4D float attributes, Set NURBS Order / Weight, string nodes (Trim, Reverse, Set Case, Split, Slice, Replace), `Scene Frame` default input, new bundled assets (space and projection), Instance Reference, Get Geometry Component, recursive closures, the **Python API change** for modifier inputs and outputs, field evaluation de-duplication.
- **5.3**: volume-grid nodes for custom fluids (Rasterize Points, Poisson Solver, Grid Topology Boolean, Deactivate Voxels, Get Grid Names, quadratic and cubic Sample Grid), **Construct Curves**, Miter Scale on Curve to Mesh, NURBS input nodes, Grease Pencil input nodes, Combine List, Get Vector Component (also in shader and compositor), Geometry Materials, Realize Instances `Preserve Normals`, Bone Info envelope outputs, Bake node path templates, Index Switch drag-to-search, Repeat zone link-drag-search. Also present in the 5.3 build: `XPBD Solver` node and `Import SPZ` / `Import VDB` / `Import OBJ` nodes (node list check). Asset libraries as extensions (see `blender-asset-libraries`).

## Checks that still apply

- Before using any node idname from memory, create it in 5.3 (`tree.nodes.new(idname)` raises if gone) and print its sockets.
- 5.4 is in alpha; a BlenderNation lead (16 Dec 2026) mentions new Boolean tools coming. Not checked; do not assume them.
- Files made in 5.x do not open cleanly in 4.x when they use bundles, closures, lists or grids; say so before handing a `.blend` to someone on an older version.
