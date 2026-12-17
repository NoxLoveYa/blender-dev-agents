# Catalogue: rigging, animation, texturing, style tools, import and export, pipeline

Conventions as in `catalogue-modelling-uv.md` (ext = platform index read with Blender 5.3.1 on 2026-12-17; Page = product page the same day; research = 2026-12 research file, not re-checked).

## Rigging and animation

| Add-on | Cost | 5.x status | Notes | Built-in alternative | Link |
|---|---|---|---|---|---|
| Rigify | free | **bundled with 5.3** (enabled and loaded headless) | Meta-rig to full control rig; also feeds Auto-Rig and retarget tools | itself | `blender-rigging` |
| Auto-Rig Pro | $25 Lite, $50 Full | Page: 2.93 to 5.3 | Rig builder, retargeting, FBX / glTF game export presets | Rigify | https://superhivemarket.com/products/auto-rig-pro |
| Rigi-All | free | ext: min 4.2 (v1.6.0) | Speeds up the Rigify process | Rigify | https://extensions.blender.org/add-ons/rigi-all/ |
| Mixamo Rig | free, GPL-3 | ext: min 4.2, **max 5.5.999** (v1.2.3) | Control rig on a Mixamo FBX skeleton | Rigify + manual retarget | https://extensions.blender.org/add-ons/mixamo-rig/ |
| Retarget | free | ext: min 5.0 (v6.0.1) | Retarget, convert to Rigify or CloudRig, action manager | Copy Transforms constraints | https://extensions.blender.org/add-ons/retarget/ |
| Bulletproof Retarget | free | ext: min 5.0 (v1.3.5) | One-click retarget from Mixamo, Rigify and more | same | https://extensions.blender.org/add-ons/bulletproof-retarget/ |
| AnimAll | free | ext: min 5.0 (v0.14.0) | Keyframe mesh, lattice, curve and surface data | Shape keys, vertex-level keys | https://extensions.blender.org/add-ons/animall/ |
| Wiggle Bones | free | ext: min 4.5 (v1.1.2, "fixed for 5.0") | Secondary motion on bones | Physics-free: constraints, Damped Track | https://extensions.blender.org/add-ons/wiggle-bones/ |
| Wiggle 2: RTX Edition | free, GPL-3+ | ext: min 4.2 (v2.4.2) `(not run)` | Bone physics with bake to an action (the fork Wiggle Bones refactors) | Damped Track and Copy Rotation chains, `blender-simulation/references/spring-bones.md` | https://extensions.blender.org/add-ons/wiggle-2/ |
| Add Camera Rigs | free, GPL-3+ | ext: min 4.2 (v1.9.2) | Dolly, crane and 2D camera rigs with a Camera Rig sidebar panel | Constraint rig in `blender-animation/references/camera-animation.md` | https://extensions.blender.org/add-ons/add-camera-rigs/ |
| Dynamic Parent | free | Blender 5.0+ (v2.1.0) `(not run)` | One-click pickup and drop (parent switching) | Child Of with keyed influence, `blender-animation/references/props-on-characters.md` | https://extensions.blender.org/add-ons/dynamic-parent/ |
| Pose Library | free | bundled with 5.3 | Store and apply poses | itself | `blender-animation` |
| Faceit | about $78 (research $64.35 on sale) | Page: 3.0 to 5.3 | Facial rigs, ARKit shape keys | Shape keys by hand | https://superhivemarket.com/products/faceit/ |

Hand-built game characters in this repo use scripted rigs (`blender-character-pipeline`), not these tools.

## Texturing and materials

| Add-on | Cost | 5.x status | Notes | Built-in alternative | Link |
|---|---|---|---|---|---|
| Ucupaint | free, GPL | ext: min 4.2 (v3.0.2) | Layer-based painting for Eevee and Cycles | Texture Paint mode + node setups | https://extensions.blender.org/add-ons/ucupaint/ |
| Extreme PBR | $29 to $89 | Page: 4.0 to 5.3 | PBR material set and browser | Image Texture nodes, Poly Haven / ambientCG materials | https://superhivemarket.com/products/extreme-pbr-addon-for-blender-279-2/ |
| Node Wrangler | free | **bundled with 5.3** (enabled headless) | Fast texture-set setup, node preview and linking helpers | itself | `blender-uv-texturing` |
| Batch Texture Converter, Texture Wrangler | free | ext: min 5.0 and min 4.2 | Convert and organise texture files | Image editor Save As | https://extensions.blender.org/ (search by name) |

Node Wrangler shortcuts (Ctrl+Shift+T for a PBR set, Ctrl+Shift+LMB to preview a node) are the documented defaults and were not re-verified headless.

## Style tools (low-poly, retro, toon)

| Add-on | Cost | 5.x status | Notes | Built-in alternative | Link |
|---|---|---|---|---|---|
| Low Poly Colorizer | free | ext: min 4.2 (v2.1.0) | Face-material painting, palette picker, game-engine export | Material slots per face, palette image | https://extensions.blender.org/add-ons/low-poly-colorizer/ |
| PSX Retro Tools | free (itch.io zip) | 5.0 to 5.2 per research, 5.3 not confirmed | Vertex jitter, dither, texture bake for a PS1 look | Shader nodes, `blender-style-retro` | https://fawkek.itch.io/psx-retro-tools |
| CyclesTooner | free | ext: min 4.5 | Convert Eevee toon avatars to Toon BSDF for Cycles | Toon BSDF by hand | https://extensions.blender.org/ (search "tooner") |
| Paper Anime Render Helper | free | ext: min 4.2 | Anime shading, outlines, highlights | `blender-style-toon` | https://extensions.blender.org/ (search "anime") |
| Low Poly Palette | $6.99 | Page: 4.2 to 5.2 | See `catalogue-modelling-uv.md` | | |
| Blender MagicaVoxel (VOX import) | free | ext: min 4.2 | Imports `.vox` models (`blender-style-lowpoly/references/voxel.md`; not run here) | Voxel mesh from code | https://extensions.blender.org/add-ons/blender-magicavoxel/ |
| SDF face-shadow bakers (ReefSnax `blender-sdf-face-shadow-baker`, xht8723 `Anime-SDF-Gen`) | free (GitHub) | not checked for 5.3 (research) | Bake the anime face shadow map (`blender-style-toon/references/anime-face.md`) | Hand-built SDF chain | https://github.com/ReefSnax/blender-sdf-face-shadow-baker |
| Easy Custom Normals (Fondant) | $10 | 4.3 to 4.5 only (research) | Toon normal modifiers | Data Transfer from a proxy | https://fondanttools.gumroad.com/l/stylized-normals |
| MANI NPR for Blender | $49.99 | tested on 5.2.2 by the vendor (research) | Anime / toon / comic toolkit, face normals, inverted hull | `blender-style-toon` | https://manisalguero.gumroad.com/l/mani-npr-blender |

## Import and export

Bundled with 5.3 (checked in `addons_core`, enabled headless): glTF 2.0 (`io_scene_gltf2`), FBX (`io_scene_fbx`), BVH (`io_anim_bvh`), SVG (`io_curve_svg`), UV Layout export (`io_mesh_uv_layout`). OBJ, PLY, STL, USD and Collada operators exist in core (`wm.obj_export`, `ply_export`, `stl_export`, `usd_export`, `collada_export`). Collections can carry their own exporters (`collection.exporters`, `collection.exporter_add`, `collection.export_all`), so a "File > Export" per asset is one click.

| Add-on | Cost | 5.x status | Notes | Link |
|---|---|---|---|---|
| Goblend: Export to Godot | free, GPL-3 | ext: min 4.5.7 (v2.2.1) | Bake, collisions and shaders for Godot | https://extensions.blender.org/add-ons/goblend/ |
| Godot Blender Exporter (.escn) | free | experimental, old README (research); glTF is recommended | Legacy path | https://github.com/godotengine/godot-blender-exporter |
| ACT: Game Asset Creation Toolset | free | ext: min 4.2 (2025.2.1) | Batch export for Unity, Unreal, Godot; LODs; UV tools | https://extensions.blender.org/add-ons/act-game-asset-creation-toolset/ |
| EasyMesh Batch Exporter, Super Duper Batch Exporter | free | ext: min 4.2 | Batch export, naming | https://extensions.blender.org/add-ons/easymesh-batch-exporter/ |
| Quick Export | free | ext: min 4.2 (v1.1.0) | Exports the active object's collection through its exporters | https://extensions.blender.org/add-ons/quick-export-extension/ |
| Mesh Saver | free | not verified (v1.0.0) | One file per mesh plus a Godot collision scene | https://indietooling.com/posts/mesh-saver-blender-export |

Engine recipes and settings: `blender-export`. Not researched: Roblox exporters, Unreal-specific tools, the Blender MCP and other AI add-ons.

## Pipeline checks

- `Polygraph` (free ext, min 4.2) shows poly, triangle and vertex counts and LOD stats; `len(mesh.loop_triangles)` in a script does the same without an add-on.
- A shipped project must not need a paid add-on to open: bake or apply what the add-on made, keep the `.blend` of the source, and list every add-on used in the project README.
