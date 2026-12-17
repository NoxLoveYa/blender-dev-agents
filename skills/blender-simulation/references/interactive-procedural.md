# Interactive and procedural motion: Blender or the engine

Checked headless on 5.3.1 unless marked. Render target: drivers, constraints and simulation zones all evaluate live in Blender. Game target: only baked results leave Blender; reactive motion is rebuilt in the engine.

## The rule

If the motion is the same every time, bake it in Blender. If it reacts to input, the world or other characters, the engine owns it.

| Blender owns | Engine owns |
|---|---|
| authored clips (walk, attack, emote) | blending between clips, state machines |
| shape keys and corrective shapes, driven or keyed | runtime IK: foot placement, look-at, aim offsets, hands on a gun |
| baked simulations (cloth, rigid body, fluids) | spring bones that react to gameplay movement |
| prop and socket bones | attaching and swapping props at runtime |
| cutscene cameras | gameplay cameras, DoF, post effects |

Procedural idle and aim offsets belong in the engine too `(general practice, not sourced)`.

## Drivers

- A driver reads a property and writes another: a custom property on a control bone switching IK/FK (`blender-animation/references/character-craft.md`), a bone rotation driving a corrective shape key (`blender-rigging/references/shape-keys-drivers.md`).
- **Setting the driver's input from a script does not re-evaluate it.** Call `arm.update_tag()` and `bpy.context.view_layer.update()` (the influence stayed 0 until then; changing the frame also works).
- Read a driven value from the evaluated object or after the update; the original datablock can lag (`blender-scripting/references/api-changes.md`).
- **Drivers do not exist in an engine, but their result exports.** A shape key driven by an elbow rotation (`abs(rot) / radians(90)`) read 0.0, 0.5, 1.0, 0.5, 0.0 at frames 1, 7, 13, 19, 25, and glTF with sampling wrote a `weights` channel of 25 samples with the same values. A driver on a constraint influence is baked with `anim_utils.bake_action` (visual keying) onto the bones.
- Corrective shapes that depend on a pose still need a real rig in the engine (bone to blend-shape link) or a baked weights channel per clip.

## Simulation zones for reactive effects

A simulation zone keeps state frame to frame: trails, growth, debris that reacts to a moving object. Build and bake notes: `blender-geometry-nodes/references/zones-and-sim.md`. Facts that matter here:

- Step the frames in order; jumping gives one step, not the result. Rewinding to the start resets.
- Bake the zone (`simulation_nodes_cache_bake`) so the owner can scrub and renders repeat.
- The result is geometry per frame. For a game, convert it (`bake-for-export.md`: Alembic, shape keys, VAT) or rebuild the effect in the engine (particles, shader), because glTF does not carry a zone.
- An effect that must react to the player (footprints, grass bending, wind) is rebuilt in the engine; Blender only supplies the textures, meshes and parameters.

## Rigid-body release and constraint tricks

Key a constraint's `influence` to release a joint at a frame (a hinge that breaks); key `rigid_body.kinematic` off at the frame an animated object becomes free (`rigid-body.md`).

## Learn more

- *Geometry Nodes tutorials*, Erindale, https://youtube.com/@Erindale/playlists, intermediate, free.
- *Drivers*, Blender manual, https://docs.blender.org/manual/en/latest/animation/drivers/index.html, reference, free.
