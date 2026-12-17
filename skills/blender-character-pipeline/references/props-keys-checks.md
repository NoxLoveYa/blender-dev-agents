# Props, fit shape keys and crossing checks

## Props

- Separate objects (`<Char>_hat`, `_pack`, `_rod`), each with its origin at its socket position; materials merged per object onto a props atlas after painting. Build each in its own function from tables.
- Held tool (rod, staff): local +Z runs butt -> tip, a child empty `ToolTip` at the tip, any attachment (a reel, say) on local -Y. A review-only transform places it in the hand before the rig exists.
- Straps start as part of the pack (strap path points over the shoulders and down the chest, snapped onto the body or vest with a few mm offset), and become a separate skinned object at rig time.

## Fit shape keys with a settle loop

`hair_tuck` (under the hat) and `hair_pack` (draped over the backpack):

1. Build the prop at its final place first (build order: pack -> settle hair -> hat -> settle again).
2. Loop: find hair faces crossing the prop (or the body), move their vertices outward / under along a sensible direction (radially from the head centre above the brim, down below it; up and back over the pack), move each inner vertex with its outer partner (`hair_pair`) so layers never cross, spread the move to neighbouring columns, repeat until the crossing count is 0.
3. Keep a clearance (3 mm at rest, 4 mm from the pack, check the pack's corners too).
4. Store the result as a shape key; leave the basis as the rest hair. Check crossings with each key at 0 and at 1, and both together. Export with default weight 0; the engine drives them.

Rebuilding a key must not delete the other key; clear only the one being rebuilt.

## Crossing checks

- `check_intersections(obj)`: BVH self-overlap on the evaluated mesh, ignoring face pairs that share a vertex; prove it works once by pushing a hem into a boot on purpose (it should report crossings).
- `check_prop(a, b)`: overlap pairs between two evaluated objects. Run hair x body, hair x vest, hair x hat, hair x pack, vest x body, straps x vest, prop x body, per shape-key state and per test pose.
- Hidden crossings count too (a closed shell's underside inside the skull); an open inner edge 3 mm off the scalp removes them.
- Some crossings are by design (tool through the closed fist, strap ends inside the pack); list them as expected so they are not mistaken for regressions.
