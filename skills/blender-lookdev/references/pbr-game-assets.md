# PBR maps and game assets

Blender 5.3. Thin research area: settings below were verified in headless 5.3.1; the PBR conventions are general
practice (unsourced here, standard in every engine's docs). Deep baking and UV steps live in `blender-uv-texturing`;
props in `blender-props`; export in `blender-export`.

## 1. Workflow

1. Scale and units: metric, scale 1.0 (`scene.unit_settings.scale_length = 1.0`, `system = "METRIC"`, defaults).
   Model at real size so texel density, bevel widths and bake distances mean something.
2. High poly (sculpt, subdivision or boolean-bevel detail), then a low poly with clean UVs and one material per
   texture set. Hero character: `blender-characters/references/retopo-bake.md` and `skin-shading.md`.
3. Bake the high onto the low: normal, AO, plus curvature and thickness if the engine's shader uses them.
   Blender's bake types are `NORMAL, AO, ROUGHNESS, EMIT, DIFFUSE, GLOSSY, TRANSMISSION, POSITION, UV, SHADOW,
   ENVIRONMENT, COMBINED`; there is no curvature type `(unverified: use Pointiness)`. Settings: `blender-characters/references/retopo-bake.md` section 5.
4. Texture (Substance, ArmorPaint, Krita or Blender texture paint). Output the engine's maps.
5. Review in the target tone mapper under neutral light, then export (`blender-export`).

## 2. Maps and colour spaces

| Map | Colour space | Principled input |
|---|---|---|
| Base Color / albedo | sRGB | Base Color |
| Roughness, Metallic, AO, Height, Normal | Non-Color | Roughness, Metallic, Normal (through Normal Map, space Tangent) |
| Emission | sRGB | Emission Color |

- Metallic is mostly 0 or 1 (metal or not); keep transitions at edges only.
- Roughness varies: worn edges, fingerprints, dust. A uniform roughness reads as CG.
- A normal map is tangent space and tied to the low poly's UVs and smoothing: do not re-unwrap or re-shade after the bake.
- glTF packs occlusion, roughness and metallic into one image (R, G, B). Check the target engine's packing before you export.

## 3. Texel density (quick rule)

Pick one density per asset class (for example a character head 2 to 3x the body) and check with a UV grid in the
viewport: squares must look equal size on every surface. Formula and numbers: section 5.

## 4. Scans and photogrammetry

Scans give a high poly plus textures. Treat them like a sculpt: retopologize (`blender-characters/references/retopo-bake.md`), bake, then delete
the scan from the shipping file. Sources and licences: `blender-asset-libraries`.

## 5. Counts and density (ballparks, never caps)

Ask for the platform, LOD count and texture memory first. Triangles, from general guides and vendor docs (weak sources).

| Target | Triangles | Textures |
|---|---|---|
| Mobile character | 3k to 20k | 1K |
| PC / console hero, LOD0 | 20k to 100k (50k typical) | 2K to 4K |
| Outfit on a vendor hero | 35k to 75k | 4K = about 60 to 80 MB VRAM, 4 to 7 draw calls (Ida Faber doc) |
| Film character | no useful target, quads for subdivision | 4K to 8K UDIM, at most 10 tiles per row |

- Texel density (px/cm) = texture pixels / mapped length in cm. Forum examples: 19 to 20 px/cm on a head looks soft in close-ups, 40 holds (weak).
- Final check: pixels on screen against texture pixels on that UV area. Face, hands, then the rest.
- `cycles.texture_limit_render` (Simplify) shrinks textures in renders; keep it off unless VRAM runs out.
- LODs per engine: `blender-export/references/lods-collision.md`.

## 6. Checks before handing off

- Dimensions in metres, scale applied (Ctrl+A > Scale in Object Mode `(standard keymap, unverified)`), origin at the
  pivot you want.
- No flat black or flat grey maps; no baked cage seams; normal map not flipped (Y channel convention: Blender and
  glTF use OpenGL Y+; DirectX engines may need a green flip `(general convention, unverified)`).
- Materials use only nodes that survive export (Principled BSDF with image textures). Procedural nodes need a bake.
- LOD0 triangle count printed against the target range (section 5); a gap is reported, not a failure.
