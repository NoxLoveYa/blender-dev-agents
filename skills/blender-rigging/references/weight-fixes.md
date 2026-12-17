# Weight fixes after automatic weights

Automatic weights (`weights.md`) are a first pass. Typical defects of a low-poly humanoid and the fix for each. Operators and properties checked headless on 5.3.1; painting itself needs the GUI, so strengths are starting values.

## Set up the test

- Weight Paint Mode with the pose kept: select the armature, then the mesh, and pick Weight Paint in the mode dropdown. Ctrl+Tab in 5.3 is `view3d.object_mode_pie_or_toggle` (a mode pie on a mesh, a Pose Mode toggle on an armature), not the 2.7x "weight paint" key.
- Weight colours: blue 0, green about 0.5, red 1 (`weights.md`). Brush choices (Add Weight, Set Weight, Smooth, Subtract) and Auto Normalize are explained there.
- Armature modifier: **Preserve Volume** (`mod.use_deform_preserve_volume`) stops twisting parts from shrinking in Blender. Engines skin with linear blending: judge a game asset with it off, or the shape you fix will not be the shape you ship `(reasoned from how engines skin, not tested)`.
- Armature Display > Wire (`display_type = 'WIRE'`) and the In Front setting let you see the joint while painting.
- IK targets and pole bones carry no weights (deform off); their different colour in the viewport is normal.

## Defects and fixes

| Symptom | Fix |
|---|---|
| Neck caves in when the arm rises | Add weight on the upper chest for the `chest` bone; Subtract the `upper_arm` weight on the neck and upper back |
| Hair or hat shell stays behind the head | Edit Mode: select the top faces of the head, `object.vertex_group_assign` to `head` at weight 1, `object.vertex_group_remove_from` the `neck` group |
| Jacket hem or hip corner pokes out at the side | Assign the hem faces to `hips` or `spine`, remove the `thigh` influence on those faces |
| Top of the thigh looks pinched | Add weight by hand with a smaller brush radius; a single extra loop helps more than weights |
| Boot bends in the middle of the foot | Give the back of the boot to `foot` and remove it from `shin`; mirror the same edit to the other side |
| Elbow bunches | Add weight on the loops beside the joint so the blend spreads over two loops (`weights.md` joint values) |
| Knee points out | Add weight on the loop above the knee for `shin` and the loop below it for `thigh`, then on the back of the leg |
| Toes bend with the whole foot | New groups `toes.L`, `toes.R` (names exactly the bone names), remove toe vertices from `foot`, assign the loop on the toe joint to both bones at 0.5 |
| IK pole flips the leg | Move the pole bone further out in front of the knee (Edit Mode), not a weight problem |
| A hat that comes off | Own bone and vertex group `hat`, hat vertices removed from `head`; Child Of on the hat bone (`blender-animation/references/props-on-characters.md`), Set Inverse before keying influence |

After a bulk fix: Limit Total 4, Normalize All, Clean (`weights.md`), then test the poses of the Do list in `SKILL.md`.

## Edit-mode assigns do not mirror

Checked with Mirror X and Mirror Vertex Groups both on (`mesh.use_mirror_x`, `mesh.use_mirror_vertex_groups`): `vertex_group_assign` of one vertex to `foot.L` left `foot.R` empty. Paint with X mirror on, or copy a finished group with `object.vertex_group_mirror(mirror_weights=True, flip_group_names=True, all_groups=False)`, or repeat the edit on the other side.

## Revert and compare

- Weights > From Bones (`paint.weight_from_bones`, `type='AUTOMATIC'`) recomputes from the selected bones when a region went wrong. It overwrites that region.
- Compare two poses (arms up, knee 80 degrees, head turn) before and after every fix; change one group at a time.

Teaching source: Sebastian Lague's 2015 to 2017 rigging and weight-painting videos (`SOURCES.md`); the 5.3 key and property names are ours.
