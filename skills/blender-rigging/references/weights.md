# Weights

Verified headless on 5.3.1 unless marked. The 5.3 paint defaults come from the 5.3 release notes and a headless check of the tool settings.

## Bind

| Method | Call | Result |
|---|---|---|
| Automatic weights | Ctrl+P > With Automatic Weights; `bpy.ops.object.parent_set(type='ARMATURE_AUTO')` (mesh selected, armature active) | Groups only for deform bones, heat-map weights, Armature modifier added |
| Empty groups | `type='ARMATURE_NAME'` | One empty group per deform bone, you paint |
| Envelope | `type='ARMATURE_ENVELOPE'` | Weights from bone envelopes (`envelope_distance`) |
| Plain | `type='ARMATURE'` | Modifier only, no groups |

Automatic weights fail ("Bone Heat Weighting: failed to find solution") on non-manifold, self-intersecting or very non-uniform meshes. Fix the mesh (Merge by Distance, remove interior faces) or use `ARMATURE_NAME` and paint. Run Normalize All afterwards: a test cylinder came out with weights not summing to 1.

Rigid parts (hats, bolts, armour plates) need no weights: parent them to the bone (Ctrl+P > Bone) or give the whole object one group at weight 1.

## Clean-up operators (Weights menu in Weight Paint Mode, or Object Data > Vertex Groups > specials)

All take `group_select_mode`; `'ALL'` is the value that always exists (verified). The bone-based choices (deform bones only, selected bones) appear only when an armature is bound `(names unverified, read them from the operator error text)`.

| Step | Call | Value |
|---|---|---|
| Limit Total | `bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)` | 4: engine limit for every engine here |
| Normalize All | `bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)` | after every edit |
| Clean | `bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=0.01, keep_single=True)` | drops weights below 0.01, keeps one per vertex |
| Smooth | `bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=1, expand=0.0)` | soften jagged blends |
| Mirror | `bpy.ops.object.vertex_group_mirror(mirror_weights=True, flip_group_names=True, all_groups=True, use_topology=False)` | `.L` to `.R` |
| Quantize / Levels / Invert | `vertex_group_quantize(steps)`, `vertex_group_levels(offset, gain)`, `vertex_group_invert` | rarely |
| Lock | `vertex_group_lock(action, mask)` | protect finished groups |

Order: Limit Total first (drops the smallest), then Normalize All, then Clean, then Normalize All again.

## Paint (select the armature, then the mesh, and pick Weight Paint in the mode dropdown; Ctrl+Tab opens the mode pie)

5.3 defaults (checked in 5.3.1): the active brush is **Add Weight** (blend `ADD`, weight 1.0); the old "Paint" brush is renamed **Set Weight**. `scene.tool_settings.use_auto_normalize` and `use_multipaint` are on; `mesh.use_mirror_vertex_groups` is on. Old tutorials say these are off: skip the "turn on Auto Normalize" step, but still run Normalize All after bulk edits.

- Pick the group by clicking a bone in the Outliner or Ctrl+click a bone with the rig in Pose Mode (bone selection mode); the vertex group panel shows the active group.
- Weight 1.0 = red, 0 = blue. Draw with **Set Weight** for exact values and **Smooth** for blends. Brush choice is in the tool header / brush asset picker.
- Gradient tool (`bpy.ops.paint.weight_gradient`) fades along a line; Weights > From Bones (`paint.weight_from_bones`, `type` `AUTOMATIC` or `ENVELOPES`) recomputes.
- Automasking is new to Weight Paint in 5.3 (release notes): restrict paint to connected faces or a face set.
- The Overlays popover in Weight Paint Mode has a Zero Weights option that marks unweighted vertices `(path unverified)`.
- Test while painting: in Pose Mode rotate the joint, then switch to Weight Paint with the pose kept.

## Transfer and mirror

- Copy weights between meshes: Data Transfer modifier or `bpy.ops.object.data_transfer` (vertex data > Vertex Groups; `vert_mapping` is one of `TOPOLOGY NEAREST EDGE_NEAREST EDGEINTERP_NEAREST POLY_NEAREST POLYINTERP_NEAREST POLYINTERP_VNORPROJ`), then Limit Total and Normalize. Use it to weight clothes from the body (`POLYINTERP_NEAREST` first).
- Mirror: painting symmetry uses the mesh flags `use_mirror_x` and `use_mirror_topology`, and `use_mirror_vertex_groups` (on by default in 5.3.1) mirrors to the opposite `.L` / `.R` group; for finished groups use `vertex_group_mirror`.
- Keep vertex group names equal to deform bone names, or the rig will not deform them.

## Measure

```python
bad = [v.index for v in mesh.data.vertices if len([g for g in v.groups if g.weight > 1e-4]) > 4]
unweighted = [v.index for v in mesh.data.vertices if not any(g.weight > 1e-4 for g in v.groups)]
```

`game-rig-checklist.md` has the full `check_rig` including sum-to-one.

## Joint rules of thumb (low-poly)

- Starting values (our rule of thumb, tune by test pose): elbow and knee with two edge loops over the joint, weights 0.75 / 0.25 on the first loop and 0.25 / 0.75 on the second; a single loop at 0.5 collapses (candy-wrapper). Shoulders need the collar bone as a third influence.
- Face and hair: head bone at 1.0; neck blends `neck` to `head` over one ring.
- Fix a pinched joint with extra loops or a corrective shape key (`shape-keys-drivers.md`), not with a fifth influence.
