# Contact deformation and spring tuning

Choose a keyed shape for a known contact, a spring for follow-through, or a deforming proxy when the contact can move freely. For a Blender setup see `blender-characters/references/moving-surface.md`. The Godot example in `references/godot-grab.md` uses a hold to trigger compression. The contact constraints below are options for extending it.

## Choose the attachment and the response

| Region | Stable area | Useful motion and failure to watch |
|---|---|---|
| Chest | rib attachment and sternum | let the lower and outer area lag; constrain inward travel against ribs, check arm and garment clearance |
| Seat | sacrum and pelvic attachment | delay the free rear mass; when seated favor flattening against the seat over oscillation through it |
| Outer hip and thigh | pelvic landmarks, femur, knee | shorter lateral travel near bone, soft inner contact, no hard boundary where two masks meet |
| Abdomen | rib margin, pelvic attachment | broad compression and side redistribution; preserve the bend crease when breathing and twisting |
| Cheek | skull and mouth rig | small pad response; test smile, jaw open and blink together |
| Eyelids | eye corners and skull | drive upper and lower rims separately; check thickness at half blink and clearance over the eye |
| Floppy ears | base on the skull | use a short constrained chain for swing, limited twist, separate surface response for pressure |

These are starting choices. The same area can move differently with clothing, support, posture and mass. A rigid support reduces travel and shifts the free area. Drive paired sides from their own parent motion and contact. A shared rhythm can come from the torso; two independent surfaces need not hit their limits on the same frame.

## Tune with a repeatable motion

Start with no inertia and no secondary translation. Confirm the authored pose. Add one quick parent stop and a quiet hold. For a simple underdamped spring, the envelope decays like `exp(-damping * omega * t)`. At `omega=20` and ratio `0.65`, the envelope falls to about 5% in 0.23 s. This estimates decay, not a guaranteed settling time with limits or moving input.

- If it trails too slowly, raise frequency. For excess ringing raise damping toward one. If it constantly hits the boundary, reduce inertia or input noise first. A larger area need not move farther.
- If it jitters while stationary, freeze animation and inspect the raw anchor samples. Check for two writers, frame-rate mismatch, floating-point noise far from the origin or a collider chasing its own simulated output.
- If the patch looks detached, reduce peak weight, broaden its falloff and pin the attachment. If it looks liquid, compare a smaller travel and a firmer, faster secondary region. If contact slides across the skin, decide whether the desired constraint is a world point, a surface point or a free sliding contact.
- To make travel directional, transform into a stable anatomical frame, divide by the three positive allowed radii, clamp to a unit ball and scale back. Use separate inward and outward radii when clearance differs. Remove outward velocity along the ellipsoid normal, proportional to `offset / radii²` in that frame. Keep the constrained result in the solver state.

## From a grab to contact

**Known contact.** Author one shape at maximum safe compression. Make a flat patch under the object and a broad displaced rim where tissue can move. Let the attachment remain still. Test at half influence; a separate intermediate residual helps when a fold rolls. For a band, put bulges along the two free edges. For a seat, spread the load across both contact and support.

**Moving contact.** Approximate the pressing object with a sphere or capsule and the receiving region with a few sample pads. For two spheres, measure signed gap `distance(centers) − r1 − r2`. A capsule uses the closest point on its segment; treat a zero-length segment as a sphere. Use a prior valid normal when centers coincide. With maximum intended compression `D > 0`, start with `u = clamp(-gap/D, 0, 1)` and use `u*u*(3-2*u)` for smooth activation. Use an uncompressed reference pad for a depth-driven shape so the correction does not cancel its own input. Enforce a separate hard limit on the collider's motion or solve residual penetration against the deformed patch.

**Placement.** For a moving fingertip, blend a few neighboring pad correctives by projected location. Normalize location weights across overlapping pads, then apply pressure once. For arbitrary locations use a coarser deformable surface and carry the detailed mesh by fixed triangle coordinates. Choose neighborhoods along the surface so a nearby opposite fold cannot receive the same dent. Give the center inward normal motion and the free rim a wider, weaker outward response. Weight by represented surface area if estimating how much was displaced. A closed consistently wound mesh can be checked by signed volume; for an open patch use fixed boundary caps or compare sections.

**Several contacts.** Separate elastic return, contact constraints, stable attachments and local volume goals. With a proxy solver, predict positions, alternate constraints and collision projections, then update velocity from the corrected positions. Remove inward contact speed, allow tangential sliding and apply friction only while touching. Avoid counting the same pressure twice. Thin moving contacts can tunnel between samples: sweep the motion, substep or limit displacement. If a tight gap cannot fit both surfaces, restrict the input and report that limit. A spring and a single sphere cannot guarantee self-collision.

## Acceptance pass

1. Press off center, slide across a boundary, hold through a turn, release during motion and wait. Check for snap, double squeeze, residual drift and a dent after release.
2. Try a blocked pick from behind, hidden parts, a second pointer, UI crossing, camera zoom, loss of focus and a preset switch. Confirm selection and reset are predictable.
3. Repeat the same timed movement at intended physics rates and varying display rates. Compare peak displacement, maximum penetration, time to recover and stationary jitter. Test a frame hitch, scrub and teleport. The underlying anchor acceleration is sampled, so exact equality between rates is unlikely.
4. Inspect the skin in the delivery shader at the smallest and largest sizes, under a bent joint and against clothing. Check opposite-side motion, silhouette, UV stretch, bounds and cost on target hardware. Record which contacts still rely on approximations.
