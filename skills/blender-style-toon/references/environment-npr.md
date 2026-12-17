# NPR environments: grass, trees, sky, painted shadows

Property, enum and node names checked in Blender 5.3.1 headless (`t9.py`, `t16.py`); the grass and tree recipes come from tutorials (single source, marked) and were not rebuilt here. Anime-game environments are lit differently from characters: Guilty Gear Xrd background shadows are pre-baked with no global light; Genshin-like environments are more PBR-lit than characters. Pick per project and say which.

## Shading for environments

- Same cel shader as characters (`cel-shading.md`), but let real shadows fall on the ground. For the 5.3 route add Shadow Raycast; for Route A use a Sun with a small `light.angle` (a few degrees) so cast shadows have a clean edge (not measured).
- Standard view transform; world strength low and coloured, so the shadow side does not go black.
- Painted AO on rocks, buildings, trunks: bake to a colour attribute (`mesh.color_attributes.new("AO", "BYTE_COLOR", "CORNER")`, then Cycles `bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")`; enums verified) and multiply it into the base colour in the shader with a Color Attribute node (`ShaderNodeVertexColor`, `layer_name`). Vertex colours keep the mask resolution-free.

## Anime grass (Trung Duy Nguyen, 2026 update, single source)

1. **One blade**: about 16 triangles, pivot at the root, applied transforms at the world origin. Make it double-faced: duplicate all faces, scale slightly (Alt+S), flip normals (`bpy.ops.mesh.flip_normals()`; Mesh > Normals > Flip).
2. **Flat painterly shading**: Data Transfer modifier, source = a flat plane, Face Corner Data, Custom Normals (settings in `anime-face.md`), then apply it and delete the plane. Every blade now shades like the plane, so the field shades as a smooth mass.
3. **Scatter**: the Scatter on Surface modifier (5.x, a geometry-nodes asset modifier added through `object.modifier_add_node_group`, name unverified in this build) with the blade as instance. Density about 300 on a hill, random scale, Z rotation 360 degrees. Apply scale on the ground first.
4. **Shader**: `Diffuse -> Shader to RGB -> Color Ramp` cel, two or three greens, Standard view transform.
5. **Detail without baking from a high mesh**: a tileable normal texture (Non-Color) through a Normal Map node, space World, with the Texture Coordinate node set to **Object** and an empty as the object. Moving the empty moves the pattern; the ground and the grass share it. Mix with the tangent-space normal of the ground using `Mix(Linear Light)` so the ground shading stays.
6. **Wind**: add the motion inside the scatter modifier's node group, driven by time and position. Ground and grass can be separated by a colour attribute, which can be baked to a texture for speed.
7. Turn off shadow casting on the blade (Object > Visibility > Shadow, `visible_shadow = False`) if grass shadows make noise.

Older method (Kristof Dedene, 2.8): a hair particle system rendered as Strips on a sub-divided plane, 5,000 hairs, 2 segments, an Emission shader with a texture that already contains the shadow, flowers as a second particle system. Painted shadows hide the cost.

## Trees and bushes

- Leaf cards with alpha (Mix Shader of Emission or cel and Transparent, `Image.Alpha` as factor); Render Method Dithered.
- Clump the shading: transfer custom normals from a sphere or blob to the canopy so leaves read as one rounded mass with one terminator, not leaf noise (standard technique; Data Transfer with `POLYINTERP_NEAREST`) (unverified here).
- Painted shadow masses in the canopy texture; the cel step then adds one light/shadow split.
- Trunks: cel base, a few painted cracks, no normal maps.

## Sky and clouds

- World colour gradient, saturated blue, plus painted cloud planes with an alpha at the back (BoTW-style).
- **5.3 change**: the Sky Texture sun disc now lights the scene. Old toon scenes can change; turn it off with `sky_node.sun_disc = False` (property verified on `ShaderNodeTexSky`).
- Sky colours stay in Standard view; keep the world strength under 1 unless the sky is the light.

## Water and extras

Flat colour with a cel highlight and painted foam; see `blender-environment` for the water modifier. Foam that blends with a painted texture is the Sea of Thieves approach (`blender-style-stylized`).

## Checklist

- Same light direction for characters and ground (one key, painted shadows agree).
- No photo textures; no hard specular.
- Foliage normals transferred, not smoothed by angle.
- Hull outlines optional on props; skip them on foliage.
