---
name: blender-rigging
description: "Rigging in Blender 5.3: armatures and bone roles, deform versus control bones, Rigify (meta-rig, generate, exporting only the deform bones to engines), constraints and IK, automatic and painted weights with clean-up, shape keys, drivers and corrective keys, the Mixamo, Auto-Rig Pro and Game Rig Tools routes, and the game-engine rig checklist (at most 4 influences, no scale on bones, root at the origin, naming). Use for any rig, weight-paint, shape-key or driver question or task."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Rigging, weights and shape keys

Target: render keeps the control rig (IK, drivers, custom shapes); game exports a deform-only rig (`references/deform-rig-method.md`).

Rigs built as code for low-poly characters: `blender-character-pipeline/references/rig-as-code.md`. Keyframing and clips: `blender-animation`. Check the mesh before rigging: `blender-modeling/references/mesh-checks.md`. Engine hand-off: `blender-export`, `character-to-godot`, `character-to-roblox`. Verified in Blender 5.3.1 headless unless marked `(unverified)`.

## Rules

1. **At most 4 influences per vertex (engine limit), weights summing to 1.** Weights > Limit Total (4), then Normalize All. `parent_set(type='ARMATURE_AUTO')` left weights summing to something other than 1 on a test cylinder.
2. **Mesh and armature at scale 1, rotation applied** (Ctrl+A) before binding. A scaled rig exports scaled bones.
3. **Vertex group names equal deform bone names.** No leftover `Group`; one Armature modifier per mesh.
4. **Only deform bones go to the engine.** Controls, IK targets, poles and mechanism bones stay in the authoring file; deform bones follow controls through constraints, never as children of controls.
5. **One root bone at 0, 0, 0.** Roblox forbids weights on it. The glTF exporter drops a non-deform root unless Deform is on (set it in the export copy only).
6. **Rest pose is a clean T or A pose.** Clear the pose (Alt+G, Alt+R, Alt+S) before export; never export posed.
7. **Names:** `.L` / `.R` suffixes, no auto-suffixes like `.001` on deform bones (Rigify's `DEF-thigh.L.001` twist bones are legitimate).
8. **Bone collections replace layers (4.0+).** Old "layer 29" tutorials are wrong.
9. Save the authoring file; do the export prep on a copy.

## Routing

| Task | Load |
|---|---|
| Build an armature by hand or code, bone roles, bone collections, roll, naming | `references/armature-basics.md` |
| Rigify: meta-rig, generate, `DEF-` bones, what to cut for games | `references/rigify.md` |
| IK, pole targets, copy constraints, stretch | `references/constraints-ik.md` |
| Hand-built humanoid: bone chain, IK leg, foot roll, root, mirror | `references/hand-rig-workflow.md` |
| Weights: automatic, paint, limit, normalise, clean, mirror, transfer | `references/weights.md` |
| Weight defects (neck, hips, knee, foot, toes, hat) and their fixes | `references/weight-fixes.md` |
| Shape keys, drivers, corrective keys | `references/shape-keys-drivers.md` |
| Deform-only game rig from a control rig (CGDive method, code) | `references/deform-rig-method.md` |
| Game-rig checklist and the `check_rig` script | `references/game-rig-checklist.md` |
| Roblox, Godot, Unity humanoid bone profiles and counts | `references/humanoid-bone-profiles.md` |
| Mixamo, Auto-Rig Pro, Game Rig Tools, rig as code: which route | `references/rig-routes.md` |
| Spring and jiggle bones (hair, tail, body parts) | `blender-simulation/references/spring-bones.md` |
| IK/FK switch with a snap, props held with Child Of, sockets | `blender-animation/references/character-craft.md`, `blender-animation/references/props-on-characters.md` |

## Teach

- Bones move vertices only through weights: a vertex follows the bones that own it, in proportion.
- Deform bones skin the mesh; control bones are for the animator. The engine only needs the first kind.
- The rest pose is the contract: weights, the engine's bind pose and every retarget are measured from it.

## Do

1. Pick the route (`rig-routes.md`): hand rig, Rigify, add-on, or the engine's own rig.
2. Build the armature; keep deform and control bones in separate collections.
3. Bind (`ARMATURE_AUTO` or paint), then Limit Total 4, Normalize All, Clean 0.01.
4. Test poses: arms up, knee 80 degrees, head turn; look for collapsing joints.
5. Make the game rig (`deform-rig-method.md`) or export deform bones only.
6. Run `check_rig` (`game-rig-checklist.md`) and fix every line it prints.

## Learn more

- *Blender to Godot: Rigged Character Workflow*, CGDive, https://www.youtube.com/watch?v=qwz9aPdVoFg, intermediate, free (control rig vs game rig, baking).
- *Rigging Fundamentals*, Blender Studio, https://studio.blender.org/training/rigging-fundamentals, beginner to intermediate (free status unverified).
- *Export a Rigged Character From Blender: Deform Bones Only*, Playermotion, https://playermotion.games/lessons/blender-rigging/export-clean-deform-bones, intermediate, text lesson.
