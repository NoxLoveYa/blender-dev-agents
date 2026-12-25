---
name: blender-render
description: "Rendering in Blender 5.3: Eevee, Cycles and Workbench settings, Eevee and Workbench presets, choosing Cycles settings (quick test, own preset, guidance), rendering an animation, slow renders, noise and flicker, GPU setup (OptiX, HIP, oneAPI, Metal), samples, denoising, light paths, colour management (AgX, Standard, Filmic, looks, exposure), lighting rigs and the world, cameras and lenses, the compositor, output formats and batch renders, turntables, review renders, render-time budgets. Use for any render, lighting, camera or colour question, and before any final or review render."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Render, lighting and colour

Shader setups: `blender-npr`, `blender-retro-render`, `blender-lookdev`; HDRI recipes in `blender-asset-libraries/references/hdri-lighting.md`; script traps in `blender-scripting/references/api-changes.md`. Checked in headless Blender 5.3.1 unless marked (unverified).

Target: render-only looks (Shader to RGB, light nodes, Cycles-only nodes) stay in Blender; a game bakes or rebuilds them in the engine.

## Rules

1. **Pick the engine by goal.** Workbench: review views, thumbnails. EEVEE: games, stylised, toon, approximate bounce light. Cycles: photoreal, glass, caustics, true GI. Ids: `BLENDER_WORKBENCH`, `BLENDER_EEVEE`, `CYCLES` (`BLENDER_EEVEE_NEXT` is rejected in 5.x).
2. **GPU first (Cycles).** `compute_device_type`, `refresh_devices()`, enable matching devices, `scene.cycles.device = 'GPU'`: in every script, `--factory-startup` keeps no preferences (`references/cycles.md`).
3. **Cycles: ask first, once, in one message:** optimise the settings with a quick test, their own preset, or guidance. No preference: `CYCLES_DEFAULT`, Blender's own preset (`references/cycles.md`). EEVEE: 16 preview, 64 to 128 final.
   **Animation: decide about flicker before the long render** and say how (`references/flicker.md`). A filter add-on is only a suggestion: use it if the user says yes for this project.
4. **OIDN runs on the CPU until `cycles.denoising_use_gpu` is on** (default False): that added 2.6 s to a 1.5 s 1080p GPU frame. On costs VRAM.
5. **View transform.** AgX (default): photoreal. Khronos PBR Neutral: product colours stay true. Standard: toon, pixel, low-poly, hand-painted (painted colours unchanged). Filmic is legacy (still assignable). Looks belong to one view: read `look` back after switching.
6. **Compositor changed in 5.x:** no `scene.node_tree`, no Composite node; use `scene.compositor_effects` (`references/compositor.md`).
7. **`image_settings.media_type` before `file_format`** (5.0).
8. **A review or turntable render restores every setting it touched** and deletes its temporary camera (`references/workbench-and-review.md`).
9. **Headless: `-o` goes after the .blend** (the file load resets the output path), and `--python-exit-code N` goes before `-P`/`--python-expr` (`references/output-and-batch.md`).
10. **A render proves the settings ran, not that the look is right:** open the image and say what you did not check.
11. **Final renders:** headless when longer than a minute, to a new path, never over the owner's renders.

## Routing

| Task | Load |
|---|---|
| Eevee: samples, raytracing, Fast GI, volumes, motion blur | `references/eevee.md` |
| Eevee ray tracing choices, shadows, light probes | `references/eevee-shadows-probes.md` |
| Cycles: what to ask, guidance, quick test, hints, GPU setup, every setting | `references/cycles.md` |
| Cycles too slow, weak PC, noise | `references/cycles.md`, Quick test |
| Animation in Cycles, flicker | `references/flicker.md` |
| Workbench, review renders, ortho views, wireframe pass | `references/workbench-and-review.md` |
| Colour: views, looks, exposure, working space, texture spaces | `references/colour-management.md` |
| Lights, world, HDRI, sky, light linking, shadow catcher | `references/lighting.md` |
| Camera: lens, framing, DoF, ortho, iso angles, tracking | `references/camera.md` |
| Compositor: effects stack, bloom, nodes, passes, File Output | `references/compositor.md` |
| Scene Effects operators, order, toggles | `references/scene-effects.md` |
| Preset dicts (Eevee, Workbench, Cycles), `quick_test` script, engine and view per kind of shading | `references/presets.md` |
| Judge a model from renders: silhouette, value, line-up, compare sheets, feedback to numbers | `references/review-renders.md` |
| Formats, CLI renders, batch, pause and resume, turntable, movies, time budgets | `references/output-and-batch.md` |
| Old tutorial or script fails: 4.2 to 5.3 render changes | `references/changes-4x-to-53.md` |

## Learn more

- Scene Effects, Blender 5.3 manual: https://docs.blender.org/manual/en/5.3/compositing/scene_effects.html (doc, free)
- New Compositor and Effects Tab in Blender 5.3!, Ryan King Art: https://www.youtube.com/watch?v=wprKPpSoz8s (video, beginner, free)
- Render in the Blender Terminal in less than 5 minutes, Spencer Magnusson: https://www.youtube.com/watch?v=6RjCaf9noXo (video, beginner, free)
