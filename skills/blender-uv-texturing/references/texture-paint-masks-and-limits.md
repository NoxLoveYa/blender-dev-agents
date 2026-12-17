# Texture paint 4.3 to 5.3: brush assets, masks, limits

Companion to `texture-painting.md`. "Verified" means checked headless in Blender 5.3.1 (property, enum, asset file or default keymap); the rest is from the release notes and manual pages linked at the end.

## Brush assets (4.3 on)

- Brushes are assets: each lives in an asset library file, picked from the asset shelf (also in the Image Editor for texture paint) or the `Shift+Space` popup. The texture-paint Essentials file holds 45 brush assets (verified), including `Paint Hard`, `Paint Soft`, `Paint Pixel Art`, `Erase Pixel Art`, `Clone`, `Smear`, `Soften`, `Mask`.
- 5.0: Paint Pixel Art and Erase Pixel Art were added, and the Essentials brushes were grouped into catalogs (release notes).
- **Pixel Art brushes work only in the Image Editor** (manual wording, 5.1 and 5.3). Do not plan pixel strokes in the 3D view (not tried in the GUI here). Re-check after a Blender update.
- 5.3: undo and redo are faster on high-resolution images and UDIMs, and image and mipmap updates are cheaper in Material Preview and EEVEE.

## Masks

| Mask | Where | Verified |
|---|---|---|
| Face selection mask | header toggle, key `1` in Texture Paint; `Mesh.use_paint_mask` | key and property |
| Vertex selection mask | key `2` in Vertex Paint; `Mesh.use_paint_mask_vertex` | key and property |
| Stencil | Tool tab > Texture Slots/Options: `image_paint.use_stencil_layer`, `stencil_image`, `invert_stencil` | properties |
| Mask brush | the `Mask` brush asset paints grey values into the stencil image; `Ctrl` inverts the stroke | asset exists; behaviour from the manual |
| Hide faces | `H` hide selected, `Shift+H` hide unselected, `Alt+H` reveal; `Alt+B` clipping region | manual only |

Texture mask (the secondary texture) uses the same stencil-style controls with `Alt` added to the `RMB` keys (default keymap, verified).

## Limits to expect

- No UV-overlap support: overlapping islands paint each other. Give painted parts unique UVs.
- A face partly behind the view plane in perspective cannot be painted: zoom out or switch to orthographic.
- Per-slot Texture Filter Type is Linear or Closest (`image_paint.interpolation`, verified enum); Closest for pixel textures.
- Save All Images repacks packed images and saves external ones.
- 5.3: Vertex Paint and Weight Paint gain automasking (topology, mesh boundary, cavity and inverted cavity, and more; see the notes), and a Multires object shows its textures and colour attributes in Sculpt Mode.

Sources: https://developer.blender.org/docs/release_notes/5.0/sculpt/ , https://developer.blender.org/docs/release_notes/5.3/sculpt/ , https://docs.blender.org/manual/en/latest/sculpt_paint/texture_paint/brushes.html , https://docs.blender.org/manual/en/latest/sculpt_paint/texture_paint/introduction.html , https://docs.blender.org/manual/en/latest/sculpt_paint/selection_visibility.html .
