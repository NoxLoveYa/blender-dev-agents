# Modular kit: grid, footprint, pivots, snapping

## What a kit is

A system of pieces that snap on a grid and add up to far more than their count (Joel Burgess and Nate Purkeypile, GDC 2013). Hallway kits tile on one axis, rooms on two; a kit tiling on all three axes is hard to build, so give vertical stacking its own sub-kit with a fixed horizontal footprint.

Common pieces: floor, ceiling, wall, doorway (single and double), window, corner, pillar, stairs, plus "glue" pieces that transition between kits (platforms, ledges, tunnels). Build the basic set before any variants; one standard door-frame size across all kits lets doors and AI reuse between kits.

## Pick the numbers once (write them into a table)

| Item | Example values | Source |
|---|---|---|
| Footprint | 2 m or 4 m cube; Skyrim 256 or 512 units (128 units about 6 ft about 2 m) | GDC 2013 slides |
| Sub-kits | multiples of the footprint (256 fits 512; 384 does not fit 256) | GDC 2013 |
| Wall, floor, ceiling thickness | 0.125 m inset in a 3 m footprint (so a double wall is 0.25 m) | Ian London's kit write-up |
| Sub-grid | 0.25 m for trim, recesses and panels (a twelfth of 3 m) | same |
| Door | real 0.91 x 2.03 m; Unity 1.25 x 2.5; Unreal 110 x 220 cm | Level Design Book |
| Interior wall | real 0.15 x 2.44 m; Unity 0.1 x 3.0; Unreal 20 x 300 cm | Level Design Book |
| Minimum hall | real 1.22 m; Unity 2.0; Unreal 150 cm; at least twice the player's width | Level Design Book |
| Step | real 0.18 x 0.28; Unity 0.1 x 0.15; Unreal 15 x 25 cm | Level Design Book |

Unreal and Unity kits often use whole-number metres or powers of two; pick what the team uses. Old Source-engine levels used power-of-two units (Level Design Book).

## Blender setup

- Scene Properties > Units: Metric, Unit Scale 1.0, Length Meters. Grid overlay scale is in Viewport Overlays; scale-1 grid shows 1 m.
- Snapping (scripted, verified enums): `ts = scene.tool_settings; ts.use_snap = True; ts.snap_elements = {'INCREMENT'}; ts.use_snap_grid_absolute = True`. Other element values available: `GRID`, `VERTEX`, `EDGE`, `FACE`, `ORIGIN`, `EDGE_MIDPOINT`, `FACE_MIDPOINT`, `VOLUME`, `EDGE_PERPENDICULAR` (in the 3D viewport header: Snap > Increment, or hold Ctrl while moving).
- Snap step: Overlays or Snap popover; keep it as large as practical (half the footprint, Burgess) so gaps are visible.
- Pivot point for transforms: `ts.transform_pivot_point` values `BOUNDING_BOX_CENTER`, `CURSOR`, `INDIVIDUAL_ORIGINS`, `MEDIAN_POINT`, `ACTIVE_ELEMENT`.

## Pivot and layout

Two valid conventions; pick one per kit and never mix:

- Min-corner pivot (recommended): the piece's bounding box minimum is the object origin, floor at Z = 0. Every position and every size is a whole number of grid steps, and arrays and generators step by the footprint.
- Centre pivot (Ian London's kit): origin at the centre of the footprint; odd-size pieces sit on half steps.

Model inside the footprint: the only moment a surface touches the footprint edge is where it snaps to a neighbour; avoid building to the very edge or outside it (Burgess).

## Kit check (verified)

```python
from mathutils import Vector

def check_kit(objs, grid=1.0, thick=(0.2,), tol=1e-4):
    """Pivot on the footprint's min corner; every size a multiple of grid, or a listed thickness."""
    bad = []
    for o in objs:
        lo = Vector([min(c[i] for c in o.bound_box) for i in range(3)])
        ok_size = all(
            abs(round(d / grid) * grid - d) < tol or any(abs(d - t) < tol for t in thick)
            for d in o.dimensions)
        if lo.length > tol or not ok_size:
            bad.append((o.name, tuple(round(x, 4) for x in lo), tuple(round(x, 4) for x in o.dimensions)))
    return bad
```

Test: a 4 x 0.2 x 3 m wall and a 4 x 4 x 0.2 m floor passed with `grid=1.0, thick=(0.2,)`; a 3.9 m wall failed. Run it on the kit collection after every edit, then also print tris per piece and compare with the style's usual range.

## Worked example: a 2 m kit (one written tutorial, Merustack)

Metric, Unit Scale 1, Increment snap with Absolute Grid on. All pieces share one material.

| Piece | Size (m) | Pivot / cuts |
|---|---|---|
| Floor | 2 x 2 plane or a thin slab | min corner on the origin (move the plane 1 in X and Y after adding it) |
| Wall | 2 x 0.2 x 3 | apply scale, then move 1 in X and 1.5 in Z so the base edge starts at the origin |
| Door wall | wall with an opening | loop cuts at X 0.5 and 1.5, top at Z 2.2; Edge > Bridge Edge Loops (`mesh.bridge_edge_loops`) opens it |
| Window wall | wall with a hole | cuts at X 0.6 and 1.4, Z 1 and 2 (a 0.8 x 1 m window) |
| Pillar | 0.3 x 0.3 x 3 | origin at the base |

UVs: UV > Cube Projection with the **same** `cube_size` on every piece keeps texel density equal across the kit. Checked: `uv.cube_project(cube_size=2.0)` gave 0.5 UV units per metre on the wall, the pillar and the floor alike. In Unity set the move increment to the same 2 so placed pieces land on the grid. These are game proportions (1 x 2.2 m door), not the real-world table above.

## Naming and collections

`Kit_<theme>` collection; objects `<theme>_<type>_<size>_<variant>`, e.g. `stone_wall_4m_door_A`, `stone_floor_4m`, `stone_corner_in`. Collections `Kit_Test` (the assembled test scene) and `Kit_Export`. Put variants side by side on the grid for review. Asset Browser marking: `blender-asset-libraries`.

## Beyond the grid

Kits always feel like kits: right angles, repeats. Counter with a few rotated pieces on a local snap parent (an Empty rotated to the new angle used as the grid), pivot-and-flange hallway pieces (open ends), unique hero pieces, decals and set dressing (`blender-environment/references/set-dressing.md`). Remember rotated pieces open gaps that glue pieces must cover.

## Export of kit pieces

One object per piece, at the origin, scale 1, Z up, materials shared across the kit; collision as separate hulls; trims share one material. Details and engine suffixes: `blender-export`. Check a piece against its neighbour in the engine's own grid (Unreal 100 uu per metre; Godot, Unity 1 unit = 1 m) before building a whole level.

## Traps

- Footprint chosen after modelling: every piece needs rework. Decide in the grey-box stage.
- Mixing pivots: placements land half a step off; the check above flags it.
- Pieces built exactly to the footprint edge on both sides: z-fighting where they meet; inset walls.
- Bevels crossing the footprint: a bevel eats the edge so two pieces show a gap line; keep chamfers inside, or let the neighbour's trim cover it.
