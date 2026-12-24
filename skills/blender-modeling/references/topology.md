# Topology: quads, poles, edge flow, density

Topology = how vertices connect. It decides how the mesh shades, subdivides, deforms and unwraps. Numbers marked (practice) are common conventions, not measured; numbers marked (verified) were read in Blender 5.3.1.

## Rules

1. **Quads where the mesh deforms or subdivides.** Triangles are fine on flat, static, low-poly faces; ngons only on flat static faces (a cap, a panel) and never under Subdivision Surface.
2. **Edge flow follows the form and the motion.** Loops circle eyes, mouth, joints; they run along limbs and across muscle bulges. "Edge flow defines topology islands" (single source, retopology video).
3. **Poles** (vertices with a valence other than 4): a 3-pole (3 edges) and a 5-pole (5 edges) are normal; they turn a quad grid. Put them where the surface is flat or hidden and where nothing bends: not on joints, lips, eyelids. Never put a pole on a silhouette edge.
4. **Density follows detail, not size**: keep faces similar in size across one object so texel density stays uniform; add loops only where curvature or deformation needs them.
5. **Support loops** hold a sharp edge under Subdivision Surface: one loop close to the edge, 0.1 to 0.2 of the quad width away (practice). The closer, the sharper. Alternatives: edge crease (`Shift+E`), or bevel the edge once with Limit Angle.
6. **Check from the silhouette first.** Silhouette needs vertices; interior detail goes in textures for low-poly.
7. Stay at the lowest density that keeps the silhouette at the intended camera distance.

## Deformation loops (practice)

| Joint or area | Loops |
|---|---|
| Elbow, knee | 2 to 3 loops across the bend, extra loop on the outside point; edges run around the limb |
| Shoulder, hip | loops radiate; a 5-pole at the shoulder joint is accepted; keep the pole off the bend axis |
| Mouth, eyes | concentric rings (2 to 3) around the opening for stretch and blink |
| Neck, waist, wrist, ankle | 2 loops each as a hinge |
| Fingers | 2 loops at each knuckle (3 for a hero hand) |
| Low-poly characters | 1 loop per joint can work; 2 rings per elbow and knee hold the shape better (`blender-characters/references/lowpoly-build.md`) |

Quad grids deform with linear blend skinning, which collapses volume at 90 degrees: more loops cannot cure it; corrective shape keys do (`blender-rigging`).

## Subdivision Surface rules

- Viewport level 1 to 2, render level 2 to 3. 6 quads gave 96 at level 2 (x16, verified); each level multiplies faces by 4.
- Modelling for subdivision: all quads, even grid, no thin slivers, no ngons, few poles, and all poles away from sharp creases.
- Triangles under Subdivision Surface pinch; if unavoidable, make them flat and put a loop on each side.
- Sharpness choices (pick one per object): support loops, edge crease (attribute `crease_edge`, verified: all edges at 1.0 turned the rounded cube at 0.84 to the full 1.0 box), or bevel before subdividing.
- Creases need `use_creases` on the modifier (default on).
- Never apply Subdivision Surface on a game mesh to "make it smooth": use smooth shading and normals instead (`shading-and-normals.md`).

## Triangle and density ranges (community defaults, recommendations, verify per project)

| Asset | Tris |
|---|---|
| Small prop (bottle, mug, chair) | 100 to 1,000 |
| Medium prop (sofa, statue) | 1,000 to 5,000 |
| Architecture, large objects | 5,000 to 50,000 |
| Foliage (bush, tree) | 300 to 3,000 |
| PS1 character | about 300 to 1,500 |
| PS2 character | about 2,000 to 5,000 (`blender-retro-render/references/ps2.md`) |

Source: VLGE asset guide and low-poly style notes (weak, vendor and forum figures); curved surfaces need about double the count of square designs. Plan the whole scene (about 100,000 viewed tris per frame as a PC target) and draw calls matter more than tris. Props: `blender-props/references/budgets-lods.md`. Check tris with `mesh-checks.md`.

## Finding and fixing problems

| Problem | Find | Fix |
|---|---|---|
| Stray poles | Select > Select All by Trait > Poles by Count (`mesh.select_by_pole_count`, default `pole_count` 4, `type` NOTEQUAL to see all non-4) | move the pole with a slide, dissolve an edge (`Ctrl+X`), or add a loop to push it away |
| Triangles and ngons | Select > Select All by Trait > Faces by Sides (`mesh.select_face_by_sides`, `number` 4, `type` GREATER for ngons, LESS for tris) | Tris to Quads (`Alt+J`, Topology Influence on); Grid Fill (`mesh.fill_grid`); or Poke then Dissolve |
| Uneven density | Select Similar > Face > Area (`Shift+G`), or compare face areas in a script (`mesh-checks.md`) | Space Edge Loops Evenly (5.2) / Relax Edge Loops (5.3), Mesh > Transform |
| Triangle where a quad grid turns | Select Similar > Face > Sides | Knife an edge across to make a quad, or move the triangle onto a flat region |
| Non-planar quads | Mesh > Clean Up > Make Planar Faces (`mesh.face_make_planar`, `factor`, `repeat`) | needed for flat shading to look flat |

## Tools that help build clean topology

Loop cut (`Ctrl+R`), Offset Edge Slide, Bridge Edge Loops, Poly Build, Grid Fill, Shrinkwrap with Project for retopo, Loop Tools (native: To Circle, Space, Flatten since 5.2; Relax, Curve, Fit To Annotation since 5.3), Symmetrize. See `edit-tools.md`, `retopology.md`.

## Traps

- Subdividing a cube-with-loops and wondering why corners are round: add a support loop or crease.
- A 5-pole at the corner of the mouth: lips bunch when smiling; move it to the cheek.
- Chasing "all quads" on a hard-surface prop that will be triangulated anyway: tris on flat faces are fine; spend time on shading and silhouette.
- Quads that are twisted (non-planar) shade with a visible crease: fix planarity before normals work.
