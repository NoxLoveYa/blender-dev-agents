# Game-ready vegetation

Verified in Blender 5.3.1 headless unless marked. Engine import details live in `blender-export`, `character-to-godot`, `character-to-roblox`.

## Numbers measured here

| Asset | Tris |
|---|---|
| PS1 tree (6-sided trunk with 2 caps + 3 crossed cards) | 26 |
| Sapling birch, `levels=1`, `bevelRes=0`, `resU=1`, 60 leaves | trunk 80 + leaves 84 |
| GN leaf-card tree (density 12, 1.4 m canopy) | 618 |
| Sapling `small_pine` / `silver_birch` straight from the preset | 159,206 / 1,273,248 (do not ship) |
| Grass blade | 3 |
| Billboard | 2 |

Polycount guides (vendor and forum figures, starting points): foliage 300 to 3,000 tris per item, tree 10,000 to 20,000 for a hero tree, scene under about 100,000 viewed tris per frame; draw calls and overdraw matter more than tris.

## LODs

- Halve the tris per level: 10,000, 5,000, 2,500, 1,250, then a billboard (vendor guide). Judge each level from gameplay distance.
- `Decimate` modifier, `decimate_type` `COLLAPSE`, `ratio`: a 140-face canopy gave 70 faces at 0.5 and 34 at 0.25. Other types: `UNSUBDIV`, `DISSOLVE`.
- For card canopies, lower the card count in the generator instead (density 12, 6, 3) and enlarge the cards: collapse decimation tears cards apart `(not run)`.
- Naming: `tree_a_LOD0`, `_LOD1` ...; one file per tree, or one glb per LOD for engines that import LODs separately (check the engine page).
- Occlusion culling can replace several LOD levels in dense scenes (forum, Unreal).

## Billboards (impostors)

Render the tree to a transparent PNG and put it on a quad:

```python
cam = bpy.data.objects.new("bb", bpy.data.cameras.new("bb")); scene.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = 6.0       # tree height plus margin, in m
cam.location = (0, -10, 2.5); cam.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam
r = scene.render; r.film_transparent = True; r.resolution_x = r.resolution_y = 128
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"
r.filepath = "//tree_bb.png"; bpy.ops.render.render(write_still=True)
```

Run headless in EEVEE: 128 px, a 5 m tree, 2,902 of 16,384 pixels had alpha. Hide the ground first. For 8-view impostors rotate the tree 45 degrees per frame and pack into an atlas `(not run)`. A single quad billboard is 2 tris; use it past LOD3. Crossed quads fix the thin-from-the-side look.

## Alpha and overdraw

- Cutout: `Texture Alpha -> Math(ROUND) -> Principled Alpha` exported as glTF `alphaMode: MASK` (read back from the glb). Fully transparent `BLEND` foliage sorts wrongly and is slower.
- Cut the card polygon to the leaf silhouette (a hexagon or a hand-cut outline) instead of a full quad: less transparent area to shade `(not run)`.
- `mat.use_backface_culling = False` for two-sided leaves; glTF exports back-face culling unless the material is double-sided (see `blender-character-pipeline/references/export.md`).
- One atlas for all leaf cards of a tree set (512 or 1,024 px); one material per tree type, not per card.
- Godot: use `Alpha Scissor` for cutout materials; Roblox: check the SurfaceAppearance alpha mode `(both unverified here)`.

## Wind data

Convention used here (not a standard; SpeedTree and Unreal Pivot Painter use their own): per-vertex RGBA, all 0 to 1.

| Channel | Meaning |
|---|---|
| R | bend weight by height: `(z / height)^2`, 0 at the base |
| G | phase offset per branch or card, random per island |
| B | flutter mask: 1 on leaf tips, 0 on trunk |

```python
me.color_attributes.new("wind", "FLOAT_COLOR", "POINT")      # domain POINT, float: linear values
me.attributes.new("_wind", "FLOAT", "POINT")                  # custom attribute, name must start with "_"
bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True,
                          export_attributes=True, export_vertex_color="ACTIVE")
```

Read back from the glb: the primitive had `COLOR_0` and `_WIND` next to `POSITION`, `NORMAL`, `TEXCOORD_0`. In all three `export_vertex_color` modes (`MATERIAL`, `ACTIVE`, `NAME`) `COLOR_0` was written in this test; with `MATERIAL` Blender warned that the active colour was not used by the material. Make the colour you want the active one (`me.color_attributes.active_color = attr`) or use `NAME` with `export_vertex_color_name`. `COLOR_0` is the portable carrier; whether the engine importer keeps `_WIND` is an engine question `(unverified)`. Byte colours (`BYTE_COLOR`) are quantised to 8 bits: use float for wind.

Fake wind for renders only: `blender-vegetation/references/grass-groundcover.md` (noise through `Set Position`).

## Collision and scale

Trunk only: a capsule or cylinder matching the trunk. Do not collide the canopy. 1 Blender unit = 1 m; origin at the trunk base, z up, scale applied. Roblox: one mesh is limited to 20,000 tris (engine limit, Creator Hub specifications), and 1 stud is about 0.28 m `(unverified)`.

## Check list

Tris per LOD printed; origin at the base; no loose parts under the ground; `alphaMode` read from the exported glb; wind attribute present and 0 at the trunk base; one billboard render with alpha coverage printed.
