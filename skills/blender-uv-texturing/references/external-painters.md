# External painters and round trips (Blender 5.3)

When Blender's texture paint is not enough (layers, masks, smart materials, pixel tools). Facts about ArmorPaint come from its manual and site (v1.0 / 1.1, Dec 2026); Substance, Krita and Aseprite facts that were not checked are marked (unverified).

## Which tool for which job

| Need | Tool | Cost and licence |
|---|---|---|
| Quick fixes, stencil painting, pixel art in the model's UVs | Blender Texture Paint (`texture-painting.md`) | free |
| Layers, masks, fill layers, node materials, 3D painting on the GPU | **ArmorPaint** | source under zlib/libpng licence; compiled desktop binaries $19 (itch.io, Gumroad, site), updates free; Windows, Linux, macOS Apple Silicon |
| Industry PBR texturing with smart materials, anchors, trim-sheet and baking workflows | Adobe **Substance 3D Painter** | paid subscription (unverified); Adobe publishes a free guide "Trim Sheets with Substance Painter" (38 min) |
| Hand-painted 2D textures, concept, seam fixing | **Krita** (free, open source) or GIMP | free (unverified: licences) |
| Pixel art | **Aseprite** | paid or build from source (price unverified); Krita pixel brush as a free option |
| Photo-sourced textures | any image editor + Poliigon / Poly Haven maps | free sets exist |

For ArmorPaint, 1.0 notes pixel-perfect painting and hand-painted (non-PBR) texturing as wished-for future features, so it is not yet a pixel-art tool.

## Round trip A: Blender to a 3D painter and back

1. **Model ready**: scale applied, Merge by Distance, normals fine, UVs unwrapped and packed, one UV map, no overlaps (unless intended). Names: each material becomes a texture set in the painter, so name materials after the sets you want (`hero_body`, `hero_cloth`).
2. **Export the mesh**: File > Export > FBX or glTF 2.0 (both bundled and on in 5.3.1); OBJ is also supported. Settings: Selected Objects, Apply Modifiers, forward and up axes the painter expects, triangulate off (the painter can triangulate), keep sharp-edge or custom normals in the export (exact option names unverified; normals matter for baking). ArmorPaint imports OBJ, FBX, BLEND, STL, glTF, GLB. FBX example setting names: `blender-export`.
3. **High to low in the painter** (optional): import the low mesh, bake maps from the high mesh inside the painter (ArmorPaint: GPU ray-traced bake; Substance: bake mesh maps) or bake in Blender first (`baking.md`) and import the maps.
4. **Paint**.
5. **Export textures**: channel-split PNG files at the final size; 8 bit PNG for albedo and masks, 16 bit EXR or PNG when height data needs it. Set normal map orientation to **OpenGL (Y+)** for Blender. ArmorPaint presets: Generic (separate PBR maps), Unreal (packed occlusion-roughness-metallic), Unity (packed metallic-occlusion-smoothness), Minecraft, `base_color` only, `specular`; custom channel-swizzle presets as JSON; Padding option for UV borders; texture sets per atlas.
6. **Load in Blender**: new material per set or the existing one. Image nodes: Base Color sRGB, everything else Non-Color (`shader-nodes-pbr.md`). Packed ORM: `Separate Color(RGB)` to Roughness (G), Metallic (B), AO (R) (check each channel order of the preset you chose).
7. **Check**: UV grid vs painted result for flipped or rotated islands; roughness looks inverted = Smoothness packed as Roughness (Unity preset): invert with Math.
8. Save the originals (`.arm`, `.spp`, `.kra`) beside the .blend; the painter project is the source of truth for repaint.

### ArmorPaint live link

ArmorPaint publishes a Blender plugin (live-link, source: `github.com/armory3d/armorpaint_blender`) that sends the scene mesh to ArmorPaint; the plugin's exact version support for 5.3 is not verified. Fallback: the file round trip above.

## Round trip B: 2D editor with Blender's Quick Edit (any image editor)

1. Preferences > File Paths > Applications > **Image Editor**: path to Krita or GIMP (`preferences.filepaths.image_editor`, verified).
2. Texture Paint mode > Tool tab > Options > External > **Quick Edit...** (`image.project_edit`): Blender screenshots the viewport (`screen_grab_size`), opens it in the editor.
3. Edit the capture; save with the same name (flatten if the editor exports layers).
4. Tool tab > External > **Apply** (`image.project_apply`): the edit is projected onto the model through the camera view.
5. For a straight UV-space edit: Image Editor > Image > **Edit Externally** (`image.external_edit`), then Image > **Reload** (`image.reload`) after saving in the other app.

Good for highlights, stencil work from references, seam fixes.

## Round trip C: pixel-art editor

Save PNG from Aseprite or Krita over the image's file; keep the Blender image with a relative path; Image > Reload; keep Closest filtering (`pixel-textures.md`). Do not let the editor save a colour profile, dithering, or premultiplied alpha unless planned.

## Image format notes

- PNG: lossless, RGBA, 8 or 16 bit. Use for albedo, masks, normals.
- JPEG: lossy; avoid for normals and masks; fine for photo albedo.
- EXR: float, for height and linear data; Blender image `file_format` `OPEN_EXR`.
- TGA: simple, no colour profile; some engines prefer.
- Blender: `image.file_format` enum includes PNG, JPEG, OPEN_EXR, TARGA, TIFF, WEBP, AVIF (verified); `image.colorspace_settings.name` stays what you set, not the file's.

## Checklist before accepting painted textures

- Size equals the planned size; power of two.
- Colour spaces set (sRGB for colour, Non-Color for data).
- Seams: view across island borders in Material Preview from several angles.
- Normal map orientation correct (shade a bump under a light from the top: bumps should light from above).
- No stray alpha: Alpha Mode and `alpha` input.
- Texel density even (`packing-texel-density.md`).
- Files named `asset_set_map.png`; paths relative.

## Learn more

- ArmorPaint manual: `https://armorpaint.org/manual`.
- Trim Sheets with Substance Painter (Adobe, 38 min, free): `https://www.adobe.com/learn/substance-3d-painter/web/trim-sheets-with-substance-painter`.
- phatboislumped, How I Texture Paint PS2 Style Characters in Blender (Blender-only stencil painting): `https://www.youtube.com/watch?v=_GOYpJza2Nw`.
