---
name: blender-architecture
description: "Buildings, interiors and modular level kits: grid and snapping, wall, floor and roof modules with metric sizes, doors and windows, trim sheets and tiling materials, procedural buildings with geometry nodes, ruins and damage, interiors, and exporting kit pieces to engines. Use for houses, castles, shops, dungeons, city blocks and any architecture."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Architecture and modular kits

Target: render may build one-off geometry; game builds a modular kit with trim sheets and a tris target range.

Buildings, rooms, kits of wall, floor and roof pieces. Props that fill rooms: `blender-props`. Terrain around buildings: `blender-terrain`. Style target ranges: `blender-style-lexicon` (building row). UV, bake: `blender-uv-texturing`. Export: `blender-export`. Verified in Blender 5.3.1 unless marked `(unverified)`.

## Rules

1. One footprint for the whole kit, in metres (start with 2 m or 4 m). Other pieces are multiples of it: a 2 m piece tiles with a 4 m room; a 3 m piece does not tile with a 4 m room. Skyrim's kits used 256 and 512 unit footprints (128 units about 2 m).
2. Same pivot on every piece. Recommended: footprint minimum corner at floor level, so every placement is a whole number of grid steps. Check it in a script (`check_kit`, `references/modular-kit.md`).
3. Build inside the footprint, never past it, with the wall set in from the edge so two pieces back to back do not double the thickness (a 0.125 m inset on a 3 m footprint is one workable example).
4. Snap with Increment, absolute grid (`tool_settings.snap_elements = {'INCREMENT'}`, `use_snap_grid_absolute = True`). Keep snap steps large (half the footprint) so mistakes show as gaps.
5. Metrics follow the player: door about 0.9 x 2.03 m realistic, hall at least twice the player's width, stair riser 0.18 m, ceiling 2.4 to 3 m. Engine kits differ (Unity 3.0 m walls and 2.5 m doors; Unreal 300 cm and 220 cm).
6. Trims and tiling materials over unique textures: one 1024 x 4096 trim sheet can serve a scene of corridor pieces. Keep texel density the same across pieces (512 px/m general, secondary source).
7. Model the kit first as a grey box, test it in a scene (straight, corner, T, door, stairs, roof) and look for gaps before any detail.
8. Procedural generators must match the kit: their module width and height equal the wall piece's.
9. Style row first: PS1 boxes with vertex AO, low-poly flat panels in vertex colour, hand-painted modular textures, PBR modular 2 to 4K.

## Routing

| Task | Load |
|---|---|
| Kit grid, footprint, pivots, snapping, naming, kit check | `references/modular-kit.md` |
| Walls, openings, floors, roofs, stairs with numbers | `references/building-shell.md` |
| Rooms, furniture placement, interior lighting | `references/interiors.md` |
| Geometry-nodes building generators | `references/procedural-buildings.md` |
| Trim sheets, tiling materials, wear, ruins and damage | `references/materials-trims.md` |

## Teach

- The grid is the contract: every piece is a multiple of the footprint and shares one pivot.
- Modules repeat: a few pieces plus rules make many buildings; art fatigue is the cost.
- Trims texture many pieces from one sheet; unique textures only for hero spots.

## Do

1. Read engine and style; fix footprint, wall thickness, door size, floor height. Write them down in one table.
2. Build grey-box pieces on the grid; run `check_kit`.
3. Assemble a test scene; fix gaps and z-fighting.
4. Add bevels and details inside the footprint; UV to the trim sheet.
5. Assemble buildings by hand, with collection instances, or with a geometry-nodes facade.
6. Export each piece at the origin (`blender-export`); keep the kit collection and the test scene.

## Learn more

- Skyrim's Modular Approach to Level Design, Joel Burgess and Nate Purkeypile, GDC 2013, https://www.gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design (intermediate, free).
- Modular kit design, The Level Design Book, https://book.leveldesignbook.com/process/blockout/metrics/modular (beginner, free).
- Geometry Nodes from Scratch, Simon Thommes, Blender Studio, https://studio.blender.org/training/geometry-nodes-from-scratch (beginner to intermediate, basics free, rest membership).
