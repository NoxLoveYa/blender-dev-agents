---
name: blender-export
description: "Export from Blender 5.3 to game engines and the web: glTF 2.0 and FBX settings, axes, units and scale, applying transforms, origins, naming and engine import suffixes, materials that survive export and baking procedural ones, LODs and collision meshes, animations and shape keys, per-engine recipes for Godot 4, Roblox, Unity and Unreal, and a verify-after-export check. Use whenever a model leaves Blender; rigged characters also load character-to-godot or character-to-roblox."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Export to engines

Target: game only; a render target never leaves Blender.

The Blender side of every engine. The engine's import side lives with the engine (`godot-asset-pipeline`, `blender-model-brief`, `character-to-godot`, `character-to-roblox`). Rigs: `blender-rigging`; clips: `blender-animation`. Parameter names were read from the 5.3.1 operator RNA; confirm after a Blender update with `bpy.ops.export_scene.gltf.get_rna_type()`.

## Rules

1. **Script the export, never click it,** from a saved copy, with `use_selection=True` so cameras and lights stay out.
2. **Metres, scene unit scale 1.0, object scale 1, rotation applied** (`bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`). Never fix scale on the engine side first.
3. **Origin is the engine pivot:** props at their grip or base, kit pieces at a snapping corner, characters at the root bone (0, 0, 0), feet on z = 0.
4. **glTF for Godot and the web, FBX for Unity, Unreal and Roblox.** FBX: `apply_scale_options='FBX_SCALE_UNITS'`, `global_scale=1.0`, `add_leaf_bones=False`; the default `FBX_SCALE_NONE` writes node scale 100 (measured).
5. **At most 4 influences (engine limit), deform bones only** (`export_def_bones=True`, FBX `use_armature_deform_only=True`).
6. **Bake procedural materials to images;** Principled BSDF with image textures only (Shader to RGB, light nodes and SDF face shaders never export). Backface culling on for solid meshes (default off exports `doubleSided: true`).
7. **Name for the engine:** Godot `-col` / `-colonly` / `loop`, Unreal `UCX_` / `SOCKET_`, Unity `_LOD0`, glTF clip names from NLA tracks. No `.001`, no spaces.
8. **Clips: one action per clip, fake user, set frame range;** glTF `NLA_TRACKS` or FBX `bake_anim_use_all_actions=True` (details in `blender-animation`).
9. **Verify by re-import** headless every time (`references/verify.md`): triangles, bounds, bones, influences, clip names.

## Routing

| Task | Load |
|---|---|
| glTF 2.0 exporter settings, animation modes, materials, collection exporters | `references/gltf.md` |
| FBX exporter settings, scale and axes table, clips | `references/fbx.md` |
| Godot 4: `.glb` vs `.blend`, import suffixes, shape-key rule | `references/godot.md` |
| Roblox: FBX settings, limits, cages, one clip per file | `references/roblox.md` |
| Unity: FBX settings, Model tab, humanoid, LOD naming | `references/unity.md` |
| Unreal: FBX settings, `UBX_` / `UCX_` collision, sockets, LODs, skeletal meshes | `references/unreal.md` |
| Web: Draco, meshopt, gltfpack, KTX2, target ranges | `references/web.md` |
| LOD chain script, collision hulls, pivots, per-engine naming | `references/lods-collision.md` |
| Verify after export: re-import script and what to compare | `references/verify.md` |
| Render vs game asset: differences, 15-step conversion checklist | `references/render-vs-game.md` |
| Geometry-nodes output (unrealized instances vanish), attributes, vertex colours | `blender-geometry-nodes/references/bake-and-export.md` |
| Simulations (cloth, rigid body, spring bones) to export: keys, shape keys, Alembic, VAT | `blender-simulation/references/bake-for-export.md` |
| OBJ, STL, PLY (`wm.obj_export`, `wm.stl_export`, `wm.ply_export`) | `blender-scripting/references/api-changes.md` |
| Rigged low-poly characters to Godot or Roblox | `blender-character-pipeline/references/export.md`, `character-to-godot`, `character-to-roblox` |

## Do

1. Prepare: apply transforms, check scale 1, set origins, bake materials, name objects.
2. Check the rig (`blender-rigging/references/game-rig-checklist.md`) and the clips (`loop_seam`).
3. Export with the one-asset script for the target (`gltf.md` or `fbx.md`) into the engine's `export/` folder.
4. Run `verify.md` headless; fix and re-export until the numbers match.
5. Open it in the engine and compare against the reference JSON; a 1 m cube first when settings are new.
6. Record the settings in the export script.

## Teach

- Each engine has a native axis and unit: the exporter converts, the importer converts back.
- Anything procedural, constraint-driven or driver-driven must be baked to images and keys before it leaves Blender.

## Learn more

- *Blender to Godot: Rigged Character Workflow* (glTF export and import at 9:34), CGDive, https://www.youtube.com/watch?v=qwz9aPdVoFg, intermediate, free.
- *Export a Rigged Character From Blender: Deform Bones Only*, Playermotion, https://playermotion.games/lessons/blender-rigging/export-clean-deform-bones, intermediate, text lesson.
