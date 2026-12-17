# Minimum Stretch, Follow Active Quads, stretch checks (Blender 5.3)

Facts marked verified ran headless in Blender 5.3.1. Seams and the other unwrap methods: `uv-unwrap.md`.

## Minimum Stretch (SLIM)

- `bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', iterations=10, no_flip=False)`; all three flags verified, and a run with `no_flip=True, iterations=5` finished.
- **Flip flag meaning flipped between manuals.** The 4.3 manual labels the tick-box "Allow Flips" (ticked = flips allowed); the 5.x manual says "No Flip Minimum Stretch" (ticked = flips forbidden). In Python only `no_flip` exists: `True` forbids flips. Check the label's meaning before telling someone which way to tick.
- Importance weights: `use_weights=True`, `weight_group` (default name `uv_importance`), `weight_factor` (default 1.0). Faces around heavy vertices get more UV area: paint a face or hands group to spend texels there.
- An uncut closed shape fails: unwrapping a plain UV sphere printed "Unwrap failed to solve 1 of 1 island(s), edge seams may need to be added" (verified). Add seams first.
- `uv.minimize_stretch` relaxes an island that is already unwrapped (`iterations` default 0, which the API describes as unlimited when run interactively: pass a number in scripts; `blend` 0.0; `fill_holes` True).

## Follow Active Quads

- `uv.follow_active_quads(mode=...)`, `mode` `EVEN`, `LENGTH` or `LENGTH_AVERAGE` (default, verified). It needs an active face.
- The active quad is the template: the rest of the strip copies its shape. Unwrap that one face to the shape you want first (a rectangle with the right aspect), or its distortion spreads down the whole strip.
- The result can land outside 0-1: scale and pack afterwards (`packing-texel-density.md`).
- Good for sleeves, tubes, planks, trim strips; not for organic patches.

## Reading the stretch overlay

- Overlays > Stretch (`SpaceUVEditor.show_stretch`, `display_stretch_type` ANGLE or AREA).
- The Blender Studio UV guide advises more seams, not fewer, to cut stretch; fewer seams usually means more stretch. Fix an island by cutting it, then re-unwrap.
- Selection leak test: in face mode `L` over one face should stop at a seam loop; if the selection spills past, the loop has a gap (single source: a vendor guide).

## Selection model changes (release notes)

- 5.0: one shared UV selection for all UV maps (old files keep the active map's selection); undo now stores UV select mode, sticky mode and sync.
- 4.5: Image Editor Mask and Paint modes show the UVs of every selected object and the active one, in any object mode.

Sources: https://docs.blender.org/manual/en/latest/modeling/meshes/editing/uv.html , https://docs.blender.org/manual/en/4.3/modeling/meshes/editing/uv.html , https://studio.blender.org/blog/a-uv-unwrapping-guide , https://developer.blender.org/docs/release_notes/5.0/modeling/ , https://developer.blender.org/docs/release_notes/4.5/modeling .
