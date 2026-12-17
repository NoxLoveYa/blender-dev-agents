# Leaves and canopy

Verified in Blender 5.3.1 headless unless marked.

## Canopy per style

| Style | Canopy | Texture | Shading |
|---|---|---|---|
| PS1 | 3 crossed cards (6 tris) up to 5, trunk 6 sides: whole tree 26 tris with caps | 32 to 64 px alpha 0/1, `Closest` | vertex colour light, no normals tricks |
| Flat low-poly | 3 to 7 icosphere clusters (subdivisions 1 = 20 tris each) or cones | none, flat colour per cluster | flat shading, 2 to 3 greens |
| Toon / Ghibli | 5 to 12 rounded clusters or many cards, 500 to 3,000 tris | painted leaf blob, soft or crisp edge | normals from a proxy sphere, then cel ramp |
| Hand-painted | clusters with card fringe | 256 to 512 px painted masses, no grunge | proxy-sphere normals, soft light |
| Realistic | alpha cards from an atlas, 2K | PBR leaf atlas | real normals, translucency |

## Alpha card material (cutout)

```python
mat = bpy.data.materials.new("leaf"); mat.use_nodes = True   # use_nodes warns: removed in 6.0
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = "Closest"
rnd = nt.nodes.new("ShaderNodeMath"); rnd.operation = "ROUND"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(tex.outputs["Alpha"], rnd.inputs[0]); nt.links.new(rnd.outputs[0], bsdf.inputs["Alpha"])
mat.use_backface_culling = False
mat.surface_render_method = "DITHERED"        # items: DITHERED, BLENDED
```

- `Texture alpha -> Math(ROUND) -> Alpha` exports to glTF as `alphaMode: MASK`. A plain alpha link exports as `BLEND` (read from the exporter source, not exported here). The alternative `X < cutoff -> 1 - X` chain exports with that cutoff (exporter source).
- `mat.blend_method` and `mat.alpha_threshold` still exist as legacy properties; use `surface_render_method`.
- Interpolation items: `Linear`, `Closest`, `Cubic`, `Smart`. Pixel styles use `Closest`.
- Procedural alpha atlas (no downloaded assets): `img = bpy.data.images.new("leaf", 64, 64, alpha=True)`, fill a float32 array of shape (h, w, 4), `img.pixels.foreach_set(arr.ravel())`, `img.pack()`. Paint a blob, a clover of 3 to 5 lobes or a fringe; leave a 2 px transparent border so mip-maps do not bleed.

## Crossed cards (PS1)

Three quads of 1.6 x 1.6 m rotated 0, 60 and 120 degrees about Z, built with `from_pydata`, UVs set with `mesh.uv_layers.new()` then `uv.data.foreach_set("uv", flat_list)` per corner (0,0 1,0 1,1 0,1). Verified: 12 verts, 6 tris, 12 UV loops. Join with the trunk (`bpy.ops.object.join()`) to get one object: 11 polys, 26 tris, 2.9 m tall. Add a `BYTE_COLOR` / `CORNER` colour attribute (`me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")`) for baked vertex light.

## Clusters with normals from a sphere (toon, Ghibli, hand-painted)

Why: a cluster of lumps lit with its own normals looks like a bumpy cauliflower. Normals that all point away from the canopy centre give one soft, readable light side and shadow side.

```python
mod = canopy.modifiers.new("NormalTransfer", "DATA_TRANSFER")
mod.object = proxy                      # UV sphere, radius about the canopy radius, at the canopy centre
mod.use_loop_data = True
mod.data_types_loops = {"CUSTOM_NORMAL"}
mod.loop_mapping = "POLYINTERP_NEAREST" # items: TOPOLOGY, NEAREST_NORMAL, NEAREST_POLYNOR, NEAREST_POLY, POLYINTERP_NEAREST, POLYINTERP_LNORPROJ
bpy.ops.object.modifier_apply(modifier="NormalTransfer")   # canopy.data.has_custom_normals -> True
```

Set the canopy faces smooth first (`me.shade_smooth()`; `shade_flat()` reverses it). Test: 7 icosphere clusters (140 faces), proxy sphere radius 1.4: mean dot(radial direction, corner normal) = 0.990, minimum 0.971. Read them with `me.corner_normals[i].vector`. UI path: Properties > Modifiers > Add Modifier > Edit > Data Transfer > Face Corner Data > Custom Normals > Object = the sphere, Mapping = the `POLYINTERP_NEAREST` entry (menu and labels unverified). Auto Smooth no longer exists (removed 4.1), so nothing else to switch on.

- For a video-style scene, keep the Data Transfer last in the stack, so generated copies inherit the normals (Trung Duy Nguyen's grass video).
- Moving the proxy sphere and re-applying re-lights the whole tree: keep the sphere as a child of the tree in a hidden collection until export.
- Geometry-nodes alternative (leaf cards, no apply): `Set Mesh Normal` with `mode = FREE`, `domain = CORNER`, input `Custom Normal` = `normalize(Position - canopy_centre)`. Verified on 307 realized card polys. The node has modes `SHARPNESS`, `FREE`, `TANGENT_SPACE`.
- Export: glTF writes the custom normals when `export_normals` is on (default).

## Toon canopy material (EEVEE)

`Diffuse BSDF -> Shader to RGB -> Color Ramp (Constant, 2 stops, light stop at 0.5) -> Emission -> Material Output`. Node ids: `ShaderNodeBsdfDiffuse`, `ShaderNodeShaderToRGB`, `ShaderNodeValToRGB` (`color_ramp.interpolation = "CONSTANT"`), `ShaderNodeEmission`. Set Color Management > View Transform to `Standard` so painted colours stay true (the default is `AgX`, which shifts them). Shader to RGB works in EEVEE only. Rendered once in EEVEE: flat two-tone result.

## Camera-facing cards and painted fringes

- A fringe of cards around a lump of solid geometry hides the lump's silhouette: use 20 to 60 cards, scale 0.6 to 1.2 randomly, rotation from the surface normal.
- In geometry nodes `Distribute Points on Faces` outputs `Rotation`; feed it to `Instance on Points` and the card's local Z follows the surface normal (verified in `procedural-trees-gn.md`).
- Cards that always face the camera (3DArt anime tree article: `Rotate Instances` toward the camera in geometry nodes) are for renders. In a game a normal-facing card is cheaper than a billboard shader. (article, not run)

## Checks

Print tris, card count and overlap: more than about 3 alpha layers stacked on a pixel is costly overdraw (rule of thumb). Render the canopy from the side, not only the front. For toon trees, render with the sun moved 90 degrees: the light side must follow the sun smoothly across the whole canopy.
