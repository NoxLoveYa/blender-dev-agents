# Shape language across stylized looks

Shape and silhouette decide whether a stylized model reads. The rules marked "convention" are common design practice, not sourced from a Blender tutorial and not measured; the review scripts were run in Blender 5.3.1 headless (`t19.py`). Anatomy and topology live in `blender-characters`; measuring a reference into proportions is `lowpoly-character/references/proportions.md`.

## Principles

| Principle | Use | Source |
|---|---|---|
| One primary shape per part: sphere or capsule = soft, friendly; box = stable, strong; wedge or triangle = sharp, dangerous, energetic | Block out with those shapes, mix on purpose (a round head on a boxy body) | Convention (unverified) |
| Big, medium, small: one dominant form, one supporting, small accents | Keeps the read at a distance; avoid equal-sized shapes | Convention (unverified) |
| Exaggerate, then simplify | Push one proportion well past real, then remove detail that does not support it | Convention (unverified) |
| Every edge in the right place | Hand-painted work and box models rely on clean forms and edges, not noise | Rare character artist (lexicon research) |
| Design in 3D early and keep the design shape-focused | Add detail over the whole body iteratively so the original shape language survives | Julien Kaspar, Sprite Fright |
| Line-up consistency | Characters with wildly different proportions still need the same shape language, line weight and level of detail; compare them together | Kaspar, Sprite Fright |

## Per look

| Look | Shape language | Edges |
|---|---|---|
| Hand-painted (WoW-like) | Chunky, oversized: big hands, boots, shoulders, tools; slabs and wedges; strong silhouette; thick props | Bevelled (a visible highlight edge); box-modelled planes with painted edges |
| Cartoon 3D (Pixar-like) | Appealing soft volumes, big head and eyes, small hands and feet or the reverse; clear primary shapes; stretchy deformation | Smooth (Subdivision); creases only where a sharp edge is intended |
| Clay | Rounded, thumb-pressed forms, slightly uneven; simple masses; visible joins | Soft; no crisp bevels |

## Proportions (starting ranges, convention, unverified)

Heads tall: chibi 2 to 3; cartoon 4 to 5.5; heroic stylized game character 6 to 7. Measure your own reference in head units and copy its landmark ratios instead of a generic table (`lowpoly-character`). Keep the hands large when the look is chunky; keep the feet big enough to stand on.

## Reviews

1. **Silhouette test**: fill the model black on white and check it from the front, 3/4 and side; a clear shape that identifies the character wins. Script:

```python
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "FLAT"; sh.color_type = "SINGLE"; sh.single_color = (0, 0, 0)   # light STUDIO, MATCAP, FLAT; color_type MATERIAL, OBJECT, RANDOM, VERTEX, TEXTURE, SINGLE
sc.world.color = (1, 1, 1); sc.view_settings.view_transform = "Standard"
```

2. **Squint test**: blur or down-scale the render to 64 px; the big forms must still read.
3. **Value test**: view the render in greyscale (a compositor Hue/Saturation node, `CompositorNodeHueSat`, Saturation 0); value contrast must separate the primary from the secondary shapes.
4. **Line-up**: render all characters of the project together under the same light and compare shape language, not just each one.
5. **Pose and expression**: check the silhouette in the poses the story needs (hands, props, hat brims that collide in a hug) before the retopo (Kaspar).

## Handoff notes

Write down the shape language (primary shapes, what is round and what is sharp), proportion ratios, stylistic choices and limits (angles to avoid) in the style guide for rigging and texturing (`blender-rigging`).
