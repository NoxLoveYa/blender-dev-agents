# Hands and feet

Blender 5.3. Topology facts from Topology Guides ("Modeling a Human Hand" and "Modeling a Human Foot", Johnson Martin,
free articles) plus the low-poly rules already in `lowpoly-character`. Thin research area: no transcript read.

## 1. By style

| Style | Hand | Foot |
|---|---|---|
| Low-poly / PSX | mitten plus a separate thumb | small shoe or boot with a flat sole slab (`lowpoly-character/references/style-psx-anime.md`) |
| Chibi / mascot | mitten or 3-finger block, big, soft | rounded blob |
| Stylised, cartoon | 4 fingers or 5 with thick fingers, few loops | boot or bare foot with simple toes |
| Realistic | full anatomy: tendons, thumb pad, knuckles | malleolus bumps, tendons, toes |

Shoes, boots, sneakers and heels, any style: `shoes.md`. Side view, relaxed hand, heels and platforms for low-poly bodies: `lowpoly-character/references/anatomy-depth.md`.

## 2. Realistic hand (Topology Guides method)

1. Reference first. Check your own hand: the loops on the back of the hand extend down across it because the whole
   area deforms, not only at the knuckles.
2. Mark primary loops on the reference (wrist, fingers, knuckles, thumb pad) with Grease Pencil `(unverified)`, then
   build them in geometry. Retopology add-ons can automate the rings (RetopoFlow `(pricing not checked)`).
3. Every finger gets the same number of loops. Keep counts in multiples of 4. 16 loops at the wrist is plenty and
   about matches the arm.
4. Fill the easy areas first. Hard transitions are at the base of the thumb and between the fingers: leave them for
   last so you do not rebuild them.
5. Fix loop transitions: check loop flow (do not link one end of a loop to the wrong point on the other end), use loop
   reduction flows to lower the loop count towards the wrist, and delete and retry when stuck.
6. Deformation areas: add extra geometry at the tops of joints so they stretch in extreme poses. In Edit Mode, inset a
   face group (I) and outset with O, then add a thin loop around the area `(keys from the article)`.
7. Back of the hand: about one loop per tendon plus one loop per space between tendons, fanning out from a small area
   at the wrist (a modelling video, single source).

## 3. Realistic foot

- Bony forms drive topology: the two ankle bumps (medial and posterior malleolus) must have loops around them or they
  collapse when the ankle bends.
- Tendons across the top and bottom move the whole surface of the foot when the toes move.
- Place the main loops (two axes) first, then detail loops for the ankle and toes.
- Reduce the toe loops towards the ankle; aim for 16 or 24 loops at the top of the ankle to join the leg.

## 4. Joining and rigging

- Hand to arm: a wrist ring with the same vertex count as the forearm end; join with Bridge Edge Loops
  (`bpy.ops.mesh.bridge_edge_loops`, verified) rather than welding mismatched rings.
- Finger bones: three per finger, thumb has a metacarpal; chain rolls so curl is one local axis (`blender-rigging`).
- Pose the hand at rest in a relaxed, slightly curled A-pose (Blender Studio uses A-pose for realistic sculpts).
- Stop for owner review on the hand silhouette before UV and weights.

## 5. Checks

- Close the fist and spread the fingers in a test pose: no pinching between fingers, no collapsed knuckles.
- Counts: realistic hand roughly 1500 to 3000 tris per hand for games `(rule of thumb, unsourced)`.
- Scale: adult hand length about 0.18 m `(general anatomy)`.
