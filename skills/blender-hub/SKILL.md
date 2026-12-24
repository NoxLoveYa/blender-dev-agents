---
name: blender-hub
description: "Start here for any Blender question or task (teach, model, UV, texture, rig, animate, render, geometry nodes, terrain, props, buildings, bpy scripts, headless runs, export to Godot, Roblox, Unity or Unreal) in any style (low-poly, PS1 / PS2, anime / toon, hand-painted, cartoon, realistic, voxel). Maps the request to target (render or game), style, object and task, and names the skills to load by ID."
metadata:
  blender-dev-agents: true
---

# Blender hub (router)

Routes only. Load skills by ID, four at most at a time, `references/` files only when needed.

## Target: render or game (ask when unclear)

- **render**: film, short, trailer or still, shown from Blender. No tri target; live modifiers, procedural and
  Cycles-only shaders, control rigs, live physics.
- **game** (name the engine; none yet: neutral GLB + FBX, say so once): target ranges, applied modifiers, baked shaders, deform-only rigs, baked physics, export.
- Render vs game table, 15-step conversion: `blender-export/references/render-vs-game.md`.
- Style budgets are usual ranges, never caps. Only an "engine limit" is hard: warn, offer split, LOD or bake.

## Rule order (all skills)

1. Fixed: engine limits, Blender facts, licences, safety. 2. The owner's words. 3. Their reference or approved model. 4. The style's usual
choices. 5. Examples and measured numbers.

Art rules ("never", "always", ratios, counts) are levels 4 and 5: use them to find mistakes, not to overrule the request. A listed fault is a fault
only when nobody asked for it. Joins between parts, any style: `blender-style-lexicon/references/joins.md`.

## Load order

Style named: `blender-style-lexicon` + the object's matrix file, then the family skill; then object and task
skills; `blender-scripting` before any build; `blender-export` last (game only).

## Style words -> id -> family skill

| Words | id | Family |
|---|---|---|
| PS1, PSX, Silent Hill, Crash, FF7, "retro 90s" | psx | `blender-style-retro` |
| N64, Mario 64, Ocarina | n64 | retro |
| PS2, MGS3, Shadow of the Colossus | ps2 | retro: `blender-style-retro/references/ps2.md` |
| Dreamcast, GameCube, Jet Set Radio | dc-gc | retro |
| Mega Man Legends, anime low poly | lowpoly-anime | retro |
| "retro" alone | ask: psx, n64 or ps2? | retro |
| low poly, Kenney, Synty, flat shaded | lowpoly | `blender-style-lowpoly` |
| voxel, Minecraft, blocky | voxel | lowpoly |
| pixel art 3D, HD-2D, Octopath | pixel-3d | lowpoly: `blender-style-lowpoly/references/pixel-3d.md`, `blender-style-lowpoly/references/hd-2d.md` |
| anime, cel-shaded, Genshin-like | anime | `blender-style-toon` |
| toon, Wind Waker, Fortnite, NPR | toon | toon |
| Ghibli, Ni no Kuni, painterly | ghibli | toon |
| Spider-Verse, halftone, 2D look | spiderverse | toon |
| hand-painted, WoW, Sea of Thieves | handpainted | `blender-style-stylized` |
| Pixar, cartoon, stylized | cartoon | stylized |
| clay, claymation | clay | stylized |
| realistic, AAA, PBR | realistic-game | `blender-style-realistic` |
| photoreal, archviz | photoreal | realistic |

## Object words -> object skill (+ matrix `blender-style-lexicon/references/<id>.md`)

| Words | id | Skill |
|---|---|---|
| character, NPC, creature, clothing | character | `blender-characters` |
| weapon, sword, crate, furniture, car, vehicle | prop | `blender-props` |
| house, castle, dungeon, interior | building | `blender-architecture` |
| tree, bush, grass, flower | vegetation | `blender-vegetation` |
| rock, cliff | rock | `blender-environment` |
| mountain, island, canyon, landscape, ground | terrain | `blender-terrain` |
| river, lake, ocean, water | water | `blender-environment` |
| sky, cloud, fog, HDRI | sky | `blender-environment`, `blender-asset-libraries` |

Whole scene: `blender-environment`.

## Task words -> skill

| Task | Skill |
|---|---|
| beginner, interface, hotkeys, first course | `blender-basics` |
| modelling, topology, modifiers, sculpt | `blender-modeling` |
| UV, material, texture, bake | `blender-uv-texturing` |
| rig, weights, shape keys, Rigify, Mixamo | `blender-rigging`, `blender-rigging/references/rig-routes.md` |
| anime head or face looks wrong, face proportions | `blender-style-toon/references/anime-head.md` |
| shoes, boots, sneakers, heels; shoes look bulky or short | `blender-characters/references/shoes.md` |
| facial expressions, smile, grin, talking | `blender-characters/references/eyes-mouth.md` (mouth width check) |
| animation, walk cycle, NLA, camera move, prop in hand, Mixamo, mocap | `blender-animation` |
| jiggle, skin impact, ripple, spring bones, cloth, cape, physics, rigid body, bake sim | `blender-simulation` |
| render (also "render this animation"), too slow, noise, flicker, Eevee, Cycles, light, camera, colour | `blender-render` (Cycles: ask first, its rule 3); HDRI: `blender-asset-libraries/references/hdri-lighting.md` |
| geometry nodes, procedural, scatter | `blender-geometry-nodes` |
| headless, bpy, script | `blender-scripting` |
| old tutorial or script breaks | `blender-scripting/references/api-changes.md`, `blender-render/references/changes-4x-to-53.md` |
| export, glTF, FBX, LOD | `blender-export`, `blender-export/references/verify.md` |
| add-on, extension | `blender-addons` |
| downloads, HDRI, licences | `blender-asset-libraries` |

Engines and web: `blender-export`. A project's own asset-pipeline skill wins on engine contracts. A PS1 / Y2K-anime low-poly character: `lowpoly-character`, `blender-character-pipeline`, then
`character-to-godot` or `character-to-roblox`; they win over the general skills.

**Rebuild a character from screenshots or concept art ("1:1"):** the same two skills; before the blockout read
`lowpoly-character/references/match-screenshots.md` and `lowpoly-character/references/anatomy-depth.md`.

**Fix, split, make game-ready or re-dress a supplied character; another character on the same body:**
`lowpoly-character/references/fix-and-redress.md` first, then `blender-character-pipeline`, `blender-rigging`, `blender-export`.

Example, "a PS1 tree for Godot": game, psx, vegetation -> lexicon, `blender-style-retro`, `blender-vegetation`,
`blender-scripting`, `blender-export`.

Transcripts: `~/.config/opencode/blender-transcripts/` (`index.md`).
