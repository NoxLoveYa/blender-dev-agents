# Seams and unwrapping (Blender 5.3)

UV = a 2D copy of the mesh surface (U right, V up, 0 to 1 square). Each material slot or texture reads UVs from a UV map. Blender limit: **8 UV maps** per mesh (verified: the 9th `uv_layers.new` returned None).

## Before you unwrap

1. Apply scale (`Ctrl+A` > Scale): unapplied or non-uniform scale gives distorted islands and wrong texel density.
2. Clean the mesh (`blender-modeling/references/mesh-checks.md`): no doubles, normals consistent.
3. Finish the modelling; topology changes after unwrapping break the UVs.
4. Open the **UV Editing** workspace (3D Viewport in Edit Mode on the left, UV Editor on the right). Since 5.0 UV **sync selection is on by default** (`ts.use_uv_select_sync`): selecting in either view selects in both, and the UV editor shows every face.

## Seams

- Mark: Edit Mode > Edge select (`2`) > select edges > Edge > Mark Seam (`Ctrl+E` menu, or `Ctrl+E` in the UV Editor). Clear Seam is the next item.
- A seam is where the surface is cut open. Islands = pieces between seams.
- Place seams where they hide: under or behind the object, along hard edges and material borders, hinge lines (arm underside, sleeve inside, the back of a head), where texture colour changes anyway.
- Cut a closed shape (cylinder, sphere) with at least one seam, plus caps cut from the tube: a cylinder = one lengthwise seam plus each cap's rim.
- Seams from existing islands: UV > Seams from Islands (`uv.seams_from_islands`, `mark_seams`, `mark_sharp`).
- Tools: 5.1 loop and ring select delimiters stop at seams (redo panel); `Ctrl+LMB` shortest path then mark.
- Fewer seams means more stretch; more seams means less stretch but more padding waste and more visible joins. A good first try is 1 seam per limb and 1 per cap, then add seams where the Stretch overlay shows distortion.

## Unwrap methods

UV menu (in the UV Editor or `U` in the 3D Viewport) > Unwrap (`uv.unwrap`, parameter `method`):

| Method (`method=`) | Use |
|---|---|
| `ANGLE_BASED` | default choice in the UI; keeps angles; good on organic and mixed shapes |
| `CONFORMAL` | keeps local shape; simple developable shapes, can distort area |
| `MINIMUM_STRETCH` (4.3+, SLIM algorithm) | less distortion on hard cases; iterative; also with Live Unwrap; `no_flip=True` forbids flips; flags and `uv.minimize_stretch`: `uv-stretch-and-quads.md` |

Always pass `method=` in scripts: in 5.3.1 the operator's RNA default reads `CONFORMAL`, while the UI shows Angle Based.

Other parameters (operator defaults): `fill_holes` False, `correct_aspect` True, `use_subsurf_data` False (on: unwrap uses the Subdivision Surface result), `margin_method` `SCALED` / `ADD` / `FRACTION`, `margin` 0.001, `no_flip`, `iterations` 10, `use_weights` + `weight_group` + `weight_factor` (a vertex group gets more UV area), `use_original_bounds` (5.2, keeps islands in the original bounding box). The redo panel may show other starting values: set what you need.

Pins: select vertices, `P` pin, `Alt+P` unpin; pinned vertices stay while the rest unwraps. 4.0 added Invert Pins (UV > Pin).

| Projection / helper | Operator | Notes |
|---|---|---|
| Smart UV Project | `uv.smart_project` | `angle_limit` default 66 degrees, `island_margin` 0, `area_weight` 0, `rotate_method` AXIS_ALIGNED / _X / _Y, `scale_to_bounds` off. Fast for hard-surface props; island count is high |
| Cube / Cylinder / Sphere Project | `uv.cube_project`, `uv.cylinder_project` (`direction`, `align`, `pole`, `radius`), `uv.sphere_project` | quick for symmetrical shapes; seams where the projections meet |
| Project from View | `uv.project_from_view` | UV equals the camera view; for decals and face photos |
| Follow Active Quads | `uv.follow_active_quads` (`mode` EVEN / LENGTH / LENGTH_AVERAGE) | needs an **active face** ("No active face" error otherwise). Unrolls a quad strip into a straight rectangle (template rule: `uv-stretch-and-quads.md`) |
| Lightmap Pack | `uv.lightmap_pack` | non-overlapping, for baked lightmaps; `PREF_PACK_IN_ONE`, `PREF_BOX_DIV` 12, `PREF_MARGIN_DIV` 0.1 |
| Reset | `uv.reset` | each face fills 0 to 1: for tiling and texture atlases |
| Mirrored copy | `uv.copy_mirrored_faces` (`mesh_axis`, `uv_axis`, `precision`); `Mirror` modifier `use_mirror_u` / `use_mirror_v` (+ `mirror_offset_u`) | symmetric halves share the texture: halves the texture cost, but baked or painted details would repeat |

## Straighten and align

- UV Editor menus (verified in the 5.3 UI): UV > Unwrap submenu (Smart UV Project, Lightmap Pack, Follow Active Quads, Cube / Cylinder / Sphere Project, Project from View), UV > Pin / Unpin / Invert Pins, Seams from Islands, Pack Islands, Average Islands Scale, Arrange Islands, Minimize Stretch, Stitch, Align Rotation, Reset, Snap, Mirror > Copy Mirrored UV Coordinates. Select menu: Overlap, Winding, Tile (5.1).
- Rotate islands to the grid: UV > Align Rotation (`uv.align_rotation`, `method` AUTO / EDGE / GEOMETRY, `axis` X / Y / Z).
- Align selected vertices or edges: `Shift+W` (`uv.align`, `axis` ALIGN_S / T / U / AUTO / X / Y, `position_mode` MEAN / MIN / MAX). Used to make hems and trim edges straight.
- Arrange and align islands: UV > Arrange Islands (5.0, `uv.arrange_islands`; `initial_position` BOUNDING_BOX / UV_GRID / ACTIVE_UDIM / CURSOR, `axis`, `align`, `order`).
- Mio3 UV extension (installed in the Blender Guru donut part 6): Gridify, Straighten, texel-density match (extension page and options not verified; single source: the course chapters).

## Check the result

- UV Editor > Overlays > **Stretch** (`SpaceUVEditor.show_stretch`, `display_stretch_type` ANGLE or AREA): blue = fine, red = stretched. Fix red with a seam, a different method or Minimize Stretch (guideline from the research digest).
- Test image: Image > New > Generated Type UV Grid or Color Grid (`generated_type`), assign through a material or the UV editor image slot. Squares must stay square and equal size across the mesh.
- Overlap check: UV > Select Overlap (`uv.select_overlap`, 5.2 supports islands). Flipped faces: Select by Winding (5.2, `uv.select_by_winding`).
- Wasted space: islands cover at least 70 to 80 percent of 0-1 on a texture-heavy asset; low-poly pixel assets can stay lower (practice).

## Editor keys (UV Editor)

`1 2 3` vertex / edge / face, `4` island select toggle (`ts.use_uv_select_island`), `L` / `Ctrl+L` linked, `Alt+click` loop, `Y` split, `V` rip, `Alt+V` stitch, `M` merge, `P` / `Alt+P` pin, `Ctrl+E` mark seam, `Shift+S` snap pie, `Shift+W` align, `Numpad` move by UDIM tile, `Shift+Numpad` by pixel (5.0).

## Scripts

```
import bpy, math
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)   # verified
bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.0)                           # verified, all three methods run
bpy.ops.object.mode_set(mode='OBJECT')
```
For seams by code: `bm.edges[i].seam = True` in `bmesh`, or `me.edges[i].use_seam = True` (verified property). Unwrap after seams. Programmatic straight strips: `blender-character-pipeline/references/uv-and-paint.md`.

## Traps

- UV islands outside 0-1 go to other UDIM tiles (1002, ...): fine for UDIM, wrong for a single image.
- Texture looks mirrored: a mirrored UV island flips the texture. Check text and logos.
- Seams show after baking: raise bake margin or move the seam.
- `bpy.ops.uv.*` needs Edit Mode and a selection; `No active face` for Follow Active Quads.
- Subdivision Surface changes UV interpolation: set UV Smooth to Preserve Boundaries (default), and Live-Unwrap with Use Subdivision Data.
