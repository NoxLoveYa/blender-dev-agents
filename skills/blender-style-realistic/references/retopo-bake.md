# Retopology, reprojection and baking (realistic character)

Blender 5.3. Method: Blender Studio "Realistic Character Workflow" and "Stylized Character Workflow". Bake numbers
were measured by us in headless 5.3 (script: our test, 0.1 m sphere with a 4 mm bump).

## 1. Retopology goals

- A generic, symmetric, quad-only mesh with even density and few poles. Humans are predictable; a base mesh topology
  is often fine for background characters. Fine detail goes into maps, not into the cage.
- Start symmetric and keep a symmetric copy before you shrinkwrap onto the asymmetric sculpt.
- Loops and proximity loops around landmarks (belt straps, pockets) and real seams. Plan them now: corrective shapes
  are easier to sculpt later.
- Put Empties on the joints and hand over the pivots to rigging. Sagging clothes hide the real pivot.
- Lock and approve the retopology before shapes, rigging and shading. Any change repeats every later step.

Face loop rules (Blender Studio BCON22 retopology talk, https://studio.blender.org/blog/live-retopology-at-bcon22):

- Map the requirements first: edge flow, primary creases, secondary creases, articulation zones, expression bounds and landmarks. Finish the design before choosing topology, and run expression and pose tests before retopo.
- Three-curve principle (credited there to Brian Tindall): at least 3 loops plus 2 proximity loops around each eyebrow, eye and the mouth.
- Primary crease: 1 loop plus 2 proximity loops. Secondary crease: the same with the proximity loops further out; once rigged they can be pinched.
- Keep top and bottom of the face symmetrical.
- Pole or triangle fix: add a loop that ends at the marked pole, or rip a loop in from the other side.
- Whole-body order that worked in one Blender 5 retopo video (chapters only): face, ear, mirror and project,
  deformation test in sculpt mode, eye and mouth bags, head seams, torso, hands, arms, legs, join, accessories.

## 2. Draw the retopo mesh on the sculpt (verified settings)

- Snap: Tool Settings > Snapping on (`tool_settings.use_snap = True`), element Individual > Face Project
  (`tool_settings.snap_elements_individual = {"FACE_PROJECT"}`; base elements `snap_elements_base`).
  `use_snap_backface_culling` avoids snapping to the far side of the head.
- PolyBuild tool or the PolyQuilt add-on (pricing not checked) speed it up.

## 3. Reproject the sculpt onto the retopo mesh

1. Retopo mesh gets a Multiresolution modifier, subdivided to about the level of the original sculpt.
2. Add a Shrinkwrap modifier BELOW Multires, so it acts on the subdivisions, not the base.
3. `wrap_method = "PROJECT"`, `wrap_mode = "ABOVE_SURFACE"`, `use_negative_direction = True`, target = the sculpt.
   Wrong surface hit: lower `project_limit` or nudge retopo vertices. Verified assignable in 5.3.
4. Apply the Shrinkwrap. Refine secondary detail now, tertiary detail on sculpt layers (`character-sculpt.md`).

## 4. The three levels of detail (Blender Studio)

| Level | Holds | Subdivision level | Stored as |
|---|---|---|---|
| 1 | proportions, silhouette | 0 (base) | corrective shape keys |
| 2 | forms, skin sliding, big wrinkles | 3 | displacement map |
| 3 | pores, fine wrinkles | 5 or 6 | bump or normal map |

- Level 1: duplicate the sculpt, apply Multires, then Rebuild Subdivisions or Unsubdivide to get a base with the exact
  proportions. Do not use Decimate: edge data and vertex counts stop matching.
- Bake from a source object (sculpt) to a target object (base level), both at the same subdivision level. Studio
  (2022, Einar) called baking displacement straight from the Multires modifier inaccurate and unstable. The native route
  exists (`scene.render.bake.use_multires = True`, `bake.type` in `NORMALS, DISPLACEMENT, VECTOR_DISPLACEMENT`,
  `bake.displacement_space` in `OBJECT, TANGENT`; enums verified) and ran in 5.3.1, but in our plane test the baked
  displacement did not follow the known height (`blender-uv-texturing/references/baking-cage-multires.md`). Treat it as
  unreliable and re-test on your asset before trusting it.
- Level 3 needs a target with the baked level-2 displacement (Displace modifier) plus 2 more Subdivision levels,
  so source and target match.
- Explode: closed lips, eyelids and bent limbs intersect and ruin AO and displacement. Add a shape key "Baking" that
  moves the touching areas apart with a soft falloff; enable it on source and target while baking.
- Mix shapes in Blender, not in a 2D app, to avoid seam errors: material with one image per baked map and colour
  attributes as masks, then bake the mix. Blender Studio used 16-bit greyscale for displacement.

## 5. Normal bake, selected to active (Cycles, verified)

General bake steps, settings and troubleshooting: `blender-uv-texturing/references/baking.md`; this section keeps the character numbers.

1. Select the high object first, the low object last (active). Low object has UVs and a material.
2. Low material: Image Texture node with a new image set to Non-Color, selected AND active
   (`nodes.active = node`). In 5.3 only the active image node receives the bake: with A active, B selected and C idle,
   only A changed.
3. Bake panel: `bake.use_selected_to_active = True`, `bake.normal_space = "TANGENT"` (default), `bake.margin = 16`
   px (default), `bake.margin_type` `ADJACENT_FACES` (default) or `EXTEND`.
4. `bake.cage_extrusion` and `bake.max_ray_distance` (both default 0 = off). The manual pairs Max Ray Distance with no
   cage and Extrusion with a cage. In our test Extrusion was needed in both modes; Max Ray Distance alone gave a flat
   map, so set Extrusion and use Max Ray Distance only to stop far hits. The table
   below ran with `use_cage` off, so its "extrusion" column is the no-cage ray offset; a re-run showed the same clean
   result with a cage (`blender-uv-texturing/references/baking-cage-multires.md`). Measured on a 0.1 m sphere with a 4 mm bump:

| extrusion | ray distance | result |
|---|---|---|
| 0 | 0 | mean 0.60, holes where the high mesh sits above the low |
| 0.005 | 0 | mean 0.746, near clean |
| 0.02 | 0.04 | mean 0.747, minimum 0.31, clean |

   Start at roughly the bump height x 2 to 5 for extrusion, then raise only if green or black pixels remain. Adding a
   ray distance (0.04) to the 0.02 extrusion changed nothing here; use it to stop hits on the wrong part, not to fix holes. At real scale a head wants 0.02 to 0.05 m (single source: a forum test).
5. `bpy.ops.object.bake(type="NORMAL")` (types: `COMBINED, AO, SHADOW, POSITION, NORMAL, UV, ROUGHNESS, EMIT,
   ENVIRONMENT, DIFFUSE, GLOSSY, TRANSMISSION`). There is no curvature bake type; a Pointiness-to-Emission `EMIT` bake ran in 5.3.1 (`blender-uv-texturing/references/baking-cage-multires.md`).
6. Save the image: `image.save_render` or Image > Save. An unsaved bake is lost on close ("Baking map saved to internal
   image").
7. 5.3: baking quality improved on thin triangles and near margins. Cage object: `bake.use_cage`, `bake.cage_object`.

Cycles must be the render engine; Eevee does not bake these maps.

## Traps

- Baking black or flat: the active image node is not the one you meant, or the image node is not selected.
- Colour space: normal, displacement, roughness maps must be Non-Color.
- Hard edge splits on the cage cause dark seams: use a smooth cage.
- Hair, eyes, teeth stay out of the high-to-low bake; they are shaded, not baked.
