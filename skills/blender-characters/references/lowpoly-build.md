# Low-poly character by hand, one unlit texture

A modelling and painting route: chunky body, details painted into one 1,024 px texture, unlit material. The step list comes from a 2024 tutorial seen only through a caption copy on a download site (low trust, see `SOURCES.md`); every setting below was checked in Blender 5.3.1 headless unless marked. Hotkeys are 5.3 defaults. As code instead: `blender-character-pipeline`.

## Parts, in order

| Part | Recipe |
|---|---|
| Reference | Drag the drawing into the viewport (Add > Image > Reference) in front view; later match the face with X-ray (Alt+Z) |
| Head | Cube + Subdivision (level 1 or 2), apply, delete half, Mirror modifier with `use_clip` on (`use_mirror_merge` on). Shape with proportional editing (O). Nose: one cut with the Knife (K). Eyes, mouth and lips go in the texture, not the mesh |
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
4. Keep the head closed under the shell: another haircut, a hat or a hair key can bare the scalp, and the body stays complete.
5. Bun: a subdivided cube. Ears: flattened cylinders.

A shell with a lip still shows its thin edge from the side and three-quarter views. Where the design wants full hair, treat the shell as the base for solid clumps (`blender-characters/references/lowpoly-head-hair.md`).

## UV and one material

1. One 1,024 px image for the whole character. While unwrapping show a UV or colour grid (N sidebar > Image tab in the UV Editor, or `images.new` with `generated_type = 'COLOR_GRID'`), then switch to the blank image before painting.
2. One material for every part: select the parts, the one with the material last (active), Ctrl+L > Link Materials (`bpy.ops.object.make_links_data(type='MATERIAL')`).
3. Unlit: the material outputs the texture through Emission (`blender-retro-render/references/render-presets.md`; glTF `KHR_materials_unlit` in game targets).
4. Seams in hidden places (inside the arm, under the hair line); split the shoes from the socks; raise the island margin. Group islands by cloth, skin and hair so the sheet stays readable.
5. Face: select the face polygons, front view, UV > Project from View (`blender-retro-render/references/ps2.md`, `blender-uv-texturing/references/pixel-textures.md` for pixel snapping).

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

## Animated face frames

`Texture Coordinate(UV) -> Mapping(Point; Scale = 1/cols, 1/rows; Location = col/cols, row/rows) -> Image Texture(Closest)`. Key the
Mapping location with constant interpolation, or drive it from a custom property (frame number). Names verified in 5.3.

## Facts from finished characters

- **Joints:** a single edge loop goes thin when it bends. Two rings per elbow and knee, the outside of the bend pushed out 5-8 mm.
- **Smooth by Angle:** 40 deg keeps every facet crisp. At 45 deg a torso with 8 sides shades unevenly, because its faces meet at almost exactly 45 deg.
- **UV strips:** belts, collars, hems, cuffs and straps as straight rectangular islands; the polygons wrap the strip. Put a paint border 1-2 texels off the geometry edge at hems.
- **Material that is nearly unlit but still takes a little light:** Principled, texture as base colour and as emission at about 0.7, specular 0, roughness 1.
- **Clearances:** trouser hem front at least 1 cm above the instep, or the boot pushes through when the foot flexes; 9 mm under the arm was too tight for an open vest in arms-forward poses.
- **Rigid props** (hat, pack, held tool) are separate objects with the origin at the attach point, exported without the armature. A long tool has a child empty `ToolTip` and its long axis on local +Z.
- **Straps that hug the body are not rigid:** split them from the pack into a skinned object weighted to chest and shoulders.
- **Which hand holds the tool** follows the game code, not the concept art; check before you build.

## Traps

- Lip and mouth geometry gets in the way of a painted mouth: leave the lips out.
- Tutorials before 4.0 show an older modifier menu; the properties above are unchanged.
- One 1K image on a 64 px prop set mismatches: compare texel density across the scene.

## Learn more

*Create a 3D Low Poly Character (even if you've never opened Blender)*, Crashsune Academy, https://www.youtube.com/watch?v=EQHdi5rX5fs,
free, 3.5 h, beginner to intermediate: legs 13:26, upper body 28:16, face 48:17, hair 59:49, UVs 1:28:49, rig 2:48:12, texture animation 3:31:29.
