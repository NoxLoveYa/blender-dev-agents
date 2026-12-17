# Creatures and quadrupeds

Blender 5.3. Thin research area: no creature-specific transcript or course was read. The Skin modifier and remesh
facts were verified headless in 5.3.1; the topology rules below are general practice and two forum and course
mentions, marked as such. Treat this file as a checklist, not a method.

## 1. Plan

1. Reference: real animal skeleton and gait videos for the species or the nearest animal; the shoulder blade (scapula)
   and pelvis positions matter more than the visible legs. Cat-like animals carry the shoulder well above the visible
   leg (forum answer, single source).
2. Decide the style (realistic, stylised, low-poly) and read the style rule in `proportions.md`.
3. Silhouette blockout with the Skin modifier or primitives (`blockout-base-mesh.md`), fixed height and length contract.
4. Pose test: A-pose equivalent for animals is a standing pose with legs straight down and slightly apart.

## 2. Blockout tools (verified)

- Skin modifier: vertex-and-edge skeleton, radius per vertex, then Subsurf. Good for tails, tentacles, necks, limbs.
  `object.skin_armature_create` makes bones from it.
- Voxel remesh joins separate blobs into one mesh before sculpting. Default `Mesh.remesh_voxel_size` is 0.1 m: set it
  for the creature's scale.
- Mirror modifier for the left and right halves; clip on the centre plane.

## 3. Topology notes (general practice, unsourced)

- Loops circle each leg and flow up into the torso along the muscles; ensure loop count at shoulder and hip is enough
  for both bend axes (at least 3 rings across the joint).
- Digitigrade legs (cats, dogs): the visible "knee" is the ankle (hock); put the bend loop there and keep the real
  knee near the belly line.
- The spine and neck need ring loops with even spacing for bending; tails and tentacles as even rings.
- Face: muzzle rings around the mouth, eye rings, brow loop; a long muzzle needs more rings along its length for
  jaw opening. Check with `head-face.md`.
- Wings, fins and crests: separate thin meshes parented to a bone chain, deformed by their own bones.
- Low-poly: fewer loops, big flat facets; follow `lowpoly-character` rules 3 to 6.

## 4. Rig and animation hand-off

- Bone chains per leg with IK; spine as FK or spline IK; tail as a chain with a spline or follow-through.
- Weights: limit to 4 per vertex for engines (`vertex_group_limit_total(limit=4)`).
- Walk, trot and gallop have different foot-fall orders: reference footage before keys (`blender-animation`).
- Shape keys for the face as in `eyes-mouth.md`.

## 5. Checks

- Silhouette reads at game distance; the species is recognisable in black.
- Joint rotation test: legs through a full stride; no collapse at shoulder or hip.
- Triangle target ranges from the style (`blender-style-lexicon`).
- Owner review stops after blockout and before rig.

## Gaps

Quadruped retopology depth, anatomy atlases, fur and feather systems, wing rigs and creature-specific base meshes were
not researched. Ask the owner for a reference and mark the first result as a test.
