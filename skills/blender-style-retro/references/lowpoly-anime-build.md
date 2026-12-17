# Hand-building a Legends-style character, one unlit texture

A modelling and painting route for the `lowpoly-anime` look (`lowpoly-anime.md`): chunky anime proportions, details painted into one 1,024 px texture, unlit material. The step list comes from a 2024 tutorial seen only through a caption copy on a download site (low trust, see `SOURCES.md`); every setting below was checked in Blender 5.3.1 headless unless marked. Hotkeys are 5.3 defaults. For the code route use `blender-character-pipeline`.

## Parts, in order

| Part | Recipe |
|---|---|
| Reference | Drag the drawing into the viewport (Add > Image > Reference) in front view; later match the face with X-ray (Alt+Z) |
| Head | Cube + Subdivision (level 1 or 2), apply, delete half, Mirror modifier with `use_clip` on (`use_mirror_merge` on). Shape with proportional editing (O). Keep the forehead tall. Nose: one cut with the Knife (K). Eyes, mouth and lips go in the texture, not the mesh |
| Torso | 8-sided cylinder, cut in half, Mirror. Loop cuts (Ctrl+R) at the shoulder and elbow only, for bending. Inset the top faces (I); the LoopTools extension's Circle tool rounds the neck hole `(extension, not run)` |
| Hands | No separate fingers: extrude a mitten and a thumb, add a loop cut on the thumb. Fingers are painted |
| Legs | 6-sided cylinder, rotated so a flat face points forward, Mirror. Extrude up, pull the top vertices to the centre, F fills the crotch. Scale one axis to 0 (S then axis then 0) to flatten the tops. Shorts and waist by extruding |
| Shoes | Extrude heel and toe; one horizontal loop for the sole line |
| Join | Ctrl+J, then merge doubled vertices (Mesh > Merge > Merge by Distance, `mesh.remove_doubles`; the old "Remove Doubles"). Shift+R repeats the last action |
| Check | Shade smooth now and then to find artefacts (`blender-modeling/references/shading-and-normals.md`) |

## Hair as a shell

1. In Edit Mode select the scalp faces, Shift+D, then P > Selection to separate them.
2. Alt+S (`transform.shrink_fatten`) pushes the shell out from the head.
3. Add Solidify with **Only Rim** (`use_rim_only`): checked on a 3 x 3 grid, it gave 21 faces (the surface plus the border wall) against 30 for normal Solidify, so the open edge gets a lip and no second surface. Apply it, then fill the gaps by hand.
4. Delete head faces that sit under the hair: those triangles are never seen.
5. Bun: a subdivided cube. Ears: flattened cylinders.

A shell with a lip still shows its thin edge from the side and three-quarter views. Where the character must read as a full volume (`lowpoly-character`), treat the shell as the base for solid clumps (`lowpoly-character/references/head-face-hair.md`).

## UV and one material

1. One 1,024 px image for the whole character. While unwrapping show a UV or colour grid (N sidebar > Image tab in the UV Editor, or `images.new` with `generated_type = 'COLOR_GRID'`), then switch to the blank image before painting.
2. One material for every part: select the parts, the one with the material last (active), Ctrl+L > Link Materials (`bpy.ops.object.make_links_data(type='MATERIAL')`).
3. Unlit: the material outputs the texture through Emission (`render-presets.md`; glTF `KHR_materials_unlit` in game targets).
4. Seams in hidden places (inside the arm, under the hair line); split the shoes from the socks; raise the island margin. Group islands by cloth, skin and hair so the sheet stays readable.
5. Face: select the face polygons, front view, UV > Project from View (`ps2.md`, `blender-uv-texturing/references/pixel-textures.md` for pixel snapping).

## Painting in Blender (Texture Paint)

| Setting | Property | Why |
|---|---|---|
| Sample a colour from the reference | Shift+X (`paint.sample_color`, Image Paint) | build the palette from the drawing |
| Bleed | `tool_settings.image_paint.seam_bleed` | raise it so seams do not show |
| Paint through the model | `image_paint.use_occlude` and `use_backface_culling` off | reach hidden faces |
| Paint only chosen parts | `mesh.use_paint_mask` (face mask), then select the faces | stay inside one island |
| Stabilise | `brush.use_smooth_stroke` on | clean long lines |
| Hard, steady brush | `brush.use_pressure_size`, `use_pressure_strength` off; falloff preset `SPHERE` or `SMOOTH` (`brush.curve_distance_falloff_preset`, enum verified) | flat-colour cartoon strokes |
| Save | Alt+S with the mouse over the image (`image.save`) | paint is lost on close otherwise |

Block colours with the Fill tool first, details after. Hide the Mirror modifier's viewport display when you paint a seam region so both halves do not fight.

## Traps

- Lip and mouth geometry gets in the way of the face texture: leave the lips out.
- Tutorials before 4.0 show an older modifier menu; the properties above are unchanged.
- One 1K image on a 64 px prop set mismatches: keep one texel density per scene (`lowpoly-anime.md`).
