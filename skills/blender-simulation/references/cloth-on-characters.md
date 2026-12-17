# Cloth on a character: set-up, shape settings, cache rules

Setting names, defaults and the property-level behaviour were checked on Blender 5.3.1 headless. Behaviour descriptions marked "manual" come from the 5.2 and 5.3 cloth manual pages and were not simulated here. A pinned cape recipe with a bake call: `cloth-softbody-hair.md`; game export: `bake-for-export.md`.

## Set-up order (manual 5.3)

1. Put the armature in its bind pose (frame 1 at rest).
2. Parent the cloth to the armature (or a bone) and pin it with a vertex group at weight 1: `cl.settings.vertex_group_mass = "pin"`; `pin_stiffness` (default 1.0) scales the pin.
3. Modifier order on the garment: **Armature above Cloth**, then Subdivision Surface or smoothing **after** Cloth so the smoothing works on the simulated shape. The manual says to put Collision last among the deforming modifiers of a collider.
4. Give the character body a Collision modifier (`COLLISION`). Collision is enabled on the **collider**, not on the cloth; a NURBS or text collider must be converted to a mesh first (manual).
5. Move out of the bind pose over several frames; a fast move or a teleport tears the simulation (manual).

## Settings that matter (checked names and defaults)

| Group | Properties (on `cl.settings` unless noted) | Notes |
|---|---|---|
| Physical | `quality` 5, `mass` 0.3, `air_damping` 1.0, `time_scale`, `bending_model` (`ANGULAR` default, `LINEAR`) | Structural stiffness applies to the linear model only (manual) |
| Pressure | `use_pressure`, `pressure_factor`, `uniform_pressure_force`, `use_pressure_volume`, `target_volume` | For inflated shapes |
| Shape | `vertex_group_mass` + `pin_stiffness`; `use_sewing_springs`, `sewing_force_max` (0 = no limit, not recommended); `shrink_min` (negative grows), `vertex_group_shrink`; `use_dynamic_mesh`; `rest_shape_key` | Sewing springs are loose edges with no face that pull their two ends together. **Dynamic Mesh** recalculates the rest shape every frame, so shape keys or modifiers above Cloth can squash and stretch it (cartoon capes); **Rest Shape Key** starts from a pre-draped shape. The UI treats them as exclusive: Python accepted both, so set only one |
| Collision (`cl.collision_settings`) | `use_collision`, `distance_min` 0.015, `collision_quality` 2, `impulse_clamp`, `collection` (limits what collides), `vertex_group_object_collisions` (excludes faces), `use_self_collision`, `self_distance_min`, `self_friction`, `vertex_group_self_collisions`, `self_impulse_clamp` | Raise Quality to cut tunnelling at the cost of iterations |

## Cache rules (manual 5.3, notes 5.0)

- Set Start and End on `cl.point_cache` (`frame_start`, `frame_end`), then bake (`bpy.ops.ptcache.bake`, context in `cloth-softbody-hair.md`; `bake_all`, `free_bake`, `free_bake_all` exist). Changing Start or End clears the bake. Moving or editing the cloth object after simulating needs a cleared cache.
- Bake at the subdivision level you render: the cache is per level.
- The manual states that editing a cached simulation is not working: plan no hand fixes on baked frames; fix the set-up and re-bake.
- 5.0 dropped support for LZO and LZMA compressed disk caches in favour of ZSTD, and `PointCache` has no compression property in 5.3.1: re-bake caches written with the old compression.
- Apply Cloth (`modifier_apply`) freezes the shape at the current frame and removes the modifier; it is not a shape key. To keep frames, use the shape key per frame route (`bake-for-export.md`); `object.shape_key_apply_to_basis` (5.1, "Apply to Basis", checked: keeps only the Basis, which took the key's shape) folds a chosen key into the base.

## Geometry-nodes cloth (5.3, experimental)

Cloth Dynamics is built on the XPBD solver: a Pin Group of weight 1 holds a vertex fixed, and self-collision is missing (manual 5.3). Not for production characters yet.

## Games

Roblox documents no cloth simulation; the other engines read baked bone or vertex animation, not the Blender modifier. Use spring chains (`spring-bones.md`) or a baked clip.
