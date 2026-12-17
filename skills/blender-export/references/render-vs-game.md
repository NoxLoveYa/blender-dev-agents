# Render asset or game asset

A render asset never leaves Blender: film, short, trailer, still. A game asset is limited by the engine's GPU, memory and frame budget. Numbers marked `(secondary)` come from one guide each; per-style target ranges (recommendations, never caps) live in `blender-style-lexicon` and the family skills and win over them; a real engine limit is labelled "engine limit" and is the only hard number. Facts come from engine docs and manuals read for this repo; steps were checked in Blender 5.3.1 where the other skills say so. Export settings: `gltf.md`, `fbx.md`; checks: `verify.md`.

## Differences

| Aspect | Render (Blender) | Game |
|---|---|---|
| Detail | Subdivision or Multires at render level; no fixed limit, frame time decides | fixed LOD0 plus LODs, about 50 % fewer triangles per step (Unity tip); hero 8k to 15k tris low-end phone, 15k to 35k mid, 35k to 100k desktop (AssetBench, secondary); ranges `blender-props/references/budgets-lods.md` |
| Vertices | not counted | count vertices, not only tris: each UV seam, hard edge or material split adds some; each material section is a draw call |
| Modifiers | live (Subsurf, Mirror, Array, Geometry Nodes) | applied on the export copy (glTF Apply Modifiers, which drops shape keys; keep a face copy) |
| Geometry nodes | live | Realize Instances last, apply; zones are baked (`blender-geometry-nodes/references/bake-and-export.md`) |
| Materials | any node tree | glTF keeps Principled BSDF with image textures; procedural nodes export nothing: bake each map (`blender-uv-texturing/references/baking.md`) |
| Toon and NPR | Shader to RGB (EEVEE only; breaks PBR, Cycles cannot bake it) | rebuild as an engine toon or ramp shader, or bake Combined and ramp in engine |
| Normal map | OpenGL (Y+) | flip green for DirectX engines |
| Textures | 4K, 2K, 1K UDIM tiles for heroes | mostly 2K or less, power of two for mips, atlas or trim sheet; Unreal mip clamp 8192; texel density 5.12 px/cm third person, 10.24 first person, 2.56 top-down (Maxon) |
| Rig | control rig: constraints, drivers, IK/FK, widgets (Rigify, CloudRig) | deform bones only; controls, constraints, drivers do not export (`blender-rigging/references/deform-rig-method.md`) |
| Bones | no cap | mobile 20 to 60, console hero 60 to 120 (secondary); engine limit: Unreal 256 with 8-bit indices; Unity cost grows per bone |
| Influences | unlimited | 4 (engine limit: Unity linear blend skinning max 4; Unreal default 4 or 8, unlimited capped at 12) |
| Scale and roll | free | no scale on bones; apply transforms; consistent roll or axes flip |
| Animation | NLA, constraints, drivers, modifiers, any fps | bake onto deform bones; glTF samples; action must be active or in the NLA; 30 fps typical; name loops; in place or root motion per clip (`blender-animation/references/game-export.md`) |
| Simulation | live, cached | baked: bones, shape keys, Alembic, VAT, flipbook (`blender-simulation/references/bake-for-export.md`) |
| Stepped style | Stepped modifier | glTF sampling keeps the steps (checked); the modifier itself stays in Blender |
| Camera | DoF, lens shift, rigs | cameras off by default; keep camera keys baked if the game needs a camera; rebuild DoF as post-process |
| Lights | Area, World, volumes | Point, Spot, Sun export; area and world do not; place lights again in the engine |
| Looks | Freestyle, compositor, volumes, Subsurface, bloom, Gaussian splats (import only in 5.3) | Freestyle: inverted hull or edge post-process; compositor: engine post; volumes: engine fog; SSS: baked thickness or skin shader; splats: engine support |

## Convert in this order (checklist)

1. **Target and ranges:** platform tier; write LOD0 tris, LOD steps, bones, influences (4), texture size, materials and draw calls per asset in a file the team can diff.
2. **One asset per file;** nested assets are references, not duplicated geometry (Blender Studio, Dogwalk).
3. **Topology:** retopo or decimate to LOD0, triangulate, count vertices after export.
4. **Modifiers:** apply on a copy; keep shape keys where needed; bake Multires detail to a normal map first.
5. **UVs:** one set for LOD0 (plus a lightmap set if needed), seams on hard edges, equal texel density, power-of-two sizes.
6. **High-to-low bake:** smooth high poly, cage or ray distance covering it, hard edges only where UVs split, padding (`blender-uv-texturing/references/baking.md`).
7. **Materials:** Principled BSDF only, every procedural baked; Non-Color for normal, roughness, AO; swizzle green for DirectX.
8. **Rig:** delete control bones, constraints and drivers from the copy; deform bones only; 4 weights, normalised; transforms applied; roll checked.
9. **Animation:** stash every action in the NLA; bake constraints, drivers and F-curve modifiers; set sample rate and range; name loops; choose in place or root motion.
10. **Simulation:** bake cloth, hair and soft body to bones, shape keys or VAT; particles to a flipbook; rigid bodies to keys.
11. **Cameras and lights:** drop render-only ones; re-place lights in the engine.
12. **Looks:** list every render-only node and effect; rebuild each in the engine.
13. **Export:** GLB, +Y up on, Apply Modifiers as decided, textures embedded, animations on, cameras and lights off (`gltf.md`).
14. **Engine check:** root scale 1, size against a 1.8 m reference, facing (+Z in Godot), loops, bone count and influences in the profiler.
15. **Frame cost:** test on the lowest target; count draw calls and texture memory.

## Sources

- https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html (Blender manual, glTF).
- https://www.assetbench.co.uk/guides/polygon-budgets and https://www.messypoly.com/learn/polygon-budgets-mobile-games (budgets, secondary).
- https://docs.unity.com/en-us/engine/6000.3/manual/assets-and-media/asset-types/mesh/components-reference/class-skinned-mesh-renderer and https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-rendering-paths-in-unreal-engine (influences).
- https://help.maxon.net/c4d/en-us/Content/html/UV_Get_Texel_Density.html (texel density).
- https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/import_configuration.html and https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html (Godot import and name suffixes).
