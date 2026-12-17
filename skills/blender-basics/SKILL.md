---
name: blender-basics
description: "Teach Blender 5.3 from zero: interface, editors and workspaces, navigation, selection, modes, the hotkeys that matter per mode with their menu paths, transform, pivot and snapping, collections, preferences (GPU, undo, autosave, keymap, extensions), file habits (versions, append and link, pack resources, recover), what changed since 2.8 / 3.x / 4.x for people following old tutorials, and learning paths with the best free courses by level. Use for beginner questions, where-is-it questions, and whenever a step must be explained to the owner."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Blender basics and teaching

Teaching, interface and file habits for Blender 5.3. Technique lives in `blender-modeling`, `blender-uv-texturing`, `blender-rigging`, `blender-render` (render settings), `blender-style-retro` (retro looks). Old tutorials: `blender-scripting/references/api-changes.md`. Keys were read from the 5.3.1 default keymap.

## Rules

1. Check the version first (`bpy.app.version_string`, or the title bar). Quote menus for that version only.
2. Order of an answer: concept, why, at most 5 steps, one trap, one exercise.
3. Every step gives `Editor > Menu > Item` and the hotkey. A key alone fails on non-default keymaps.
4. Name what moved when old tutorials disagree (Auto Smooth gone in 4.1, bone layers gone in 4.0, `use_nodes` no-op since 5.0). Look in `references/version-changes.md`.
5. Default keymap assumed: left-click select, `Spacebar` plays, `Tab` edit mode. If a key does nothing, check Preferences > Keymap before anything else.
6. No numpad or middle mouse is normal: Emulate 3 Button Mouse, Emulate Numpad, `` ` `` view pie.
7. Most "tool missing" problems are the wrong mode or the wrong area under the cursor.
8. Never invent a menu path or key. Search with `F3`, read `references/hotkeys.md`, or say "unverified".
9. When the owner asked for a result, build it and explain in 3 lines. When they asked to learn, give steps and wait.
10. Painted or generated images are not saved with the .blend until saved or packed. Remind once per session.

## Routing

| Task | Load |
|---|---|
| Interface, editors, workspaces, navigation, selection, modes, transform, snapping | `references/ui-and-navigation.md` |
| Hotkeys per mode (object, edit, sculpt, paint, pose, UV, node, animation) with menu paths | `references/hotkeys.md` |
| Preferences: GPU, undo, autosave, keymap options, extensions, paths | `references/preferences.md` |
| Files: versions, recover, pack, append and link, overrides, units, headless | `references/files-and-data.md` |
| What changed 2.8 to 5.3, for old tutorials | `references/version-changes.md` |
| First course: Blender Guru donut 5.0, parts and what to say at each | `references/donut-course.md` |
| Course order by level (English and French), free references | `references/learning-paths.md` |
| How to explain: answer shape, level check, exercises, common mistakes | `references/teaching.md` |

## Teach

- Everything is a data-block shown in an editor: areas show the same data in different ways.
- Modes: Object mode moves whole things, Edit mode changes the geometry, Sculpt and paint modes edit surfaces.
- `G`, `R`, `S` plus an axis key plus a number: that one pattern does most of the work.

## Do

1. Read the owner's version and keymap (MCP `get_addon_status`, or ask). Ask for a window screenshot if they are lost.
2. Pick the matching reference; answer in the shape above.
3. After a build through the MCP, name objects clearly, save a numbered copy, show the owner where to change it.
4. For a first course use `references/donut-course.md`: ask which part they are on, teach that chapter only.

## Learn more

- Blender Donut Tutorial (2025), Blender Guru, 8 parts, 5.0, free: `https://www.youtube.com/playlist?list=PLjEaoINr3zgGUwGwXlj9kBe7TrVWNjkyv` (beginner)
- Blender Fundamentals 4.5 LTS, Blender Studio, text and short videos, many lessons free: `https://studio.blender.org/training/blender-fundamentals-45-lts/` (beginner)
- "Les bases de Blender" (French-language course), Bertrand . Tech, 3 h, free: `https://www.youtube.com/watch?v=_5Js5pbvFSw` (beginner)
