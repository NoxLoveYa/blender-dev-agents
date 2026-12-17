# Texture painting inside Blender (5.3)

Paint colour (or roughness, masks) straight onto an image through the model's UVs. Blender has no layer stack in Texture Paint (as far as the 5.0 to 5.3 release notes show): every stroke writes to one image. For layers, masks and procedural fills use a dedicated painter (`external-painters.md`).

## Set up

1. The mesh needs UVs (`uv-unwrap.md`). Tool tab > Texture Slots > "Missing UVs" shows a warning and **Add Simple UVs** (`paint.add_simple_uvs`) if there are none: replace with a real unwrap.
2. Switch to the **Texture Paint** workspace (or `Ctrl+Tab` > Texture Paint). The object needs a material.
3. Properties > Tool tab > **Texture Slots**: Mode `Material` (paints the image nodes of the active material, `ImagePaint.mode = 'MATERIAL'`) or `Single Image` (`'IMAGE'`, any image, any UV map).
4. Add a paint slot: the **+** next to the slot list, or `paint.add_texture_paint_slot(type=..., slot_type='IMAGE', name, color, width, height, alpha, generated_type, float, tiled)`; `type` enum: `BASE_COLOR`, `SPECULAR`, `ROUGHNESS`, `METALLIC`, `NORMAL`, `BUMP`, `DISPLACEMENT`; `slot_type` `IMAGE` or `COLOR_ATTRIBUTE` (then `domain` POINT / CORNER and `data_type` FLOAT_COLOR / BYTE_COLOR). It creates the Image Texture node and links it to the matching Principled input. Defaults: 1024 x 1024, black, alpha on.
5. Pick the size: 64 to 256 px for pixel assets, 1024 for a normal prop (see `packing-texel-density.md`). Square powers of two.
6. Non-colour slots (Roughness, Metallic, Normal, Bump): check the image's Color Space reads Non-Color afterwards (colour spaces: `shader-nodes-pbr.md`).

## Brushes (assets, 5.x)

Asset shelf at the bottom of the viewport, or `Shift+Space` for the popup. Essential brushes verified in 5.3.1 for texture paint: Paint Hard, Paint Soft, Paint Hard Pressure, Paint Soft Pressure, **Paint Pixel Art**, **Erase Pixel Art** (5.0; Image Editor only, see `texture-paint-masks-and-limits.md`), Erase Hard / Soft (and Pressure), Airbrush, Draw Pencil / Pen / Ink / Marker / Block / Noise, Fill, Clone, Smear, Soften, Blur, Mix, Add, Subtract, Multiply, Darken, Lighten, Average. The sculpt brushes also appear because the file is shared.

| Key | Action |
|---|---|
| `LMB` | paint. `Esc` cancels the stroke (5.1+) |
| `Ctrl+LMB` | erase / invert the brush |
| `Shift+LMB` | temporary Smooth (Soften) |
| `X` | swap primary and secondary colour |
| `Shift+X` | sample colour under cursor (`Ctrl+Shift+X` samples the merged view) |
| `F` / `Shift+F` | brush size / strength; drag, click to confirm |
| `[` `]` | brush size down / up (size is a diameter since 5.0) |
| `Shift+S` | smooth stroke on/off |
| `RMB` | clone-source offset (Clone brush) |
| `1` | face mask on/off (`use_paint_mask`) |
| `Alt+E` | stroke method menu (Space, Airbrush, Dots...) |
| `Shift+Space` | brush asset popup |

Brush colours are scene-linear since 5.0 and edited through the colour picker (RGB sliders can show sRGB or linear): a hex colour taken from a palette matches the painted result in a Standard view transform. Unified settings (size, strength, colour) are per brush in 5.3.

## Options that matter (Tool tab > Options)

| Setting (`tool_settings.image_paint`) | Default (verified) | Use |
|---|---|---|
| `interpolation` | `LINEAR` | set `CLOSEST` for pixel art (crisp pixels in the viewport and while painting) |
| `seam_bleed` | 2 px | paint past UV island borders to hide seams; raise it for mip-mapped textures |
| `use_normal_falloff`, `normal_angle` | on, 80 degrees | stops paint on faces turned away from the view |
| `use_occlude` | on | do not paint through geometry |
| `use_backface_culling` | on | ignore back faces |
| `dither` | | breaks gradient banding in 8-bit |
| `use_cavity`, `cavity_curve` | | paint only into crevices or only on ridges |
| `use_stencil_layer`, `stencil_image`, `stencil_color` | | project a photo or stencil through the screen (RMB drag with the stencil active: move; `Shift+RMB` scale; `Ctrl+RMB` rotate) |
| `use_clone_layer`, `clone_image`, `clone_alpha`, `clone_offset` | | clone from another image or UV map |
| `use_symmetry_x`, `_y`, `_z` | | mirror painting; best with mirrored UVs off |
| `screen_grab_size` | | Quick Edit capture size |

Symmetry paints on the mirrored UV location; it needs a symmetric mesh and unique left-right UVs.

## Saving and safety

- A painted image is **not stored in the .blend** unless packed. Save: Image Editor > Image > Save (`image.save`), Save All Images (`image.save_all_modified`), or File > Save which asks about modified images. Pack: Image > Pack (`image.pack`).
- Game assets: save PNGs next to the project, never pack (`blender-character-pipeline` rule).
- Texture-paint images join auto-save since 5.2. Undo of large images and UDIMs is lighter in 5.3.
- Keep a copy before a big pass: `Image > Save As` with a number.

## Painting in the Image Editor

Image Editor header mode `Paint` (`SpaceImageEditor.ui_mode = 'PAINT'`) paints directly on the 2D image (UV overlay optional). Use it for pixel art (the only place the Pixel Art brushes work), patching seams, stamping. Masks, limits, 5.x brush facts: `texture-paint-masks-and-limits.md`.

## Projection and round trip

- **Quick Edit**: Tool tab > Options > External > Quick Edit... (`image.project_edit`) captures the viewport as an image (size `screen_grab_size`), opens it in the external editor set under Preferences > File Paths > Applications > Image Editor, then Apply (`image.project_apply`) projects the edited image onto the model. Good for fixing a stretched region or painting highlights in Krita or GIMP.
- **Apply Camera Image** (`paint.project_image`): project an image from the camera onto the texture.
- **Edit Externally** (`image.external_edit`) in the Image Editor opens the whole texture in the external editor; reload with Image > Reload (`image.reload`).
- External painters and tablet tools: `external-painters.md`.

## Pixel-art workflow (no external tool)

1. Image 64 or 128 px, `interpolation = CLOSEST` (and Image Texture node Interpolation Closest).
2. Brush **Paint Pixel Art**, size 1 to 3 px, Strength 1.0; use palette swatches (`image_paint.palette`).
3. Paint the pixels in the Image Editor (Paint mode): the Pixel Art brushes do not work in the 3D view. Use other brushes with Closest filtering in 3D for placement and rough colour.
4. Do not smooth, blur or use Soft brushes; avoid anti-aliasing.
5. See `pixel-textures.md` for the UV snapping and filtering rules.

## Hand-painted style notes

PS2-style characters in Blender use only built-in texture painting plus stencil from photo references, no Substance Painter (phatboislumped, video chapters: UV prep, finding references, painting, fixing imperfections; single source).

## Traps

- "Paint Slots empty": the material has no Image Texture node linked into the shader, or mode is `Single Image` with no image chosen.
- Strokes missing on one side: `Missing UVs`, UVs overlapping, or `use_normal_falloff` angle too tight.
- Painting changes the wrong texture: the active slot is not the one you meant; use the slot list.
- Colour looks different after export: Base Color image is sRGB, roughness is Non-Color; check Color Space.
- Seams visible: raise `seam_bleed`, or bake with margin (`baking.md`).
