---
name: blender-addons
description: "Which Blender add-ons and extensions to use per task, free and paid, with Blender 5.x compatibility notes: modelling and hard surface, retopology, UV packing, texturing, rigging and animation, terrain and scatter, trees, toon and NPR, import and export, pipeline tools; how to install from the Extensions platform or a zip, enable them from bpy, and check compatibility before recommending one. Use when the owner asks for a tool, or a task would be much faster with one."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Add-ons and extensions (Blender 5.3)

Which tool for which task, what it costs, whether it runs on 5.3, how to install it. Data in the catalogues was read on 2026-12-17; prices and versions move, so re-check the page before you quote.

## Rules

1. **Built-in first.** Rigify, Node Wrangler, Pose Library, glTF, FBX, BVH, SVG and UV Layout ship with 5.3; Boolean, Bevel, Displace, Decimate, Quadriflow and Pack Islands are core; Scatter on Surface, Array and Smooth by Angle are bundled node groups. Name the built-in alternative in every recommendation.
2. **Free before paid; the Extensions platform before anywhere else.** Platform packages are reviewed, GPL and free. A paid add-on needs a reason the built-in or free option fails.
3. **Check 5.3 before you recommend.** Platform: `blender_version_min` / `max` from the synced index (`references/install.md`). Paid: the product page's Blender Version field. A page that ends at 5.2 is "not confirmed for 5.3": say so and name the fallback.
4. **Never buy or install without the owner's word.** Give name, price, what it replaces, licence and the 5.3 status, then wait.
5. **An add-on is arbitrary Python with the owner's rights.** Read the `permissions` field (475 extensions ask for files, 49 for network). Download zips into their own empty folder and read them before installing. Never run vendor `.exe` installers.
6. **Test in a throw-away profile**: set `BLENDER_USER_RESOURCES` to a temp folder and use `--factory-startup`; the CLI changes preferences otherwise.
7. **A shipped project must not need a paid add-on to open.** Bake or apply what the add-on made, keep the source `.blend`, list every add-on used in the project README.
8. **One add-on per problem.** Remove what you tried and did not keep.

## Routing

| Task | Load |
|---|---|
| Modelling, hard surface, booleans, retopology, UV packing, texel density, mesh checks, LODs | `references/catalogue-modelling-uv.md` |
| Terrain, scatter, trees, sky and HDRI, asset browsers, humans, physics, cities | `references/catalogue-world-assets.md` |
| Rigging, retargeting, texturing, low-poly / retro / toon tools, import and export, batch export | `references/catalogue-rig-texture-pipeline.md` |
| Install, enable, update, remove (GUI, CLI, bpy), compatibility check, permissions, safety | `references/install.md` |

## Teach

How to judge an add-on, one line each:

- **Maintained**: latest version date and a changelog that mentions 5.x.
- **Fits 5.3**: min and max version, read from the platform index or the product page, dated.
- **Costs**: price, tiers, licence (GPL vs a vendor licence) and whether a free tier or built-in does the job.
- **Safe**: platform-reviewed or not, `permissions`, source readable.

## Do

1. Restate the task as a need ("pack 40 UV islands tightly") and try the built-in first (name it).
2. Look the candidates up in the catalogue; verify the 5.3 status for the ones you will recommend.
3. Present at most three options: free, best value, paid premium; each with price, 5.3 status, built-in alternative and link.
4. On approval, install through the platform (GUI or `blender --online-mode --command extension install --enable <id>`), enable, run one smoke test, then continue the task.
5. Record the add-on and version in the project notes.

## Learn more

- Blender Extensions platform: https://extensions.blender.org (search, versions, permissions, licences).
- Manual, Get Extensions: https://docs.blender.org/manual/en/latest/editors/preferences/extensions.html and the Extensions command line: https://docs.blender.org/manual/en/latest/advanced/command_line/extension_arguments.html.
- *This Free Blender Add-on Builds Entire Landscapes*, My Quick Path, https://www.youtube.com/watch?v=tq7RUAokDVM (free, beginner, A.N.T. Landscape install and use, 2026-09).
