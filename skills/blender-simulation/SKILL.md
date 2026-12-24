---
name: blender-simulation
description: "Secondary motion and physics in Blender 5.3 for characters and scenes: spring and jiggle bones (hair, tails, capes, body-part jiggle on a chest, belly or cheek bone), the Wiggle Bones add-on and a no-add-on spring baker, cloth (pinned capes and skirts), soft body, skin impact (dent, bounce, travelling ripple after a hit), hair dynamics, rigid bodies, drivers and geometry-nodes simulation zones for reactive effects, baking every simulation for export (keys, shape keys, Alembic, vertex animation textures, flipbooks), what to simulate in Blender versus in the engine (Godot SpringBoneSimulator3D, VRM, Unity, Unreal, Roblox). Use for any jiggle, wiggle, cloth, physics, simulation or secondary-motion question or task."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Simulation, secondary motion and baking

Target: render keeps live, cached simulations; game bakes each one (keys, shape keys, Alembic, VAT) or hands spring bones to the engine, because glTF carries no physics.

Rigs and weights: `blender-rigging`. Keys, clips and props: `blender-animation`. Zones: `blender-geometry-nodes`. Export: `blender-export`. Verified in Blender 5.3.1 headless unless marked `(unverified)`.

## Rules

1. **Step the frames in order from the start frame.** A sim jumped to a later frame shows rest or one step. Bake so jumps replay the same numbers.
2. **For game characters, start with a spring chain for swing** (`references/spring-bones.md`). A cape may need cloth if it drapes across moving obstacles. Take the amount of motion from the brief and reference.
3. **For a soft patch**, a short rotating bone gives roughly length times angle in radians at the tip for small angles. Use bounded translation on a deforming leaf for a direct grab. Use a corrective for a known compression shape.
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
| Skin hit by a hand or object: dent, wobble, travelling ripple (built-in tools) | `references/impact-waves.md` |
| Contact depth, moving dents, collision limits, spring tuning | `references/contact.md` |
| Blender deformation cages, soft proxies, weight transfer | `blender-characters/references/moving-surface.md` |
| Pick, drag, squeeze and release a skinned patch in Godot 4.8 | `references/godot-grab.md`, `scripts/handle.gd`, `scripts/zone.gd` |
| Rigid body, constraints, bake to keys | `references/rigid-body.md` |
| Bake for export: shape keys, Alembic, VAT, flipbook, order of work | `references/bake-for-export.md` |
| Drivers, simulation zones, reactive effects, Blender versus engine | `references/interactive-procedural.md` |
| Godot spring bones, VRM, Unity, Unreal, Roblox | `references/engine-side.md` |

## Learn more

- *Simulate Real-World Physics in Blender (5.2 LTS)*, Kenny Phases, CG Cookie, https://www.cgcookie.com/courses/core-5-2-fundamentals-of-physics, beginner to intermediate, paid.
- *Wiggle Bones*, Hans_Xwh, https://extensions.blender.org/add-ons/wiggle-bones/, add-on page, free.
- *SpringBoneSimulator3D*, Godot docs, https://docs.godotengine.org/en/4.4/classes/class_springbonesimulator3d.html, reference, free.
