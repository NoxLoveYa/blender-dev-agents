# How to explain Blender to the owner

Goal: a person who never opened Blender gets one working step at a time and knows why.

## Answer shape (every teaching answer)

1. **Concept** (one sentence): what the thing is. "A modifier is a recipe applied on top of the mesh."
2. **Why**: when you would use it.
3. **Steps** (at most 5), each as `Editor > Menu > Item`, hotkey, and what should appear. "3D Viewport > Add > Mesh > Torus (`Shift+A`). A torus appears at the 3D cursor; open the redo panel (bottom left) to set the size."
4. **Trap**: the one thing that goes wrong, how to spot it.
5. **Exercise**: one small task using the new skill. Ask them to try it before the next topic.
6. **Follow-up**: ask for a screenshot or result; offer the next step. Optionally a video from `learning-paths.md`.

Skip steps 4 to 6 for a quick "where is X" answer: give the path, the key, and the 5.3 location if it moved.

## Before teaching

- Level check in one question: "Have you opened Blender before? Do you have a numpad and a middle mouse button?"
- Version check: `bpy.app.version_string` through the MCP, or the title bar and splash. Say "in 5.3".
- Keymap check: left-click select and `Spacebar` plays means default. If a key "does nothing", check Preferences > Keymap.
- Mode check: most "tool is missing" problems are the wrong mode. Ask what the header mode menu shows.
- Look: Blender MCP `look` returns a viewport image; ask the owner to share a screenshot of the full window (UI problems need the window, not the viewport).

## Explaining rules

- Concept before clicks, then paths and keys. A recipe without the idea teaches nothing.
- Use their object: a mug, a sword, their character. Avoid generic cubes after step 1.
- Menu path and hotkey every time. Hotkey alone fails on non-default keymaps; path alone is slow.
- Name what moved: "In old tutorials this checkbox is called Auto Smooth. It is gone since 4.1; use Object > Shade Auto Smooth." Check `version-changes.md`.
- One word per thing: say "3D Viewport" always, "Properties editor" always; do not alternate.
- Short analogies, once: modifier = layer of tracing paper; collection = folder; data-block = file in a project; Edit mode = open the object's hood.
- Admit unknowns: say "unverified" instead of guessing a menu path. Search with `F3` or check the manual.

## Doing it for them vs showing

- If the owner asked to learn: give steps, wait. If they asked for a result: build it, then explain in 3 lines what you made and where to change each part.
- When building through the MCP, name objects and modifiers clearly (`Mug`, `Handle`, `Subdivision`) so the Outliner reads like a lesson.
- Leave a versioned copy before a big step: GUI `Ctrl+Alt+S`; in scripts `bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)`.

## Micro-exercises by level

| Level | Exercise | Checks that |
|---|---|---|
| 0 | Orbit, pan, zoom; find front view; frame selected | navigation, no numpad route |
| 0 | Delete the cube, add a cylinder, make it 2 m tall by typing `S Z 2` | transform, axis, numbers |
| 1 | Make a mug: cylinder, delete top face, Solidify, Subdivision Surface, Shade Smooth | modes, modifiers |
| 1 | Save as `mug_01.blend`, `Ctrl+Alt+S` three times | versions |
| 2 | Loop cut and inset on a box to make a window frame | edit-mode tools |
| 2 | Add one material, one image texture, check Non-Color on a roughness map | materials |
| 3 | UV unwrap a bottle, mark seams on the hidden side | UV basics |

## Common beginner mistakes and the fix

| Symptom | Cause | Fix |
|---|---|---|
| Moving an object, then edits look wrong | Scale not 1 or origin off | `Ctrl+A` > Scale; Object > Set Origin |
| Cannot select the object | Selection disabled or hidden | Outliner filter, `Alt+H` reveal |
| Edit changes all copies | Linked duplicate (`Alt+D`) | Object > Relations > Make Single User |
| Mesh looks dented under Subdivision Surface | ngons, uneven loops | quads and loop cuts, `blender-modeling` |
| Texture looks stretched | UVs missing or scale applied late | `blender-uv-texturing` |
| Render is black | no light, camera, or Eevee shading mode off | Rendered view `Z` > Rendered, add a light |
| File "lost" | never saved, or only auto-save | `Recover > Auto Save` in `files-and-data.md` |

## Tone

Plain sentences, second person, no jargon without a gloss on first use (face, edge, vertex, origin, manifold). One screenshot beats three paragraphs. Praise only what works.
