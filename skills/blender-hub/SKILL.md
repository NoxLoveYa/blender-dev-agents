---
name: blender-hub
description: "Start here for any Blender question or task (teach, model, UV, texture, rig, animate, render, geometry nodes, terrain, trees, props, buildings, bpy scripts, the Blender MCP, headless runs, export to Godot, Roblox, Unity or Unreal) in any style (low-poly, PS1 / PS2, anime / toon, hand-painted, cartoon, realistic, voxel). Maps the request to a target (render or game), style, object and task, and names the skills to load next; they load by ID."
---

# Blender hub (router)

Routes only (French or English words). Load skills by ID, at most four at a time, a `references/` file
only when the step needs it.

## Target: render or game (ask when unclear)

- **render**: film, short, trailer or still, shown from Blender. No tri budget; live modifiers, procedural and
  Cycles-only shaders, control rigs, live physics.
- **game** (name the engine): budgets, applied modifiers, baked shaders, deform-only rigs, baked physics, then export.
- TODO: `blender-export/references/render-vs-game.md` (checklist, not written yet).

## Load order

1. Style named: `blender-style-lexicon` + the object's matrix file, then the family skill.
2. Object, then task skills. 3. `blender-scripting` before any build. 4. `blender-export` last (game only).

## Style words -> id -> family skill

| Words | id | Family |
|---|---|---|
| PS1, PSX, Silent Hill, Crash, FF7, "rétro 90s" | psx | `blender-style-retro` |
| N64, Mario 64, Ocarina | n64 | retro |
| PS2, MGS3, Shadow of the Colossus | ps2 | retro: `blender-style-retro/references/ps2.md` |
| Dreamcast, GameCube, Jet Set Radio | dc-gc | retro |
| Mega Man Legends, anime low poly | lowpoly-anime | retro |
| "rétro" alone | ask: psx, n64 or ps2? | retro |
| low poly, Kenney, Synty, flat shaded | lowpoly | `blender-style-lowpoly` |
| voxel, Minecraft, blocky | voxel | lowpoly |
| pixel art 3D, HD-2D, Octopath | pixel-3d | lowpoly: `blender-style-lowpoly/references/pixel-3d.md`, `hd-2d.md` |
| anime, cel-shaded, Genshin-like | anime | `blender-style-toon` |
| toon, Wind Waker, Fortnite, NPR | toon | toon |
| Ghibli, Ni no Kuni, painterly | ghibli | toon |
| Spider-Verse, halftone, 2D look | spiderverse | toon |
| hand-painted, WoW, Sea of Thieves | handpainted | `blender-style-stylized` |
| Pixar, cartoon, stylisé | cartoon | stylized |
| clay, claymation, pâte à modeler | clay | stylized |
| réaliste, realistic, AAA, PBR | realistic-game | `blender-style-realistic` |
| photoreal, photoréaliste, archviz | photoreal | realistic |

## Object words -> object skill (+ matrix `blender-style-lexicon/references/<id>.md`)

| Words | id | Skill |
|---|---|---|
| personnage, character, NPC, creature, clothing | character | `blender-characters` |
| arme, sword, crate, meuble, voiture, vehicle | prop | `blender-props` |
| maison, house, castle, dungeon, interior | building | `blender-architecture` |
| arbre, tree, bush, grass, herbe, flower | vegetation | `blender-vegetation` |
| rocher, rock, cliff, falaise | rock | `blender-environment` |
| montagne, island, canyon, landscape, sol | terrain | `blender-terrain` |
| rivière, lake, ocean, eau, water | water | `blender-environment` |
| ciel, sky, cloud, fog, HDRI | sky | `blender-environment`, `blender-asset-libraries` |

Whole scene: `blender-environment`.

## Task words -> skill

| Task | Skill |
|---|---|
| beginner, interface, hotkeys, first course | `blender-basics`, `blender-basics/references/donut-course.md` |
| modelling, topology, modifiers, sculpt | `blender-modeling` |
| UV, material, texture, bake | `blender-uv-texturing`, `blender-uv-texturing/references/pixel-textures.md` |
| rig, weights, shape keys, Rigify, Mixamo | `blender-rigging`, `blender-rigging/references/rig-routes.md` |
| animation, walk cycle, NLA, game clips | `blender-animation`, `blender-animation/references/game-export.md` |
| render, Eevee, Cycles, light, camera, colour | `blender-render`; HDRI: `blender-asset-libraries/references/hdri-lighting.md` |
| geometry nodes, procedural, scatter | `blender-geometry-nodes` |
| MCP, headless, bpy, script | `blender-scripting` |
| old tutorial or script breaks | `blender-scripting/references/api-changes.md`, `blender-render/references/changes-4x-to-53.md` |
| export, glTF, FBX, LOD | `blender-export`, `blender-export/references/verify.md` |
| add-on, extension | `blender-addons` |
| downloads, HDRI, licences | `blender-asset-libraries` |

Engines (Godot, Roblox, Unity, Unreal, web): `blender-export`. A project's own asset-pipeline skill wins on engine
contracts.

A PS1 / Y2K-anime low-poly character: `lowpoly-character`, `blender-character-pipeline`, then `character-to-godot` or
`character-to-roblox`; they win over the general skills.

## Examples

- "un arbre PS1 pour Godot": game, psx, vegetation -> lexicon (`vegetation.md`), `blender-style-retro`,
  `blender-vegetation`, `blender-scripting`; then `blender-export`.
- "court métrage toon": render, toon -> `blender-style-toon`, `blender-animation`, `blender-render`.

Sources: `SOURCES.md`. Transcripts: `~/.config/opencode/blender-transcripts/` (`index.md`, grep).
