# The Blender Guru donut (5.0 edition) as the first course

Free, English, by Andrew Price (Blender Guru). Re-made for every major version; this one was filmed in Blender 5.0 and works unchanged in 5.3 for everything below. Eight videos, about 4 h 19 min together. Playlist: `https://www.youtube.com/playlist?list=PLjEaoINr3zgGUwGwXlj9kBe7TrVWNjkyv`. Course page with the shortcut cheat sheet, "Unstuck Yourself" guide and the cup reference image: `https://www.blenderguru.com/posts/blender-donut-v5-tutorial`. One long video of the same course (4 h 19 min): `https://www.youtube.com/watch?v=z-Xl9tGqH14`.

Pass the owner: the link, "do one part per sitting", and the homework at the end of parts 2 and 3. Use the table to see what a stuck owner is on, and which verified Blender fact to give.

| Part | Video (length) | Chapters (from the video) | What the owner learns | Agent help for this part |
|---|---|---|---|---|
| 1 The basics | `-tbSCMbJA6o` (28:30) | Intro, Download and install, Navigation, Adding objects, Shade Smooth, Creating a coffee mug, Move tool, Edit mode, Different select options, Delete face, Introduction to modifiers, Subsurf modifier, Loop cuts, Inset tool, Save | Interface, orbit/pan/zoom, delete cube (`X`), `Shift+A` > Mesh > Torus, size and segments in the redo panel, Shade Smooth, `G` and axis keys, `Tab` edit mode, `3` face select, `X` delete faces, modifiers, `Ctrl+R`, `I` | `ui-and-navigation.md`, Preferences for no-MMB. Torus values the course uses: major radius about 0.1 m, about 48 and 18 segments (single source) |
| 2 Basic modelling | `K1UyEdmSttQ` (30:51) | Importance of reference, Adding a reference image, Modelling the large forms, The bottom lip, Modelling the handle, Joining the handle into itself, Fixing shading artifacts, Adding polish, Homework | Reference images, blocking forms, extrude, bridge, normals problems | `blender-modeling` (`edit-tools`, `shading-and-normals`). Shading artifacts = see Smooth by Angle and ngons |
| 3 Organic modelling | `9OA2asQdi_U` (31:23) | Naming objects, Choosing the right technique, Duplicating an object, Selecting half the donut, Unstuck guide, Adding thickness, Adding randomness, Runoff droplets, The Shrinkwrap modifier, Thickness variation, Inflate/Deflate brush, Homework (a plate) | Icing as a duplicate with Solidify, proportional editing, Shrinkwrap, first sculpt brush | `blender-modeling/references/modifiers.md` (Shrinkwrap), `blender-modeling/references/sculpting.md` |
| 4 Materials | `5Xlu2zwbJd0` (33:33) | Model the plate, Using a lattice to make the donut lumpy, First render, Controlling the camera, Using raytracing, Render view mode, Basic materials, SSS, Adding the table | Lattice modifier, render basics, Principled BSDF colour, roughness, subsurface | `blender-render` (renders), `blender-uv-texturing/references/shader-nodes-pbr.md` |
| 5 Texturing | `h30ZJQrb4s8` (31:54) | (chapter list not read; the 4.0 edition's texturing part covered image textures on the table, roughness and normal maps, texture painting) | PBR maps and colour spaces (inferred) | `blender-uv-texturing/references/shader-nodes-pbr.md`, `blender-uv-texturing/references/texture-painting.md` |
| 6 UV unwrapping | `yxAqN8TzFbo` (33:46) | Apply base texture, Separating handle island, UV unwrapping the rest of the mug, Creating straight lines, Installing the Mio3 UV extension, Gridify, Matching texel density, Workflow-dependent UVs, Improving shader, Tweaking a colour texture, Creating coffee foam, Learn more | seams, islands, texel density, installing an extension | `blender-uv-texturing/references/uv-unwrap.md`, `blender-uv-texturing/references/packing-texel-density.md`, extension install in `preferences.md` |
| 7 Scattering | `_-QsGTL7pS0` (36:44) | "How to Scatter in Blender 5.0" (chapters not read; sprinkles per the course blurb) | scattering instances (inferred) | `blender-geometry-nodes` |
| 8 Lighting and rendering (finale) | `WobATxh3i-g` (32:57) | "The Basics of Lighting and Rendering" (chapters not read) | lights, camera, render settings (inferred) | `blender-render` |

Video IDs are YouTube `watch?v=` values. Parts 5, 7 and 8 chapter lists were not read.

## How to run it

1. Ask: "Which part are you on, and what does your screen show?" Ask for a screenshot (Blender MCP `look`) if they are stuck.
2. Teach only the current chapter. The course already explains; the agent fixes breakage and answers "where is it in 5.3".
3. Most common blockers in part 1 and 2: no middle mouse (enable Emulate 3 Button Mouse), no numpad (`` ` `` pie), mesh looks faceted (Shade Smooth), `Ctrl+R` loop cut not appearing (cursor over a face of the mesh in Edit mode), mug opening deleted wrong faces (face select mode `3`).
4. Save versions: `Ctrl+Alt+S` after each part (matches the course's save-with-number habit; see `files-and-data.md`).
5. The course uses Poliigon texture downloads (free donut set at `https://poliigon.com/donut`); any CC0 PBR set works. Poly Haven is a free alternative.
6. After the finale, route by goal: low-poly game assets, characters or environments go to the style skills; the homework plate and mug are good candidates to unwrap and bake.

## Differences from the 4.0 edition

The 5.0 course builds the **mug first** as a stepping stone (part 1 to 2), then icing with Shrinkwrap, then a plate and lattice. The 4.0 course (`https://www.blenderguru.com/posts/blender-4-beginner-donut-tutorial`) puts the donut torus first, then sculpts, shades with Poliigon textures, adds geometry-node sprinkles and fly navigation. Both teach the same basics; prefer 5.0 for 5.3.

## Check yourself exercises (after each part)

| After part | Exercise |
|---|---|
| 1 | Make a mug from a cylinder with Solidify and Subdivision Surface, no ngons on the rim |
| 2 | Model a teapot spout joined into the body; fix shading with Smooth by Angle |
| 3 | Make a puddle of icing on a plate using Shrinkwrap with an offset |
| 4 | Three materials on one scene: glossy ceramic, rough wood, subsurface wax |
| 6 | Unwrap a bottle, match texel density between body and cap (check with `uv.average_islands_scale`) |
