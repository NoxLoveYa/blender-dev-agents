# Hair: pick the approach by style

Blender 5.3. Geometry-node and curve facts verified in headless 5.3.1; method steps for anime hair are from two
tutorial outlines (Techno V, blendera); low-poly rules are from `lowpoly-character`.

## 1. Choose

| Style | Approach | Usual range | Detail file |
|---|---|---|---|
| Low-poly / PSX | usually thick rounded clumps over an inner mass; cards, caps or blocks when the design has them | 200 to 600 tris | `lowpoly-character/references/head-face-hair.md` |
| PS2-era | alpha-card strips, 256 px face | game range | `blender-style-retro` |
| Anime / cel | modelled clump shells (path or subsurf-cube extrusions) or curve clumps, flat shading, shine mask | shell range | below and `blender-style-toon/references/anime-hair-eyes.md` |
| Stylised, cartoon | sculpted or modelled shapes with a painted gradient; few big locks | style range | below |
| Realistic game | alpha hair cards on a skull cap, sometimes strands in cinematic cuts | engine range | below |
| Realistic film | Hair Curves (strands) with the Principled Hair BSDF | strand count per shot | `blender-style-realistic/references/hair-curves.md` |

Clay tests for any clump hair (whorl, valleys, layers, fringe side view): `lowpoly-character/references/head-face-hair.md`; lock builder:
`blender-character-pipeline/scripts/hair_locks.py`.

## 2. Anime clump shells (tutorial outline)

1. Curve (Add > Curve > Path), scale, move up in front and side views; Edit Mode, extrude (E) down to follow the skull;
   Mirror modifier with the body as the mirror object.
2. Bangs and buns: a Cube with Subdivision Surface level 2, Shade Smooth, X-ray (Alt+Z), delete half, mirror with clipping
   (the video used a Round Cube primitive: not in core 5.3, only in the Extra Mesh Objects extension; Cube plus
   Subdivision does the same).
3. Shift+N recalculates normals if faces look wrong `(standard keymap, unverified)`.
4. Layer the clumps over an inner mass so it reads as a volume from every angle (`lowpoly-character` rule 5).
5. Shine mask and shading: `blender-style-toon/references/anime-hair-eyes.md`.

Curve-clump alternative: Add > Curves > Empty Hair, sculpt, drop Clump Hair Curves; untick `Existing Guide Map` if the clump
settings wreck the hair, tune the guide mask. Convert to mesh when the engine needs triangles (section 4).

## 3. Hair cards (realistic games, PS2)

- A card is a flat strip with an alpha texture of several strands. Layers: a skull cap (opaque), then rows of cards from
  the nape up; vary length and rotation; avoid visible repetition.
- Build the strip: `GeometryNodeCurveToMesh` with a `GeometryNodeCurvePrimitiveLine` profile (verified node names, inputs
  `Curve, Profile Curve, Scale, Fill Caps, Miter Scale...`), or by hand: plane, subdivide along the length, bend with the
  Simple Deform or a lattice.
- UVs: straight strip along U, the strand texture along V; one UDIM or atlas for all cards.
- Alpha in Blender: `material.surface_render_method` in `DITHERED` (default, no sorting problems), `BLENDED` (sorted
  blend); `alpha_threshold`; export to glTF with alpha clip or blend per engine (`blender-export`).
- Hair baked from strands: groom Hair Curves in Blender, render or bake the strand layers into an atlas, then place
  cards `(workflow unverified, not researched)`.

## 4. Curves to mesh (the 5.0 trap)

Converting hair to a mesh uses the curve `resolution` attribute: a missing attribute evaluates 12 points per segment.
Tested: 2 curves with 6 points gave 122 vertices; after a `Set Spline Resolution` node (Resolution 2) they gave 22.
Set the resolution first (`blender-style-realistic/references/hair-curves.md`), then
`bpy.ops.object.convert(target="MESH")`, then give the mesh thickness with Curve to Mesh and a profile.

## 5. Placement rules (all styles)

- The hair is a separate object with its own material slot so it can be swapped (`lowpoly-character/references/modular-parts.md`).
- Mirror around the body object, not the hair's own origin.
- Hair width inflates head and shoulder measurements: measure the skull without it (`proportions.md`).
- Hats and hair fight: keep a tuck shape key or a second hair set for hat-on (`blender-character-pipeline/references/props-keys-checks.md`).
- Check from front, side, 3/4, back and top; a sheet from the side is the classic failure.

## 6. Checks

- Triangle count per object and material (`blender-scripting`).
- Check that hair does not cross the scalp or neck, and that no skull shows from behind unless the haircut has it.
- Realistic: strand count, density and radius set for the shot distance; a straight-hair look at resolution 1 to 2.
