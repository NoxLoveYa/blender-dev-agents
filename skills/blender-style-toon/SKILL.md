---
name: blender-style-toon
description: "Anime, toon and NPR looks in Blender 5.3: cel shading (Shader to RGB, colour ramps, the 5.3 toon and material-lighting nodes), outlines (inverted hull, Line Art, Freestyle, compositor), anime head and face proportions, face normal editing and face shadows, anime hair and eyes, Ghibli-like painterly scenes, Spider-Verse-like 2D look with stepped animation, NPR foliage, and render and colour settings for NPR. Use when the owner names anime, toon, cel-shaded, NPR, Ghibli, Genshin, Guilty Gear, Wind Waker or Spider-Verse looks."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Anime, toon and NPR

Target: render uses Shader to RGB, light nodes, hull and Line Art outlines as they are; none of them exports, so a game bakes the look or rebuilds it in the engine.

Lexicon ids: `anime`, `toon`, `ghibli`, `spiderverse`. Late-90s low-poly anime is `blender-style-retro`; building the character mesh is `blender-characters`. All facts are for Blender 5.3 and checked headless unless a reference marks them (unverified).

## Rules

Blender and engine facts below are fixed. Looks, shapes, counts and ranges are the usual choice for this look, used to check the work: the owner's
words, reference and approved model win (rule order in `blender-hub`).

1. **Eevee only.** Engine `BLENDER_EEVEE`. Shader to RGB and the 5.3 light nodes do not work in Cycles (measured: flat colour and black). Cycles has only Toon BSDF.
2. **View Transform Standard**, Look None. The default AgX greys flat colour.
3. **Two or three tones with a hard step**: Color Ramp interpolation Constant, edge near 0.45 to 0.5. A Linear ramp usually stops reading as toon. Shadow colour is usually a hue shift (violet or blue); plain grey or black tends to look dirty.
4. **Pick one shading route** and say which: Shader to RGB (all of 4.x to 5.3, sees world light, lights are summed) or the 5.3 Light Evaluation chain (per-light, shadows on demand, no world light). Details in `cel-shading.md`.
5. **The look is in the normals, not the shader.** Faces and bodies get proxy-transferred custom normals before any shader tuning. More geometry rarely fixes a blotchy terminator.
6. **No self-shadow by default.** Anime games paint shadows into the texture and key one light per character. Add a Shadow Raycast or cast-shadow only where the shot needs it; set the character `visible_shadow` off.
7. **Outline = inverted hull**: Solidify thickness 0.01 to 0.04 (scene units, about 1 to 2 percent of height), Flip normals on, Material Offset 1, outline material Backface Culling on. Eevee only: in Cycles the hull renders as a solid dark mesh.
8. **Hand-drawn 2D feel = timing**: animate on twos (Stepped modifier, step 2, offset 1); never step the camera.
9. **Look at a flat-colour render** (no AgX, one key light) before adding rim, specular or texture detail.
10. **An anime head starts from measured numbers**, front, then side, then 45 degrees, bald and grey, before paint and hair: `references/anime-head.md`.

## Routing

| Task | Load |
|---|---|
| Cel shading: Shader to RGB, ramps, 5.3 Light Accumulation chain, rim, specular | `references/cel-shading.md` |
| Outlines: inverted hull, Line Art, Freestyle, compositor | `references/outlines.md` |
| **Head and face shape: proportions, profile, mouth, order of work, checks** | `references/anime-head.md` |
| Face: custom normals from a proxy, Normal Edit, face shadow map (SDF) | `references/anime-face.md` |
| Hair shapes and shine, eyes and lashes | `references/anime-hair-eyes.md` |
| Ghibli-like painterly scenes, hatching, paint shaders | `references/ghibli-painterly.md` |
| Spider-Verse-like: stepped animation, halftone, comic lines | `references/spiderverse.md` |
| NPR grass, trees, sky, painted shadows | `references/environment-npr.md` |
| Engine, colour management, light and film settings per look | `references/render-presets.md` |

## Looks at a glance

- **Genshin-like**: one flat face map or SDF, hair shine mask, painted shadows, thin hull, bright key light. Standard view.
- **Guilty Gear Xrd-like**: about 40,000 polygons per character (press coverage of the GDC 2015 talk), no normal maps, hand-tuned face shadows, lines from a dark band on each part's polygon edges, colour from painted textures, keyed limited animation. Proxy-transferred normals, vertex-colour threshold and line width are from the talk, not that article (single source). A mesh and normals job, not a shader job.
- **Ghibli-like**: cel or flat characters, painted soft backgrounds, Kuwahara or paint shader, no hard specular.
- **Spider-Verse-like**: cel plus halftone plus Line Art, on twos, offset colour planes in the compositor.
- **Wind Waker-like toon**: two tones, soft outline, bright palette, no texture noise.

## Learn more

- GDC 2015, "GuiltyGearXrd's Art Style: The X Factor Between 2D and 3D", Junya C. Motomura (Arc System Works), https://www.youtube.com/watch?v=yhGjCzxJV3E. Advanced, free. Japanese press coverage with the 40,000 figure: https://game.watch.impress.co.jp/docs/news/20150307_691725.html.
- "Smooth 3D Anime Shading For Impatient People", Noggi, https://www.youtube.com/watch?v=kU9paK3H374. Beginner to intermediate, free.
- "How Blender 5.3's New EEVEE Material Lighting Nodes Actually Work", PIX Cores, https://www.youtube.com/watch?v=HPXNHdvTWqs. Intermediate, free.
