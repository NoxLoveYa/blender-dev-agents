# Build the surface around the movement

Use the approved design and the intended camera. A cheap first test is a low-resolution cage with a subdivision preview, rough weights and the hardest bend. Check the scale, mirror axis, rest pose and units before binding. Changing transforms on an existing rig can invalidate rest matrices, simulation lengths and sockets.

## Spend loops where the shape changes

Block the rib cage, pelvis, limbs and soft masses separately until their profiles work. Use Grab or Elastic Deform for the main curves, Clay Strips to establish a plane, Scrape/Flatten to break a uniform sphere. Keep a high-resolution source for baking. Save remeshing, Dyntopo and destructive decimation for a sculpt copy before final vertex correspondence.

Use face sets, masking and front-face filtering for close surfaces. Hide the opposite layer when necessary. During retopology check a cross-section: Shrinkwrap can snap a lip to its opposite or a sleeve to the torso. Isolate the target or restrict the modifier to a group. Space the loops for the middle of a bend. Put poles on quieter planes and inspect the actual export diagonals.

- **Shoulder:** run a fan from chest into upper arm, with a separate rear fold and a small underarm floor between them. Space the loops over the turn into the ribs. A tight ring next to a long empty span can make a shelf. Test arms down, forward, overhead and across the torso.
- **Hips:** send some loops from the flank down the outer thigh and others around the back into the hamstrings. Give the front hip a bending strip and the back enough length to open in flexion. Check legs together, apart and seated before committing the seam.
- **Mouth and eyelids:** give each moving edge its own support row, rounded rim and return. Keep facing strips separate behind the overlap. A mirror weld across them prevents separation. Check half-open sections, closed-state flicker and backface culling. Keep an eye on the corners as a smile meets a blink.
- **Small relief:** where the silhouette changes, inset a patch and turn its edges gradually into the surrounding surface. Avoid a high-valence star on the brightest point. Check a grazing angle under subdivision and inspect a texture grid at each size.

The two stylised Blender Studio base bodies have identical ordered polygon indices and 43,728 edges each. The 256 triangles in each are concentrated in the top tenth by local height, measured at face centres. The realistic example's `GEO-body` has 30,134 edges, two UV layers and no triangular polygons. These are source meshes. When reusing connectivity, check where the new landmarks fall, joint centres, stretch and UV density. Counts alone cannot identify corresponding vertices or predict the final triangulation.

## Remove a ridge without shrinking the whole part

First slide the rings to distribute the turn. A uniform average of neighbours overweights dense rings and can shrink peaks. For procedural fitting, weight samples by represented surface area and exclude opposing or disconnected sheets. Fit a local quadratic height over a tangent plane, skip poorly conditioned patches and move only a capped fraction along the normal. Fade to zero at locked boundaries. Remeasure peak height, width and slope. If the ridge occurs only in a particular mix, see `blender-rigging/references/mixed-keys.md`.

## Weight a local handle and fit a garment

Check bone-only deformation first. In Weight Paint, isolate the region, normalise deform influences, inspect both sides and look for stray weights. Compare Armature with Preserve Volume on and off: dual-quaternion skinning can help twists and change bulging. Check the shipped linear skinning separately.

Parent a deforming leaf to a stable animated bone and orient its axes for compression. Transfer a fraction of that parent's influence: with parent weight 0.7 and mask 0.4, leave 0.42 on the parent and put 0.28 on the handle. Other weights stay unchanged. Feather the patch and pin the attachment, adjacent landmarks and opposite sheet. Check neutral equality and maximum travel, including after influence pruning and renormalisation.

Try a cheek under the head with the mouth corner free for expression, or a thigh patch under the femur with the knee pinned. Test one side at a time: mirroring bone roll can reverse an axis. For runtime motion see `blender-simulation/references/godot-grab.md`.

For a fitted garment, transfer weights from the correct body panel. Inspect straps, underarms and the inside legs. Transfer size deltas with corresponding vertices or fixed triangle IDs plus barycentric coordinates and offset. A fresh nearest-point search every pose can jump across a fold. Preserve seams, hems, ease and intentional bridges. Add a garment corrective where cloth slides or stretches differently. Keep skin available for removable clothing.

## Blender contact options

For a known contact, animate a corrective. Flatten the pad, lift its free edge and leave its root still. Key onset, peak, release and recovery separately. A slow hold should settle. For changing contact, drive a coarse proxy bound in the neutral state:

- **Surface Deform** on the detailed surface follows a nearby animated sheet. Use convex target faces without duplicate vertices, collinear edges or edges shared by more than two faces. Bind matching regions separately where sheets approach.
- **Mesh Deform** follows an enclosing closed cage. Check containment and bind cost; consider Dynamic for other changing deformations. Verify the bind on a duplicate.
- **Soft Body** on the proxy: feed animation upstream, enable Goal and map a vertex group from a firm root to a yielding centre. Check Goal Min/Max and stiffness separately from edge springs. Add damping, collision objects and a margin appropriate to scene scale. Start with one moving collider. Inspect bounce, sliding, penetrations and volume loss before raising solver quality. Invalidate and rebake caches after a timing or shape change.

Apply skeletal motion once. If the proxy carries the whole pose, a second full armature downstream can double it. Test with dynamics disabled. Corrective Smooth after Armature can reduce creasing. Mask it, compare Length Weight on uneven spacing, and use Bind Coordinates when upstream topology requires it. Verify the bind pose and inspect volume loss. Rebind after topology changes. Live cages and simulation caches need baking or an engine equivalent.
