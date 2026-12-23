---
name: blender-style-stylized
description: "Stylized 3D looks: hand-painted (WoW, Sea of Thieves or League of Legends-like: painted diffuse with light baked in, chunky shapes), Pixar or DreamWorks-like cartoon (shape language, exaggerated sculpted forms, stylized PBR) and claymation (clay surface, fingerprints, stop-motion timing). Use when the owner asks for stylized, hand-painted, cartoon, Pixar-like or clay looks."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Stylized: hand-painted, cartoon, clay

Lexicon ids: `handpainted`, `cartoon`, `clay`. Flat cel looks (anime, Wind Waker) are `blender-style-toon`; low-poly flat looks are `blender-style-lowpoly`. Facts are for Blender 5.3 and checked headless unless a reference marks them (unverified).

## Rules

Blender and engine facts below are fixed. Looks, shapes, counts and ranges are the usual choice for this look, used to check the work: the owner's
words, reference and approved model win (rule order in `blender-hub`).

1. **Say which look**, then follow its rules; they conflict. Hand-painted bakes light into the texture; cartoon keeps real lighting and sculpted volume; clay relies on bump and soft light.
2. **Silhouette and shape first.** Every look is read from the outline: big simple forms, a few exaggerated ones, every edge placed on purpose.
3. **Hand-painted**: the painted diffuse carries the light (AO, top-down lights, edge highlights, warm lights and cool shadows). Roughness near 1, specular IOR level near 0, no normal-map detail, no photo grunge. Textures 512 to 2,048; props 256 to 512.
4. **Cartoon 3D**: sculpt the design first, retopo with even quads and few poles, then Subdivision (render level 2 to 3); no high-to-low bake needed. Shading is soft Principled with a little Subsurface; rich colour, soft three-point light.
5. **Clay** (starting values from one test render): matte (Roughness 0.6 to 0.7), Subsurface Weight 0.1 to 0.2, two bump scales (blobs about scale 6, fine grain about scale 90), soft big light. Stop-motion timing: pose and noise seed change every 2 frames.
6. **Colour management**: hand-painted tests on Standard (colour as painted); cartoon and clay look right on AgX or Khronos PBR Neutral. AgX desaturates a saturated red from 0.906 to 0.784 (measured), so compare on a test frame.
7. **No detail without a reason**: no grunge overlays, no pore normals, no uniform realistic roughness. A noisy surface reads as dirt, not paint or clay.
8. **Lineup consistency**: when several characters or props exist, review them together at the same light (Blender Studio's lesson from Sprite Fright).

## Routing

| Task | Load |
|---|---|
| Hand-painted texturing, baked light, AO, materials, painting in Blender | `references/handpainted.md` |
| Pixar or DreamWorks-like characters: sculpt, retopo, Subdivision, shading | `references/cartoon-3d.md` |
| Clay surface, fingerprints, stop-motion timing, light | `references/clay.md` |
| Shape language, proportions, silhouette review (all three looks) | `references/shape-language.md` |
| Engine, colour, light and sample settings per look | `references/render-presets.md` |

## Per-look quick settings

| Look | Engine | View | Light |
|---|---|---|---|
| Hand-painted | Eevee | Standard (or Khronos PBR Neutral) | One soft key, painted lights; optional unlit |
| Cartoon 3D | Cycles (film) or Eevee | AgX or Khronos PBR Neutral | Key, rim and fill, soft |
| Clay | Cycles | AgX | Big soft area light, low contrast |

## Learn more

- "Stylized Character Workflow", Julien Kaspar, Blender Studio, https://studio.blender.org/training/stylized-character-workflow. Intermediate; some lessons free, the rest Blender Studio membership.
- "Making WoW Style Textures / Painter, UE5 & Blender Devlog", Pete Dimitrov, https://www.youtube.com/watch?v=-HH4y1anvys. Intermediate, free.
- "Sprite Fright: Sculpting Advice", Julien Kaspar, https://studio.blender.org/blog/sprite-fright-sculpting-advice-for-production. Article, free.
