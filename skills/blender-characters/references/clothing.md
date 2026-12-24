# Clothing (any style)

Blender 5.3. Property names and defaults verified headless in 5.3.1; method notes from Blender Studio (Project Heist
realistic workflow, via research). Marvelous Designer or CLO round trips were not researched `(unverified)`.

## 1. Choose the method

| Method | Use when | Cost |
|---|---|---|
| Clothes as body surface (painted or extruded onto the body mesh) | low-poly, PSX, chibi | cheapest; see `lowpoly-character/references/body-clothes-props.md` |
| Modelled shell (separate mesh, hand-built) | stylised and anime games, hard clothes (armour, coats) | medium; best control |
| Solidify or Shrinkwrap shell | tight clothes: shirts, leggings, gloves, boots | cheap, fast, fits any body variant; a boot made from the foot comes out short and fat: check it with `shoes.md` |
| Cloth simulation (drape, then freeze) | loose, flowing fabric; capes; realistic stills | slow, needs tuning, folds can look fake |
| Sculpted clothes plus corrective shapes | film-quality realistic animation | high effort, art-directable |

Blender Studio chose to sculpt rather than simulate: simulation either contributes to realism or draws attention as
fake, and is slow to get right. They sculpted a detailed base shape plus corrective shape keys triggered by bone
rotation. A-pose folds stay few in high-deformation areas; elbows and knees (single-axis joints) can carry specific
wrinkles; other areas stay flat and get folds from movement. Folds follow reference they shot in-house.

## 2. Fitted shell (Shrinkwrap plus Solidify)

1. Duplicate the body surface that the garment covers, separate it, delete the rest.
2. Shrinkwrap modifier (`SHRINKWRAP`): `wrap_method = "NEAREST_SURFACEPOINT"` (or `PROJECT`), `wrap_mode =
   "OUTSIDE_SURFACE"` or `"ABOVE_SURFACE"` (all values verified), `offset` = clearance in metres.
3. Solidify modifier (`SOLIDIFY`): `thickness` (default 0.01 m), `offset` (default -1, inward), `use_rim = True`,
   `use_even_offset` for smoother thickness, `thickness_vertex_group` for thin spots. Offset 1 grows outward.
4. Apply both once the fit is good, then sculpt or model the hem, folds and collars by hand.
5. Games: clearance of 3 to 10 mm over the skin avoids z-fighting with the body (our starting range, unsourced).

## 3. Cloth simulation

Blender's Cloth modifier (`CLOTH`), defaults verified: `quality` 5, `mass` 0.3, `bending_model` ANGULAR, `air_damping`
1.0, collision `distance_min` 0.015 m, `use_self_collision` off.

1. Body in A-pose with a Collision modifier (`COLLISION`); garment slightly bigger, with enough subdivision (a 20 x 20
   grid drapes; a 4 x 4 grid does not).
2. Pin the shoulders or waist with a vertex group: `cloth.settings.vertex_group_mass` (pin stiffness `pin_stiffness`).
3. Stiffness: `tension_stiffness`, `compression_stiffness`, `shear_stiffness`, `bending_stiffness`; raise for denim and
   leather, lower for silk.
4. Collision: `collision_settings.use_collision`, `distance_min` slightly above the clearance, `use_self_collision`
   for folds touching themselves, `collision_quality`.
5. Run frames 1 to N (`scene.frame_set(f)`) or bake: `bpy.ops.ptcache.bake_all()` (operator exists). A 24 x 24 grid
   draped for 40 frames in a test.
6. Freeze the result: `bpy.ops.object.modifier_apply(modifier="Cloth")` (works in 5.3, mesh keeps the draped shape).
   Keep the simulated frame for the A-pose or T-pose rest shape; then weight it (section 5).
7. Retopology: simulated meshes are noisy and dense; retopologise or Decimate before rigging (`blender-modeling`).

## 4. Extra pieces (pockets, straps, buttons)

- Surface Deform modifier (`SURFACE_DEFORM`, properties `target, falloff, strength, use_sparse_bind`; bind before
  posing) makes accessories follow the main garment. Blender Studio used it for pockets and straps.
- Put loops and proximity loops in the base garment where extra objects are attached (the "landmark" loops of
  `blender-style-realistic/references/retopo-bake.md`).

## 5. Weights and rigging

- Copy weights from the body to the shell with a Data Transfer modifier (`DATA_TRANSFER`): `use_vert_data = True`,
  `data_types_verts = {"VGROUP_WEIGHTS"}`, `vert_mapping` in `TOPOLOGY, NEAREST, EDGE_NEAREST, EDGEINTERP_NEAREST,
  POLY_NEAREST, POLYINTERP_NEAREST, POLYINTERP_VNORPROJ`. The set-up properties assign without error in 5.3; the
  weight quality result was not measured. Bone-based weights also work with `bpy.ops.paint.weight_from_bones`.
- Smooth the result: `bpy.ops.object.vertex_group_smooth`, clean: `vertex_group_clean`, limit to 4:
  `vertex_group_limit_total(limit=4)` then `vertex_group_normalize_all` for game rigs.
- Corrective shapes: Corrective Smooth modifier (`CORRECTIVE_SMOOTH`, `factor`, `iterations`, `rest_source`) cleans
  joint folds cheaply. Shape keys are positions, not rotations: lock the default shape before sculpting rotated shapes.
- Hide the body under clothes with a Mask modifier (`MASK`, `mode` `VERTEX_GROUP` or `ARMATURE`) driven by the garment's
  vertex group; the low-poly route is in `lowpoly-character/references/modular-parts.md`.

## 6. Layering for games

Gear that is swapped at run time (clothes cut from the body, armour, shape keys that hide the body under it): `gear-swap.md`.

- Order inner to outer: body, underlayer, shirt, jacket. Each outer layer is offset by the clearance above.
- Share one skeleton and one UV space per slot; one material per slot; vendor outfit ranges in
  `blender-style-realistic/references/budgets.md` (35k to 75k per outfit, 4 to 7 draw calls).
- Never export a simulation; export the frozen mesh with weights.

## Traps

- Cloth simulated on a posed body, then weights copied to a rest mesh: the garment explodes at the first pose.
- Quality 5 and tiny cloth distance on a high-poly body: very slow; test on a low-poly stand-in first.
- Solidify thickness in a 0.01 m world is 1 cm; for a thin shirt use 0.002 m.
