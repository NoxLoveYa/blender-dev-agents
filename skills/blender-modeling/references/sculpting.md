# Sculpting (Blender 5.3)

Enter: Sculpting workspace tab (switches mode), or `Ctrl+Tab` > Sculpt Mode. Brushes are assets since 4.3: pick from the asset shelf (`Shift+Space` popup, or the shelf at the bottom of the viewport). Brush enum names changed in 5.0 (`brush.sculpt_tool` became `sculpt_brush_type`).

## Brushes you need

Keys are the default keymap's essentials (5.3.1). Names are the Essentials asset names.

| Key | Brush | Use |
|---|---|---|
| `V` | Draw | build and cut form (`Ctrl` inverts) |
| `C` | Clay Strips | blocking volume fast |
| `G` | Grab | move large shapes (set Size big, Falloff round) |
| `S` or hold `Shift` | Smooth | relax noise; `Shift+LMB` smooths while another brush is active |
| `I` | Inflate/Deflate | puff or pinch |
| `P` | Pinch/Magnify | sharpen creases |
| `K` | Snake Hook | pull tendrils, horns (works best with Dyntopo or enough geometry) |
| `Shift+T` | Scrape/Fill | flatten |
| `Shift+C` | Crease Polish | hard crease |
| `M` | Mask (toggle) | protect areas; `Alt+LMB` paints mask temporarily, `Ctrl+Alt+LMB` erases it (5.1+) |
| asset shelf | Blur (5.1), Layer, Pose, Boundary, Elastic Grab, Nudge, Cloth family, Scene Project (5.2, drapes onto other objects), Trim, Face Set Paint, Paint (Soft, Hard, Blend, Square) | |

More brush notes (asset names exist in the 5.3.1 Essentials file; behaviour from the 5.3 manual): **Clay Strips** is more aggressive than Clay with a square falloff, for rough volume; **Clay Thumb** pushes in and sideways like a thumb through clay; **Snake Hook** drags and rotates geometry along the stroke; **Pinch/Magnify** pulls toward the stroke centre to polish angles; **Blob** inflates as you draw; **Crease Polish** (`Shift+C`) and **Crease Sharp** pinch creases, Sharp harder; **Scrape/Fill** (`Shift+T`) and **Trim** flatten or cut; **Smear Multires Displacement** and **Erase Multires Displacement** move or remove stored displacement on a Multires object (for example to put detail back onto a seam).

`F` brush size (drag), `Shift+F` strength, `[` and `]` size down/up. Since 5.0 brush size is the **diameter**. Pressure curves for size, strength and jitter are editable (5.0). Brush Falloff panel is called Shape in 5.3.

## Symmetry

Mesh-level mirror: `Mesh.use_mirror_x` / `_y` / `_z` (header Symmetry buttons); radial symmetry is a mesh property since 5.0 (`radial_symmetry`). Symmetry works only if the mesh is symmetric about the object origin: apply scale and set the origin to the centre first. Fix a lopsided sculpt with the Symmetrize operator (`sculpt.symmetrize`, `merge_tolerance`).

## Getting more or less geometry

| Method | Use | Settings |
|---|---|---|
| **Voxel Remesh** | even quads, destroys UVs and shape keys; `Ctrl+R`; `R` drags the voxel size | `Mesh.remesh_voxel_size` 0.1 m default (set 1/100 to 1/200 of the model height, practice), `remesh_voxel_adaptivity`, `use_remesh_preserve_attributes`, `use_remesh_fix_poles`; 5.2: vertex colours are interpolated instead of scrambled. Needs a closed volume: fill holes first, or use Mask Slice and Fill Holes (manual). Keeps masks, face sets and colour attributes; ignores modifiers, shape keys and rigging; not available on a Multires object (manual, 5.2 wording) |
| **Dyntopo** | adds and removes triangles under the brush as you paint; Sculpt menu > Dynamic Topology (`sculpt.dynamic_topology_toggle`) | `Sculpt.detail_type_method`: `RELATIVE` (`detail_size`, pixels), `CONSTANT` (`constant_detail_resolution`, divisor of a Blender unit), `BRUSH` (`detail_percent`, follows brush radius), `MANUAL` (only `sculpt.detail_flood_fill`); `detail_refine_method` `SUBDIVIDE` / `COLLAPSE` / `SUBDIVIDE_COLLAPSE` (all verified). `R` sets detail while hovering. Triangles only; loses colour attributes, UV maps and face sets (manual, 5.2). Keep under about 500k vertices (Studio course, 4.5). 5.2: switching it on no longer asks for confirmation |
| **Multires** | smooth subdivision with levels you can switch while keeping details | Add Multires; Subdivide (Catmull-Clark, Simple, Linear); `Ctrl+0` to `Ctrl+5` set the level (verified keymap), `Alt+1` / `Alt+2` step down / up in Sculpt Mode (verified, also in the manual); `levels` viewport, `sculpt_levels`, `render_levels`; `use_sculpt_base_mesh` (Sculpt Base Mesh: deform the base while the chosen level previews); 5.0 added Conform Base next to Apply Base (moves the base to the subdivided positions); 5.3 shows textures and colour attributes while sculpting a Multires; Unsubdivide / Rebuild Subdivision Levels recover levels from dense meshes (`object.multires_unsubdivide`, `object.multires_rebuild_subdiv`) |
| **Quadriflow** | quad remesh by count | `object.quadriflow_remesh`: `mode` FACES / RATIO / EDGE, `target_faces` 4000, `use_mesh_symmetry`, `use_preserve_sharp`, `use_preserve_boundary`. Properties > Object Data tab > Remesh panel > QuadriFlow Remesh (Voxel Remesh is in the same panel) |
| **Remesh modifier** | non-destructive voxel / smooth / sharp remesh | `voxel_size`, `mode` |
| **Subdivision modifier + Apply** | even smooth subdivision | `Ctrl+2`, Apply |

## Masks, face sets, hide

- Mask: `A` opens the mask pie, `Alt+M` clears, `Ctrl+I` inverts, `Shift+A` expands a mask from the cursor, `B` box mask. Operators: `sculpt.mask_filter` (`filter_type`, `iterations`), `sculpt.mask_from_cavity`, `sculpt.mask_by_color`, `sculpt.mask_init`.
- Face Sets: `Shift+W` expand from the active face set; `Ctrl+W` grow, `Ctrl+Alt+W` shrink; `Alt+W` pie; `H` hides the active face set; `Alt+H` shows all.
- Trim and Add primitive tools exist in the toolbar (primitives in Sculpt Mode since 5.2). Boolean-like trims: `sculpt.trim_box_gesture` (`trim_mode` `DIFFERENCE` / `UNION` / `JOIN`; `trim_solver` `EXACT` / `FLOAT` / `MANIFOLD`, default `MANIFOLD` since 4.5; all verified).
- Filters: Mesh Filter (smooth, inflate, relax...), Cloth Filter, Color Filter (`Ctrl+X` fill in 5.2+).

## Workflow

1. Block: Quad Sphere (5.3, Add > Mesh > Quad Sphere) or a primitive with Subdivision Surface applied, or Voxel Remesh at a coarse size. Shape the silhouette with Grab and Clay Strips.
2. Add resolution only after the large forms read: Voxel Remesh at a smaller size, or Multires. Order that works (Studio course): remesh while the shape still changes, Dyntopo for local detail, Multires once the shape is locked, because Multires makes big proportion changes hard.
3. Move to secondary forms (Draw, Layer), then tertiary detail (Crease, alphas) on the highest level.
4. Smooth often; hold `Shift+LMB`.
5. Freeze good work: Duplicate the object before remeshing.
6. Finish: retopologise (`retopology.md`) and bake the detail down (`blender-uv-texturing` baking). Game assets never ship the sculpt mesh.

## Traps

- Brush does nothing or is too weak: strength under 0.1, Direction add / subtract set wrong, brush Falloff Shape Projected on a thin mesh, or object has Multires at a lower sculpt level.
- Lumpy detail that will not smooth: too few vertices. Remesh smaller, not smoother.
- Symmetry breaks: scale is not applied or the origin is off centre.
- Dyntopo then retopo: UVs and vertex groups are not preserved; do UVs after.
- Pressure sensitivity off on a tablet: Preferences > Input > Tablet.
- `Ctrl+R` in sculpt mode is a different operator with Dyntopo on: detail flood fill instead of voxel remesh.
