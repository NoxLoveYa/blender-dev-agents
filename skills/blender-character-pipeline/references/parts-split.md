# Splitting a built character into slot glbs

The build side of `lowpoly-character/references/modular-parts.md`.

## Pipeline

`rebuild_all()` -> `build_rig()` -> owner delta table (if any) -> `split_parts()` -> `export_parts()` -> checks. Keep it a
script step (`parts_split.py`) so two full reruns give byte-identical glbs, textures, thumbs and reference JSON (the
.blend itself differs between runs; ignore it). Save the parts work file separately (`<char>_parts.blend`); never edit
the owner's working file, and keep the original single-mesh export (`hero.glb`) exporting unchanged until the game
switches to the parts.

## Steps

1. **Body:** duplicate the rigged body; repaint every clothing zone as skin in the body atlas; write region ids into a
   second UV map (`regions`, exports as `TEXCOORD_1`), splitting vertices at region borders; simplify always-covered
   faces; move covered vertices inward where a garment needs clearance.
2. **Garments:** separate the clothing faces per slot (top, bottoms, shoes; layered pieces like a vest stay their own
   mesh inside the slot glb); push out to >= 3 mm clearance and extend borders to >= 15 mm overlap; copy weights from the
   body (Data Transfer, nearest face interpolated), normalise, limit to 4.
3. **Colour:** repaint each part's albedo as a shade map with a per-channel neutral (the largest no-clip value for that channel's default paint, recorded in the reference JSON and the catalogue) in masked areas from the same
   strokes as before (layered painter), and paint the R/G/B mask; masks for the face strip, the scalp channel on the
   body, and the rigid props too.
4. **Export** each part with the shared armature (same `COMMON` glTF settings as the full character, `export_def_bones`
   off so sockets stay, no animations in parts); rigid props as before at identity; a thumbnail per part (128 px).
5. **Reference JSON** for the engine check: per file the bone names / order / rests, tris, materials, regions present,
   mask sizes.

## Checks (headless engine check, e.g. `check_parts_glb.gd`)

Same bones in the same order with rests within 0.1 mm; bind = rest; <= 4 normalised weights, none on sockets; tris and
materials equal the reference (a gap to the style's target range is reported, not a failure); body UV2 present with every value `k + 0.5` and all region ids used;
UV2 absent on garments; hair keys present; masks same size as albedo, only 0 / 255, one channel per texel; default-colour texels decode to the channel's neutral +/- 1 level, zero clipped texels, catalogue neutral = reference value; every catalogue `ready` row's files exist and load.

## Review renders

Each part alone; the assembled character next to the single-mesh export (front, side, 3/4, back; report the largest
pixel difference); close-ups of every border (neck, waist, hems, lips); regions coloured; masks on the model and as
textures; a preset recolour sheet; props recoloured; every test pose.

## Traps met

- Headless Blender has no window: guard any `context.window` use in the rig script (plain `mode_set` when
  `bpy.app.background`).
- A scripted rewrite of a large Python file can truncate it mid-session; re-read the file after writing and rerun the
  full checks on the final version.
- Material names must stay unique per texture across all exports.
