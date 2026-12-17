# Building shell: walls, openings, floors, roofs, stairs

Metrics below are real-world starting points; the kit's own table (`modular-kit.md`) overrides them. Mark them as general reference sizes unless a source is named.

## Real-world numbers (metres)

| Item | Value | Source |
|---|---|---|
| Door leaf | 0.91 x 2.03 (36 x 80 in); interior 0.61 to 0.91 wide | thesize.net door chart |
| Hall width | 0.91 minimum (US homes, 36 in), 1.22 comfortable | arch2o dimensions guide |
| Ceiling, habitable | 2.13 minimum (7 ft); 2.4 to 2.7 typical | IRC 2024 ch. 3; typical value general |
| Stair riser | 0.196 maximum (7 3/4 in), US homes; 0.178 (7 in) commercial | IRC / IBC |
| Stair tread | 0.254 minimum (10 in) homes; 0.279 (11 in) commercial | IRC / IBC |
| Stair headroom | 2.03 (6 ft 8 in) | IRC |
| Stair width | 0.91 clear (homes) | IRC |
| Guard height | 0.91 (36 in) | IRC |
| Window sill | about 0.9; head about 2.0 | general |
| Wall thickness | 0.1 to 0.3 (interior stud 0.1 to 0.15; masonry 0.3) | general |

Games stretch these: wider halls, taller doors. Keep ratios (door about 0.45 of the wall height, hall at least twice the player's width).

## Walls

- Plane or box, then Solidify for thickness: `thickness=0.2`, `offset=-1.0` keeps the face on the grid line (verified: a 4 m plane gave 4.0 x 1.0 x 0.2 after rotating it upright). `use_even_offset` on.
- Box walls: scale a cube (4 x 0.2 x 3), apply scale, set the origin to the min corner (`modular-kit.md`).
- Openings (doors, windows): Boolean Difference with cutters in a collection `Openings` and `operand_type = 'COLLECTION'` (verified: a 6 x 0.2 x 3 wall with two window cutters evaluated to 52 tris). Cutters thicker than the wall. Each opening also gets a frame mesh (a box ring) that fits.
- For kits, make door and window pieces as complete modules (wall + opening + frame) so openings never need booleans in the engine.
- Corners and ends: inner corner, outer corner and pillar pieces cover joints so wall ends do not show.
- Repeating: Array modifier, `fit_type = 'FIXED_COUNT'`, `count`, `use_relative_offset = False`, `use_constant_offset = True`, `constant_offset_displace = (module, 0, 0)`; `use_merge_vertices = True` for continuous meshes. `fit_type` also `FIT_LENGTH` (with `fit_length`) and `FIT_CURVE` (with `curve`) to follow a curve (verified property names).

## Floors and ceilings

Slab 0.15 to 0.3 m thick for upper floors; a plane + Solidify. Stairwell openings cut with a Boolean. Kits: floor piece = footprint x footprint with a 0.125 m set-in (see the kit table). Ceiling pieces are floors flipped, or the same piece reused.

## Roofs

- Gable: a prism (box, then move the top edge loop up and in); overhang 0.3 to 0.5 m; pitch 30 to 45 degrees.
- Hip: pyramid frustum; flat: slab with a parapet.
- Tiles: Array of one tile along both axes, or a trim/tiling texture for games; low-poly styles: faceted planes with a vertex-colour ridge. Distant LODs drop tiles and bake the roof shading into a texture.
- Eaves, ridges and gutters: small separate pieces on the kit grid.

## Stairs (formula and array)

Count steps from the rise: `n = ceil(total_rise / max_riser)`, `riser = total_rise / n`; a straight flight has one tread fewer than risers because the top step is the upper floor.

```python
import math
def stair_steps(total_rise, max_riser=0.18):
    n = math.ceil(total_rise / max_riser)
    return n, total_rise / n          # 3.0 m rise -> 17 steps of 0.1765 m (verified)
```

A flight from one step mesh (origin at the step's min corner) and an Array:

- `a = step.modifiers.new("Steps", 'ARRAY')`; `a.count = n`; `a.use_relative_offset = False`; `a.use_constant_offset = True`; `a.constant_offset_displace = (tread, 0, riser)`.
- 17 steps with tread 0.28 and rise 3.0 evaluated to a 4.76 m run and a 3.0 m height (verified).
- Landings every 12 to 16 steps; long flights feel monumental or industrial, not domestic (Level Design Book). Slope 30 to 35 degrees (7:11 gives 32).
- Spiral: Screw modifier (`angle`, `screw_offset`, `steps`, `axis`, `iterations`, `use_merge_vertices`, verified names), or an Array with a rotation offset (`use_object_offset` and an Empty).
- Ramps: 1:12 slope for accessible ramps (real); games often use steeper.

## Doors and windows as kit pieces

- Door: frame + leaf; leaf origin at the hinge edge, leaf separate when it opens in game.
- Window: frame, glass (transparent material, thin pane), sill. Glass in realistic styles uses Principled `Transmission Weight` and IOR 1.45; for games alpha-blended or alpha-hashed (`blender-uv-texturing`).
- Standardise one door frame across kits so doors and AI reuse everywhere (Burgess).

## Ruins and variation at shell level

Cut walls with a noisy boolean, remove some modules, rotate pieces slightly; see `materials-trims.md`.

## Traps

- Wall thickness unequal across pieces: gaps at corners.
- Cutters coplanar with the wall: failed boolean; make them thicker.
- Solidify with unapplied or negative scale: thickness flips or varies.
- Stairs made of one mesh per step in a game: heavy; one mesh with an Array applied.
