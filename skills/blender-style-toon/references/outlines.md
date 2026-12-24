# Outlines: inverted hull, Line Art, Freestyle, compositor

Verified in Blender 5.3.1 headless (`t4.py`, `t5.py`, `t11.py`, `t13.py`) unless marked.

## Which method

| Method | Works in | Good | Bad |
|---|---|---|---|
| Inverted hull (Solidify) | Eevee, viewport and render | Cheap, live in the viewport, per-vertex width, per-material colour, used by Genshin and Guilty Gear Xrd | Silhouette only (no inner lines); gaps on hard edges; double mesh; needs the culling trick |
| Line Art (Grease Pencil) | Eevee, Cycles | Silhouette, crease and intersection lines, hand-drawn look with modifiers (Noise, Simplify, Thickness) | Lines are strokes: set radius per resolution; separate object per character helps; slower on heavy scenes |
| Freestyle | Final render only, Eevee and Cycles | Thin pixel-exact lines, edge marks, per-lineset colour | No viewport preview; width is in pixels, so set the resolution first; little control per object |
| Compositor (Z or Normal pass -> edge filter) | Final render | Uniform width in screen space | Width fixed in pixels, ignores material colour (unverified chain) |

Characters in game-style anime: inverted hull. Film or comic looks: Line Art or Freestyle.

## Inverted hull

1. Two material slots on the body: surface, then outline (an Emission shader in a dark colour, not pure black: try `(0.05, 0.02, 0.03)`).
2. Outline material: **Backface Culling on** (`material.use_backface_culling = True`). Material Properties > Settings > Backface Culling.
3. Solidify modifier: Thickness 0.01 to 0.04 scene units on a 2 m character (about 1 to 2 percent of height), **Normals > Flip on** (`use_flip_normals`), **Materials > Material Offset 1** (`material_offset`), Offset 1 (or -1; both worked with Flip on).
4. Object > Visibility > Shadow off for the hull if it shadows the body (`visible_shadow`). The same object holds body and hull, so prefer no cast shadow on anime characters anyway.

Measured on a sphere (9,216 px render, dark pixels):

| Setup | Result |
|---|---|
| Flip off, either offset | no outline (0 dark px) |
| Flip on, offset +1 or -1, thickness +0.06 | outline (about 105 dark px) |
| Flip on, Backface Culling **off** on the outline material | whole body dark (2,968 dark px) |
| Same setup rendered in Cycles | whole body dark |

Traps:
- Solidify offsets along **geometric** vertex normals. Edited custom normals (face proxy transfer) do **not** move the hull (measured), so face normal editing does not break the outline. Guilty Gear Xrd stores a separate normal set for its hull for the same reason.
- Several materials: put an outline slot after each surface slot and use Material Offset to point at it, or join a ready "solidify outline" object (Lightning Boy shader 2.0 uses offset -1 so each outline reads the slot above it) (single source). A forgotten slot makes the hull take the next surface material.
- Thin parts (glasses, hair tips) and eyes: add them to a vertex group and assign it to Solidify's Vertex Group (`vertex_group`, `invert_vertex_group`, `thickness_vertex_group` for the minimum factor). `thickness_clamp` limits the width on sharp corners; try `use_quality_normals` (High Quality Normals: more even thickness, slower; property verified) if the hull has gaps.
- **Dark specks at mouth corners and eyelids in expressions**: the hull is pushed through the folded skin. Give the face its own hull object and delete its faces around the lips, mouth corners and lids. That hull object needs only the shell: Solidify also writes a copy of the original skin, which lies exactly on the face and flickers through it; delete it (measured on two characters).
- Interior overlaps (helmet on head) cause hull lines through the mesh: fix geometry or exclude with the vertex group.
- Thickness is in object space: apply scale (`Ctrl+A > Scale`) or the width differs per part.
- Width by distance: a world-unit hull gets thinner on screen as the camera moves away. That is correct for close-ups; for constant screen width use Freestyle or a compositor edge.
- Light-reactive width (Lightning Boy Part 2): drive the hull's colour or a mix factor by light intensity so lines thicken near lamps (single source).
- Cycles: the hull needs a different trick (a Transparent/Emission mix by Geometry.Backfacing and Light Path.Is Camera Ray) (single source, dybTdt9WXts, unverified in 5.3).

## Line Art (Grease Pencil 3, Blender 5.x)

```python
bpy.ops.object.grease_pencil_add(type="LINEART_OBJECT")  # or LINEART_COLLECTION, LINEART_SCENE
gp = bpy.context.object; lam = gp.modifiers[0]           # type 'LINEART'
lam.source_type = "OBJECT"; lam.source_object = body     # COLLECTION, OBJECT, SCENE
lam.use_contour = True; lam.use_crease = True            # crease_threshold sets the crease angle
lam.radius = 0.03                                        # default 0.0025 vanishes at low resolution
```

- Measured: default radius 0.0025 gave no visible line at 96 px; radius 0.03 at 384 px gave 1,472 dark px. Scale the radius with resolution and camera distance.
- Silhouette-only plus interior: one Line Art with contour only (silhouette layer, black), a second with crease and material edges (interior layer). XippoArt adds a Simplify modifier, 2 iterations (`GREASE_PENCIL_SIMPLIFY`), to smooth strokes (single source).
- Other props: `use_intersection`, `use_material`, `use_edge_mark`, `use_loose`, `use_light_contour`, `silhouette_filtering` (NONE, GROUP, INDIVIDUAL), `fill_strokes`, `target_layer`, `target_material`, `opacity`, `use_back_face_culling`.
- Options added or worth knowing (property names verified in 5.3.1; behaviour from the 5.3 manual):
  - Cost: every Line Art modifier runs its own full occlusion pass, so several modifiers slow a scene a lot. Turn on `use_cache` on the second and later ones; they then reuse the first one's data and some settings become unavailable.
  - Shadows and lit regions: `light_contour_object` (the light), `use_light_contour` (light/shadow border lines), `use_shadow` (cast shadow lines), `shadow_camera_size` / `shadow_camera_near` / `shadow_camera_far` (the light's shadow camera), `shadow_region_filtering` = `NONE`, `ILLUMINATED`, `SHADED` or `ILLUMINATED_ENCLOSED` (Illuminated (Enclosed Shapes): lit regions closed into shapes, for filled toon shadows with `fill_strokes`).
  - Overlap: `use_overlap_edge_type_support` gives each matching edge type its own stroke; `use_edge_overlap` (Overlapping Edges as Contour) draws coincident edges such as Edge Split seams, at a speed cost.
  - Crease angle priority: object Line Art crease override, then the mesh auto smooth angle, then the modifier's `crease_threshold`.
- Per object: Object Properties > Line Art, `object.lineart.usage` (INHERIT, INCLUDE, OCCLUSION_ONLY, EXCLUDE, INTERSECTION_ONLY, NO_INTERSECTION, FORCE_INTERSECTION). Per material: `material.lineart`.
- Variation: Noise (`GREASE_PENCIL_NOISE`), Thickness, Offset, Length, Tint modifiers for wobble and tapered strokes.
- 5.0 rewrote Grease Pencil (v3); old GP2 tutorials and scripts break. 5.2 added Fill Strokes on Line Art.

## Freestyle

```python
scene.render.use_freestyle = True                          # Render Properties > Freestyle
vl = scene.view_layers[0]; vl.use_freestyle = True
ls = vl.freestyle_settings.linesets.new("lines")
ls.select_silhouette = ls.select_border = ls.select_crease = True
ls.linestyle.thickness = 3; ls.linestyle.color = (0, 0, 0)  # pixels
```

- Measured: 318 dark px on the test sphere. `bpy.ops.mesh.mark_freestyle_edge` marks edges (Edit mode > Edge > Mark Freestyle Edge, menu path unverified); `select_edge_mark` selects them.
- Thickness is in pixels of the final image: set the resolution first, then the width (XippoArt).
- The Spider-Verse look is not accurate Freestyle; use Line Art or hand-drawn Grease Pencil for control.

## Compositor edge (unverified chain)

Render Layers Normal or Z pass -> Filter -> Color Ramp -> Alpha Over on the image. Node idnames verified in 5.3: `CompositorNodeFilter` (type is an input socket named `Type`), `CompositorNodeAlphaOver`, `CompositorNodeBlur`, `CompositorNodeDilateErode`. Scene compositor tree: `scene.compositing_node_group` (5.x; Mix and Color Ramp are `ShaderNodeMix` and `ShaderNodeValToRGB`).
