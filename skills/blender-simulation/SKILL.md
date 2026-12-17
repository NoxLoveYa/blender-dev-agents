---
name: blender-simulation
description: "Secondary motion and physics in Blender 5.3 for characters and scenes: spring and jiggle bones (hair, tails, capes, body-part jiggle on a chest, belly or cheek bone), the Wiggle Bones add-on and a no-add-on spring baker, cloth (pinned capes and skirts), soft body, hair dynamics, rigid bodies, drivers and geometry-nodes simulation zones for reactive effects, baking every simulation for export (keys, shape keys, Alembic, vertex animation textures, flipbooks), what to simulate in Blender versus in the engine (Godot SpringBoneSimulator3D, VRM, Unity, Unreal, Roblox). Use for any jiggle, wiggle, cloth, physics, simulation or secondary-motion question or task."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Simulation, secondary motion and baking

Target: render keeps live, cached simulations; game bakes each one (keys, shape keys, Alembic, VAT) or hands spring bones to the engine, because glTF carries no physics.

Rigs and weights: `blender-rigging`. Keys, clips and props: `blender-animation`. Zones: `blender-geometry-nodes`. Export: `blender-export`. Verified in Blender 5.3.1 headless unless marked `(unverified)`.

## Rules

1. **Step the frames in order from the start frame.** A sim jumped to a later frame shows rest or one step. Bake so jumps replay the same numbers.
2. **For game characters, spring bones beat cloth and soft body:** cheap, loopable, bakeable, with an engine twin (`references/spring-bones.md`).
3. **Body-part jiggle is spring bones on a short bone** (`breast.L`, `belly`, `cheek.L`) under the body bone, weighted smoothly. Amplitude is bone length x angle: a lever that is too short barely moves.
4. **Loops need warm-up:** run two periods before the keyed pass and key frame 49 equal to frame 1; the seam then measures 0.00000.
5. **Cloth needs a pin group and a Collision body;** soft body needs gravity weight 0 for pure jiggle and goals above 0.
6. **Bake before anything reads outside the sim** (`ptcache.bake`), then convert (`references/bake-for-export.md`). Delete the bake before changing settings.
7. **Never ship baked wiggle and engine wiggle on one chain.**
8. **Headless traps:** `rigidbody.bake_to_keyframes` fails (use the recipe); a script-set custom property does not re-evaluate drivers until `update_tag()` and `view_layer.update()`.
9. 5.x Python traps (slotted actions, `use_nodes`): `blender-scripting/references/api-changes.md`.

## Routing

| Task | Load |
|---|---|
| Spring and jiggle bones, body parts, tails, Wiggle Bones, spring baker | `references/spring-bones.md` |
| Wiggle Bones solvers and pinning, other spring add-ons | `references/spring-addon-compare.md` |
| Cloth cape or skirt, soft body, hair dynamics, which to use | `references/cloth-softbody-hair.md` |
| Cloth on a rigged character: order, pins, sewing, cache rules | `references/cloth-on-characters.md` |
| Rigid body, constraints, bake to keys | `references/rigid-body.md` |
| Bake for export: shape keys, Alembic, VAT, flipbook, order of work | `references/bake-for-export.md` |
| Drivers, simulation zones, reactive effects, Blender versus engine | `references/interactive-procedural.md` |
| Godot spring bones, VRM, Unity, Unreal, Roblox | `references/engine-side.md` |

## Teach

- A simulation computes motion from forces frame by frame; it has memory, so it must run in order and be cached.
- A spring bone is a point on a damped spring: frequency sets how fast it swings, the damping ratio how long it keeps swinging.
- Baking turns a live process into plain keys or meshes that any engine can play; reactive motion stays in the engine.

## Do

1. Ask the target (render or game) and the style: anime and cartoon want jiggle, PS1 and low-poly usually none.
2. Pick the tool: jiggle and chains -> spring bones; cape or flag -> cloth (render) or bone chains (game); debris -> rigid body.
3. Build the chain or modifier, pin and collide, preview with frames stepped in order.
4. Bake the cache or keys; check that a jump replays and that the loop seam is empty (`blender-animation/references/game-export.md`).
5. Convert for export, re-import, compare one frame (`blender-export/references/verify.md`), test in the engine.

## Learn more

- *Simulate Real-World Physics in Blender (5.2 LTS)*, Kenny Phases, CG Cookie, https://www.cgcookie.com/courses/core-5-2-fundamentals-of-physics, beginner to intermediate, paid.
- *Wiggle Bones*, Hans_Xwh, https://extensions.blender.org/add-ons/wiggle-bones/, add-on page, free.
- *SpringBoneSimulator3D*, Godot docs, https://docs.godotengine.org/en/4.4/classes/class_springbonesimulator3d.html, reference, free.
