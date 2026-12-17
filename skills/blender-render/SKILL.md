---
name: blender-render
description: "Rendering in Blender 5.3: Eevee, Cycles and Workbench settings with preview and final presets, GPU setup (OptiX, HIP, oneAPI, Metal), samples, denoising, light paths, colour management (AgX, Standard, Filmic, looks, exposure), lighting rigs and the world, cameras and lenses, the compositor, output formats and batch renders, turntables and review renders, and render-time budgets. Use for any render, lighting, camera or colour question, and before any final or review render."
metadata:
  opencode/autoinvoke: false
---

# Render, lighting and colour

Style presets live in the style skills; HDRI libraries in `blender-asset-libraries`; scripting habits in `blender-scripting`. Checked in headless Blender 5.3.1 unless marked (unverified).

## Rules

1. **Pick the engine by goal.** Workbench: review views, thumbnails. EEVEE: games, stylised, toon, approximate bounce light. Cycles: photoreal, glass, caustics, true GI. Ids: `BLENDER_WORKBENCH`, `BLENDER_EEVEE`, `CYCLES` (`BLENDER_EEVEE_NEXT` is rejected in 5.x).
2. **GPU first (Cycles).** `compute_device_type`, `refresh_devices()`, enable matching devices, `scene.cycles.device = 'GPU'`: in every script, `--factory-startup` keeps no preferences (`references/cycles.md`).
3. **Set samples yourself.** Cycles ships 4096 final / 1024 preview. Start: preview 32, final 256 (adaptive 0.01, denoise on). EEVEE: 16 preview, 64 to 128 final.
4. **Turn on `cycles.denoising_use_gpu`** (default False): OIDN on the CPU added 2.6 s to a 1.5 s 1080p GPU frame.
5. **View transform per style.** AgX (default): photoreal. Khronos PBR Neutral: product colours stay true. Standard: toon, pixel, low-poly, hand-painted (painted colours unchanged). Filmic is deprecated. Looks belong to one view: read `look` back after switching.
6. **Compositor changed in 5.x.** No `scene.node_tree`, no Composite node. 5.3 uses the effects stack (`scene.compositor_effects`); `scene.compositing_node_group` works but is deprecated (6.0). See `references/compositor.md`.
7. **`image_settings.media_type` before `file_format`** (5.0), or the format is rejected.
8. **A review or turntable render restores every setting it touched** and deletes its temporary camera (`references/workbench-and-review.md`).
9. **Headless: `-o` goes after the .blend** (the file load resets the output path), and `--python-exit-code N` goes before `-P`/`--python-expr` (`references/output-and-batch.md`).
10. **A render proves the settings ran, not that the look is right:** `look` at it and say what you did not check.

## Routing

| Task | Load |
|---|---|
| Eevee: samples, raytracing, Fast GI, shadows, volumes, motion blur | `references/eevee.md` |
| Cycles: GPU setup, samples, denoisers, light paths, timings | `references/cycles.md` |
| Workbench, review renders, ortho views, wireframe pass | `references/workbench-and-review.md` |
| Colour: views, looks, exposure, working space, texture spaces | `references/colour-management.md` |
| Lights, world, HDRI, sky, light linking, shadow catcher | `references/lighting.md` |
| Camera: lens, framing, DoF, ortho, iso angles, tracking | `references/camera.md` |
| Compositor: effects stack, bloom, nodes, passes, File Output | `references/compositor.md` |
| Ready-made preset dicts per purpose and per style | `references/presets.md` |
| Formats, CLI renders, batch, turntable, movies, time budgets | `references/output-and-batch.md` |
| Old tutorial or script fails: 4.2 to 5.3 render changes | `references/changes-4x-to-53.md` |

## Teach

- Eevee rasterises and approximates bounce light; Cycles traces light paths and converges with samples; Workbench draws without lights.
- The view transform converts scene-linear light to the screen and changes every colour: pick it before judging a render.
- Noise is fixed by samples plus a denoiser; shape and colour by lights, materials and camera.

## Do

1. `get_scene_info(fields=["settings"])` (engine, camera, resolution); say what you found.
2. Apply a preset from `references/presets.md` with `apply()`; read key values back.
3. Preview small (Workbench or Eevee 16 samples), `look`, fix lights and framing first.
4. Final render: one GPU render at a time, headless if longer than a minute, to a new path (never over the owner's renders).
5. `look(image="Render Result")` or open the PNG; report time, samples, size, view transform.
6. Restore the owner's settings if the scene was theirs.

## Learn more

- Scene Effects, Blender 5.3 manual: https://docs.blender.org/manual/en/5.3/compositing/scene_effects.html (doc, free)
- New Compositor and Effects Tab in Blender 5.3!, Ryan King Art: https://www.youtube.com/watch?v=wprKPpSoz8s (video, beginner, free)
- Blender 4.2! New tone mapping, the Khronos PBR Neutral Tone Mapper, Christopher 3D: https://www.youtube.com/watch?v=iQ3m0CfuSmg (video, beginner, free)
- Render in the Blender Terminal in less than 5 minutes, Spencer Magnusson: https://www.youtube.com/watch?v=6RjCaf9noXo (video, beginner, free)
