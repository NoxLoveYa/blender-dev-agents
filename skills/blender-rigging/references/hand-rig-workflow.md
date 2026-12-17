# Hand-built humanoid rig, step by step

Order of work for a rig built bone by bone (the route `rig-routes.md` calls "hand rig"). Operators, menu entries and the numbers below were checked headless on 5.3.1; hotkeys are the 5.3 default keymap. Older videos (2.7x era) use Ctrl+N for roll, "Remove Doubles" and an Armature menu "Flip Names": the 5.3 names are below.

## 1. Prepare

1. Mesh at a real size (about 1.7 to 2 m for a human, or the game's height), feet on Z = 0. Ctrl+A > All Transforms: the rig is built in the mesh's space.
2. Shift+C centres the 3D cursor and frames all; new bones appear at the cursor.
3. Shift+A > Armature > Single Bone. Object Properties > Viewport Display > In Front (`ob.show_in_front`) so bones show through the mesh; Armature display `OCTAHEDRAL` shows the roll.

## 2. Bones

1. Spine: Edit Mode, E extrudes from the tail; E then Z keeps the chain on the centre line. Chain: `hips` > `spine` > `chest` > `neck` > `head`.
2. Arms: Shift+D a spine or neck bone, move its head to the shoulder, extrude `upper_arm`, `forearm`, `hand`, then fingers (two bones each; the thumb is a separate bone). Legs: Shift+D a hips bone, extrude `thigh`, `shin`, `foot`, `toes`.
3. Parent in Edit Mode: Ctrl+P > **Connected** for bones that touch their parent (spine chain, forearm), **Keep Offset** for bones that start beside it (shoulder, thigh). Alt+P clears a wrong parent.
4. Name the left side `.L` now (`upper_arm.L`, `thigh.L`): mirroring and flipped paste read the suffix.
5. Armature > Bone Roll > Recalculate (Shift+N, `armature.calculate_roll`) with Global +Z (`GLOBAL_POS_Z`) on all bones so left and right agree. Do it in Edit Mode; before mirroring, and again if flipped paste misbehaves.
6. Test in Pose Mode: rotate hips, spine and head; limbs must follow, nothing may stay behind.

## 3. IK leg and foot roll

Controls are deform-off bones, children of `root`; IK recipe and pole angle: `constraints-ik.md`. Layout used in the test (character faces +Y, bones lie along +Y, roll 0, so local X = world X; the same layout mirrored to face -Y, Blender's front view, bones along -Y, roll 0, local X = world -X, was checked too):

| Bone | Head at | Parent | Role |
|---|---|---|---|
| `ik_foot.L` | heel on the ground | `root` | moves the whole foot; heel pivot |
| `roll_toe.L` | tip of the toes | `ik_foot.L` | pivot for lifting the heel on the toe tip |
| `roll_ball.L` | ball of the foot | `roll_toe.L` | pivot for lifting the heel with the toes down |
| `ik_ankle.L` | ankle | `roll_ball.L` | IK target of `shin.L` (`chain_count` 2) |
| `pole_knee.L` | in front of the knee | `root` | pole; deform off |

`foot.L` gets Copy Rotation from `ik_ankle.L` (World to World) so the foot follows the roll; `toes.L` can copy rotation from a toe control or from `roll_ball.L`. Rotation mode must be Euler (`rotation_mode = 'XYZ'`) on the pivots, or `rotation_euler` is ignored.

Measured on the layout above (ankle at z 0.10 at rest):

| Pivot rotated | Ankle target z | Meaning |
|---|---|---|
| `roll_ball.L` X -30 deg | 0.177 | heel lifts, ball stays on the ground |
| `roll_toe.L` X -30 deg | 0.227 | heel lifts higher, pivot on the toe tip |
| `ik_foot.L` X -20 deg | 0.067, toe tip z -0.123 | toes sink: use **+X** on the heel pivot to lift the toes |

Rule: on bones lying along Y, negative X lifts the heel, positive X lifts the toes. The same sign held for a -Y-facing rig with roll 0 or Recalculate Roll Global +Z; it flips only if the roll differs by 180 degrees. Test once and write it on the control's custom shape or name. In the game rig, bake the result onto `foot.L` and `toes.L`; engines never see the roll bones.

An IK constraint has `use_tail` on by default (the bone's tail is the end of the chain); older videos switch it off for a one-bone toe chain `(not needed with Copy Rotation, not tested)`.

## 4. Root bone

`root`: Edit Mode, head on the ground at the origin, tail 0.2 m along +Y, deform off. Parent the hips, both IK feet and both poles to it. Moving `root` moves everything; the game exporter keeps it at 0, 0, 0 (`game-rig-checklist.md`). Overlays > Relationship Lines (`overlay.show_relationship_lines`) hides the parent lines when they clutter the view.

## 5. Mirror

- **Symmetrize** (preferred): select all bones in Edit Mode, Armature > Symmetrize (`armature.symmetrize`; `direction` is `NEGATIVE_X` or `POSITIVE_X`). Checked with `NEGATIVE_X` on a rig with the `.L` bones at +X: the `.R` copies appeared at -X, parents and roll followed, `thigh.R` head at x -0.1. If the copies land on the wrong side, use the other direction.
- Manual: select the left bones, Shift+D, Esc (cancel the move), pivot = 3D Cursor (the period key opens the Pivot Point pie), S X -1, Enter, then Armature > Names > Flip Names (`armature.flip_names`, renames the selected bones; Pose Mode has `pose.flip_names`).
- Flipped pose paste: Pose Mode, select the bones, Ctrl+C, select the opposite ones, Shift+Ctrl+V (`pose.paste(flipped=True)`). Checked: `thigh.L` rotation (30, 10, 5) deg pasted onto `thigh.R` as (30, -10, -5). Wrong results mean the names or rolls differ between the sides. In the Dope Sheet the same keys paste flipped with `action.paste(flipped=True)`; keep the mouse over the editor you mean.

## 6. Bind and finish

- Ctrl+P > With Automatic Weights (mesh, then armature), or With Empty Groups and paint (`weights.md`). Automatic weights are a start: fix with `weight-fixes.md`.
- New toe or helper bones need a vertex group named exactly like the bone before they deform anything.
- Hide the control bones you do not animate; bone collections: `armature-basics.md`.
- Unity Humanoid (single source, 2016 video): foot parented and connected to the shin, Inherit Rotation off on the foot (`bone.use_inherit_rotation = False`). Skip it for other engines.
- Reset the pose (Alt+G, Alt+R, Alt+S) before binding and before export.

## Traps

- Everything looks mirrored but the pose paste is wrong: rolls differ; redo step 2.5 on both sides.
- IK knee points back: move the pole further in front of the knee (further out along +Y here) before touching `pole_angle`.
- Legs stay behind when the hips move: the legs are not parented to `hips`, or the IK targets are not under `root` and the hips were moved without them.
- Ctrl+N is File > New in 5.3, not "recalculate roll" (the 2.7x key): use Shift+N in Edit Mode.

Teaching source: the 2015 to 2017 Blender character-rigging series by Sebastian Lague (rosetta.to caption pages, see `SOURCES.md`); the numbers and signs above are ours, measured in 5.3.1.
