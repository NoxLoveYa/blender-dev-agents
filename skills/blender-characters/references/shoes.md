# Shoes, boots, sneakers, heels (any style)

Blender 5.3. From two pairs built for about 1.7 m anime game characters: a heeled lace-up boot and a chunky platform sneaker. The owner called the
first version's details perfect and still rejected both: "too bulky, too short". The second version kept every detail and only changed the shape.
Numbers are those two pairs: a check, not a rule. The owner's words and picture win; chibi, blocky and clown shoes are short and fat on purpose.

## 1. Shape before detail

Three things make a shoe read bulky. Longer alone did not fix it; all three moved together.

| Measure | Heeled boot: rejected -> approved | Platform sneaker: rejected -> approved |
|---|---|---|
| Length / body height | 12.5% -> **14.6%** | 15.1% -> **16.6%** |
| Length / head (chin to crown) | 0.89 -> **1.04** | 1.09 -> **1.20** |
| Length / width | 2.7 -> **3.2** | 2.4 -> **2.9** |
| Top of the toe, 10% back from the tip, in shoe lengths | 0.34 -> **0.28** | 0.40 -> **0.29** |
| Same, 20% back | 0.40 -> **0.33** | 0.47 -> **0.36** |

- A bare adult foot is about 15% of the height `(rule of thumb, a little less for women)`. A sneaker adds length; a raised heel shortens the
  footprint, but the boot at 12.5% read as a stub.
- To slim a shoe, **lengthen the toe, lower the toe box and thin the platform**; do not scale the whole shoe. The heel stays under the ankle:
  new length goes forward.
- The approved chunky sneaker kept its panels and details; the last grew longer, the toe dropped and the platform got thinner.
- Run `scripts/shoe_measure.py` on the plain shape **before** any lace or panel, and again at the end. Reference picture: measure it the same way
  from a true side view.
- Look at a full side view at body scale, with the **whole toe in the picture**. A close-up that cropped the toe hid this fault for a whole round.
- Show the owner the grey shape on the body, side and 3/4, before the details.

## 2. Pick the build

| Look | Build |
|---|---|
| psx, lowpoly | its own shell over the bare foot, shaft to toe in one run of rings, painted detail: `blender-characters/references/anatomy-depth.md` (Feet and shoes) |
| anime, toon, cartoon game | sections 3 and 4: a last, panels laid on it, modelled sole and laces. The two pairs used 7,400 and 9,300 tris |
| realistic | same order, then sculpt creases and bake (`retopo-bake.md`) |
| swappable shoe from the body's foot | `gear-swap.md` step 6, then check section 1: a scaled foot gives a fat shoe |

## 3. The last (the foot-shaped base)

A shoemaker's last is the solid foot form a shoe is built on. Build it first; every other part is placed on it.

- A closed band of rings from the sole line (`v = 0`) to the opening (`v = 1`), `u` running around the shoe from the toe. Each ring row holds: toe y, heel y,
  half width at ball, waist and heel, height at toe and at heel. Smooth between rows without overshoot. About 8 rows are enough.
- Widest at the ball, narrower at the waist, round at the heel. The outline is fuller than an ellipse at the toe. Turn the toe in 2-5 mm, so left and
  right differ.
- The toe rings lean back as they rise: a low wedge, not a wall. The toe tip lifts 6-7 mm off the floor (toe spring).
- A heel raises the back of the sole line; the arch climbs between ball and heel and shows daylight under it.
- Give it two functions: `at(u, v, lift)` -> point and normal, and a ray cast that returns the radius in a direction. Then a panel is a rectangle in
  `u, v`, and changing the last moves everything with it. This is why the longer version took one table edit and no new details.

## 4. Parts, inside to outside

Sizes for a 1.7 m character.

| Part | How | Size |
|---|---|---|
| Upper | the last's surface, painted seams, thread, mesh | 32 columns, 13 rows |
| Sole wall | rings offset outward from the last's sole line: welt, groove, midsole, groove, tread. The grooves make it read as layers | platform 12-14% of the length at the toe |
| Tread | real lugs or a notched edge, plus a painted pattern under the sole | lugs 3 mm |
| Heel | its own column, narrow in the middle, flat front face, a cap at the floor | |
| Toe cap, mudguard, heel counter | raised patches with their edge turned down to the surface, a contact shade painted under the edge | 2-2.4 mm |
| Piping | 4-sided cord on the panel's edge | radius 1.5 mm |
| Tongue, eyestays | patches under and beside the laces, a little puffed | |
| Laces | flat ribbons that arch over the tongue, crossing one above the other; eyelets or loops at each end | 3.5 mm on a boot, 7 mm on a sneaker |
| Strap | band whose radius comes from the ray cast on the upper **and** leg, plus the lift; then buckle, keeper, holes | |
| Sock or lining | dark tube inside the opening | fills the hole when the foot points |

- When geometry replaces a painted lace, strap or seam, remove the paint; both together look like a double image.
- Text and logos: check both feet and the underside. A mirrored shoe mirrors its text; flip U on one side.
- Keep the whole bare foot inside the shoe and measure its clearance per height slice; narrow the foot or widen the last where it pokes through. Never delete the foot: the owner hides the shoes.
- Shared texture sheet: place the big tiles (upper, wall) first, or reserve their space. Late large tiles find no free rectangle.

## 5. Weights and poses

- `Foot` and `Toes` blend across the ball over 3-4 cm; heel, counter and arch are all `Foot`. The upper's top edge blends into `LowerLeg`. Small hard
  parts (buckle, eyelet, stud) take one weight for the whole part. The two pairs needed 2 influences.
- The sole's lowest point is z = 0. After a change of length or platform, check the floor contact in every existing animation, then re-export and
  re-render it: a saved scene or video still holds the old shoe.
- **Heel-up:** pivot at the `Toes` bone's head and turn `Toes` back by the same angle, so the toes stay flat; straighten them early in the swing.
  Toe-up: pivot at the back edge of the heel. A rigid foot rolled over a guessed point sank 10 mm; this gave 0 with the longer shoe.
- Render **tiptoe, pointed, flexed and kneeling**, from the side, 3/4 and back.

| Fault in a pose | Fix |
|---|---|
| Pull tab or heel panel comes through the trouser hem on tiptoe | lay it flat against the heel and end it under the panel's edge; moving it lower made it worse |
| Hollow opening on a pointed foot | sock or lining tube |
| Boot front comes through the hem when flexed | hem 1 cm clear of the instep |
| Strap sinks into the upper or floats | take its radius from the real surface, not from an ellipse |

## 6. Check

1. `scripts/shoe_measure.py`: the first four lines of section 1, and lowest point 0. Compare with the reference, or the closest row above.
2. Renders: outer side, inner side, front, back, 3/4, top, underside, and the full body from the side. Before and after from the same camera.
3. The four poses, then every frame of each animation: print the lowest shoe point of the evaluated mesh (sinking more than 3 mm shows), and look at
   the frames where a foot lands or leaves.
4. No zero-area faces, weights sum to 1, both feet read correctly.

A build kit in Python is not included; the last table and `at(u, v, lift)` above are enough to write one (`blender-scripting`).
