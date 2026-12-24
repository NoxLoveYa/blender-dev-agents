# Colour management (5.3)

Properties > Render > Color Management. Python: `scene.view_settings`, `scene.display_settings`, `scene.render.image_settings`. All enum names below were read from headless 5.3.1.

## View transform (`view_settings.view_transform`)

| Value | Use | Notes |
|---|---|---|
| `'AgX'` (default since 4.0) | photoreal, realistic game renders | 16.5 stops, desaturates hot highlights like film |
| `'Khronos PBR Neutral'` (4.2+) | product shots, anything where base colours must survive | sRGB base colours come out close to unchanged under neutral light |
| `'Standard'` | toon, anime, low-poly, PSX, pixel, hand-painted, flat UI renders | no tone curve: painted colours stay, values above 1 clip to white |
| `'ACES 1.3'`, `'ACES 2.0'` | film pipelines | 2.0 has gentler highlight roll-off |
| `'Filmic'`, `'Filmic Log'` | old files only | Filmic is deprecated, AgX replaces it |
| `'False Color'` | exposure check | heat map of intensity; switch back before the final |
| `'Raw'` | inspect only | no conversion |

Khronos PBR Neutral (Khronos ToneMapping repository, https://github.com/KhronosGroup/ToneMapping/tree/main/PBR_Neutral): input is non-negative linear Rec. 709. Three constants set its behaviour: F90 = 0.04 (Fresnel reflection at normal incidence for IOR 1.5), Ks = 0.8 - F90 (where highlight compression starts) and Kd = 0.15 (how fast colour desaturates). Only highlights are compressed, so most base colours come out close to unchanged, which is why product colours survive; it does not map out-of-gamut colours. The enum name `'Khronos PBR Neutral'` was verified in 5.3.1 (listed next to AgX, Filmic, ACES and Standard).

Switching view changes every colour in the render: compare two renders only under the same view. Rule of thumb: work that paints its own colours (cel, painted, flat, low resolution) renders with `Standard`; light-driven realism renders with AgX.

## Looks

The `look` list depends on the view; assigning a look from another view raises TypeError. Read it back after every view change.

- AgX: `'None'`, `'AgX - Punchy'`, `'AgX - Greyscale'`, `'AgX - Very High Contrast'`, `'High Contrast'`, `'Medium High Contrast'`, `'Base Contrast'`, `'Medium Low Contrast'`, `'Low Contrast'`, `'Very Low Contrast'` (each prefixed `AgX - `).
- Standard, Khronos PBR Neutral, Filmic: `'None'`, then `'Very High Contrast'` down to `'Very Low Contrast'` (Very High, High, Medium High, Medium, Medium Low, Low, Very Low).
- ACES 2.0: `'None'`, `'ACES 2.0 - Reference Gamut Compression'`.

## Exposure, gamma, curves, white balance

- `exposure` is in stops: output = render x 2^exposure, applied before the view. Raise it for a dim scene instead of multiplying every light.
- `gamma` (1.0) is an extra correction after the display transform: leave at 1.0.
- `use_curve_mapping` + `curve_mapping` for RGB curves; `use_white_balance`, `white_balance_temperature` (6500), `white_balance_tint` (10).
- Display: `display_settings.display_device` = `'sRGB'`, `'Display P3'`, `'Rec.1886'`, `'Rec.2020'`, `'Rec.2100-PQ'`, `'Rec.2100-HLG'`. HDR displays use Rec.2100 and an HDR-capable view; `view_settings.is_hdr` reports it. Leave sRGB for game assets.

## Working space (5.0+)

Each .blend has a scene-linear working space: `'Linear Rec.709'` (default), `'Linear Rec.2020'`, `'ACEScg'`. `bpy.data.colorspace.working_space` is read-only; change it with `bpy.ops.wm.set_working_color_space(convert_colors=False, working_space='ACEScg')`. Leave Rec.709 unless the target pipeline demands another. `bpy.data.colorspace.ocio_config_source` is one of `BLENDER_OCIO`, `OCIO`, `PROJECT`, `BLENDER`, `FALLBACK`; 5.3 adds per-project OCIO configs (`ocio_config_path`).

## Images and textures

| Image kind | `image.colorspace_settings.name` |
|---|---|
| Base colour, emission colour, painted albedo | `'sRGB'` |
| Roughness, metallic, AO, height, masks, ramps, tangent normals | `'Non-Color'` |
| `.hdr` / `.exr` environment maps | default (checked: loads as `'Linear Rec.709'`); do not change |

5.3 adds `colorspace_settings.interop_id` (e.g. `'srgb_rec709_display'`): code that must survive other OCIO configs compares `interop_id`, not the name. `image.alpha_mode` (`'STRAIGHT'`, `'PREMUL'`, ...) matters for transparent PNGs.

Pixel-sharp textures also need the Image Texture node `interpolation = 'Closest'` (`blender-uv-texturing/references/pixel-textures.md`).

## Output files

- PNG and JPEG store the viewed (display-referred) image. EXR stores scene-linear light with no view transform: an EXR and a PNG of the same render look different until a view is applied. In the compositor, the Convert to Display node (`CompositorNodeConvertToDisplay`) applies a view and display on demand.
- Override per file: `render.image_settings.color_management = 'OVERRIDE'`, then `image_settings.view_settings.view_transform` and `display_settings`. `'FOLLOW_SCENE'` is the default.
- EXR colour space: `image_settings.linear_colorspace_settings.name`.
- Video sequencer: `scene.sequencer_colorspace_settings.name` (default `'sRGB'`).

## 5.x changes that bite

- 5.0: working space, ACES 1.3 / 2.0 views, AgX HDR view, Rec.2100 and Display P3 displays, `BLENDER_OCIO` env var (5.0 release notes).
- 5.3: the Sky Texture's sun disc lights the scene, so old scenes get brighter. Disable `sun_disc` on the node to restore the old look.
- Old tutorials set `Filmic` plus `Medium High Contrast`; in 5.3 use AgX with a look, or Standard for authored flat colours.

## Checks

1. Read back `view_transform`, `look`, `exposure`, `display_device`; say them in the report.
2. Render a grey card and one saturated colour under the chosen view: the grey must stay neutral and the colour must keep its hue (AgX desaturates only the brightest highlights on purpose).
3. For colour-critical assets (product, brand colours) verify one pixel value of the PNG against the expected sRGB.
