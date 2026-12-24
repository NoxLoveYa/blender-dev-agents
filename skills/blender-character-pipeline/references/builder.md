# The builder

## Ring tables

Describe the body as named rings along each chain: torso (`HIP`, `HP`, `B0/B1` belt, `W` waist, `UB` under-bust, `CH` chest, `SH` shoulder, collar `CO/CT`, neck `N0/N1`), arm (root, deltoid cap, sleeve hem `SH` / inside `SI`, elbow pair `A3/A3d`, wrist, hand, thumb), leg (thigh `L1`, `L1m`, knee pair `L2/L2d`, hem `H` / inside `HI`, boot), head (rings from chin to crown, plus `CROWN`, `EAR`). A ring is either a regular n-gon (centre, radii, sides) or an explicit dict of named points; explicit points are how flares, the shoulder cap and the jaw are written. Per-vertex offsets in the ring tuple handle details like the outside of a bend (joint rings: `blender-characters/references/lowpoly-build.md`, "Facts from finished characters").

Build the +X half only: start the torso from a cube cut to 8 around with the ring count from the table; extrude legs from the bottom cap (plus a crotch vertex), arms from the faces under the shoulder, and the neck from the top cap; remove the neck's top cap and grow the head onto that ring. Then add the Mirror modifier (clip + merge) and Smooth by Angle (40 deg).

When a later pass changes proportions, add a block at the end of the builder (`8c`, `8e`, `09` ...) that replaces or remaps tables, and keep the earlier tables untouched, so every step stays reproducible. When remaps stack up, rewrite the affected tables natively in the new frame (hair was rewritten in 8c coordinates rather than scaled again).

**Every ring has its own centre in y (depth).** A leg, arm or torso table with one constant y is a tube. Write the y offsets from
`blender-characters/references/anatomy-depth.md` or from the 3/4 view, front and back radius apart (`rf`, `rb`), not one radius.
Parts that touch (bust and ribs, boot shaft and toe box, fingers and palm) share rings; pushing one closed part into another shows a crease,
a gap from behind and hard shading.

## Clothes as their own objects

The body stays whole and skin-coloured. Pick a garment's faces by ring names (`CLOTH_ZONES`), **copy** them into the garment object, push them out 1.5-3 mm, turn the hem in and copy the weights. Flares are explicit rings (hem flare plus an inside ring that turns back to the skin). Only when the owner asks for a single mesh: give the body faces clothing material slots instead (`assign_materials()`). Raised pockets and ledges are small extra rings or quads. A piece that stands off the body (an open vest) is built by its own function.

## Blender 5.x bmesh quirk

bmesh operators (extrude, bisect, delete) invalidate stored `BMVert` references, so a dict of name -> BMVert breaks after the first operator. Name vertices through an integer custom layer (`bm.verts.layers.int.new("rf_id")`), look them up by that layer after every operator, and remove the layer before writing the mesh. Keep a `VIDX` map (name -> index) filled at the end of `build()` for later scripts (UVs, weights, measurements).

Also: delete face-less edges before writing, sort faces deterministically (`sort_faces()`), and check `0 non-manifold edges` except the mirror seam.

## Head

10 around; rings `M`, `K`, `E`, `T` ... with columns `C` (centre), `F` (front), `SF` (side front), `SB`, `B`. The face slot is a block of those quads (8 per half after the face pass). The neck top ring sits at chin height (the neck-skull joint); the jaw angle lies inside the cheek-to-chin line from the front. A nose is one vertex (`K.C`) pushed out about 1 cm.

## Hair from locks

`scripts/hair_locks.py`: set the `Dome` (skull + 1-2.5 cm), then `cap()` for the dark inner mass, `fan()` for each layer, `lock()` for single
strands (ahoge, side locks). Typical order: nape layer (`start` below the crown, `flare` 0.03-0.05), sides and back, swept fringe
(`sweep`, negative `flare` so the tips tuck in), side curtains, strays. `tag` gives the lock per face for UV strips and paint. Then run the clay
sheet and correct single locks by hand-written specs; the random fan is the start, not the result.

## Hair shell (older single-shell route)

`hair_layout(support)` returns the geometry for both the build and the pack-drape key: a crown point plus 3 dome rings around 20 columns; a fringe as 3 blocks with a flat cut underneath; 7 outer clumps hanging in 5 rows with pointed tips; an inner skirt whose top ring sits 3 mm off the scalp (the only open edge); closed ridge locks (across the face, ahoge). Store per-face attributes (`hair_part`, `hair_clump`, `hair_side`) and per-vertex attributes (`hair_s` along the length, `hair_pair` linking inner to outer) for painting and settling, plus vertex groups per clump for weights. Placement rays start from a head centre (`HAIR_C`), so the hair follows any head-table change.
