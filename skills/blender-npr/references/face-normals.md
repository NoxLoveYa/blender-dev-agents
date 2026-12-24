# Clean light on a face: custom normals, face shadow map (SDF)

Shading only: clean normals do not save a head with wrong proportions, so check the shape first (`blender-characters`).

First rule out the rest: one light, shadows off, plain material. A blotch that stays comes from normals or topology.

Verified in Blender 5.3.1 headless unless marked. A cel shader on stock normals gives a blobby terminator across the cheek and nose. Fix it with normals (any light angle, works on the whole body) or with a face shadow map (robust, face only, one light height). Guilty Gear Xrd edited the normals on every major feature and said the face "looks clean from any light angle".

## Custom normals

| Method | Steps | Result |
|---|---|---|
| Flatten | Edit mode, select one vertex or face on a plane facing front, Mesh > Normals > Copy Vector (`bpy.ops.mesh.normals_tools(mode='COPY')`), select the face skin, `mode='PASTE'` | Face is all lit or all dark; no cheek shape. Fastest. |
| Proxy sphere | Subdivided cube or sphere over the head as source; Data Transfer on the head | Soft, round terminator. Best default. |
| Proxy body | Same with a simplified body mesh with Subdivision | Whole-body smooth cel shading (Guilty Gear Xrd route) |
| Normal Edit modifier | `NORMAL_EDIT`, mode RADIAL or DIRECTIONAL, `target` object, `mix_factor`, `vertex_group` | Radial from an empty = spherical; directional = one direction |
| Point Normals | Edit mode, `bpy.ops.mesh.point_normals(mode='COORDINATES', target_location=(x,y,z), spherize=True, spherize_strength=1.0)` | One-shot spherize on the selection |

Traps:
- **Copy Vector needs a selection that carries exactly one normal** (one vertex or one face). With a whole mesh selected it errors "Can only copy one custom normal, vertex normal or face normal" (measured). Paste can then target many faces.
- Data Transfer settings (`DATA_TRANSFER`): `object` = proxy, `use_loop_data = True` (UI: Face Corner Data), `data_types_loops = {'CUSTOM_NORMAL'}`, `loop_mapping = 'POLYINTERP_NEAREST'` (UI: Nearest Face Interpolated), `vertex_group` = the face skin so hair and ears keep their own normals. Measured: head normals deviate from the proxy sphere by 0.001 (1 minus dot), against 0.238 without the transfer.
- **Rigged heads**: the Armature modifier recomputes normals, so edits fade as the head turns. Duplicate the head, delete the Armature modifier on the copy, then on the original place Data Transfer **after** Armature with `object` = copy and `loop_mapping = 'TOPOLOGY'`. For hair covers use mapping `POLYINTERP_LNORPROJ` (UI: Projected Face Interpolated) so normals survive deformation.
- Since 4.1 custom normals no longer need Auto Smooth; `Mesh.has_custom_normals` tells whether they exist and `Mesh.normals_split_custom_set(list_of_vectors_per_corner)` writes them. Shade Smooth first (`bpy.ops.object.shade_smooth()`).
- Solidify outlines ignore custom normals (measured), so the hull stays intact.
- Eye iris and highlights: set their normals toward the camera, mirror to the other eye.
- To see normals: Overlays > Mesh Edit Mode > Normals (custom normals, corner display).

## Blockout (2AM, single source)

No Subdivision on the face blockout. Loop layout about 3 x 2 loops for the chin and 2 x 7 for the rest of the face. Mirror on X. Place a UV sphere guide, snap with Face Nearest (`tool_settings.snap_elements = {'FACE_NEAREST'}`, verified enum) and sculpt the face onto it. Knife the outline of the wanted cheek shadow into the mesh: the shadow edge then follows real edges.

## Face shadow map (SDF)

Idea: the face receives no real shadow. A texture stores, per texel, the light angle at which it turns dark. The shader turns the light direction into an angle, compares, and mirrors U when the light is on the other side. One texture covers every yaw; it fixes one light height.

Chain, verified on a plane with a linear test texture, for a head object facing -Y (Blender front):

```
Light Evaluation.Direction -> Vector Transform(Vector, World -> Object) -> Separate XYZ
side  = X ;  front = -Y
angle01 = Math(Arccosine)( front / sqrt(X*X + Y*Y) ) / pi        # 0 = light in front, 1 = behind
flip   = Math(Greater Than)(X, 0)
u'     = Mix(Float)(Factor = flip, A = 1 - u, B = u)
sdf    = Image Texture(Combine XYZ(u', v, 0)).Color              # image colour space Non-Color
lit    = Math(Greater Than)(sdf, angle01) -> Color Ramp(Constant) -> Mix Multiply with Light Info.Color
       -> Light Accumulation.Diffuse Light
```

Measured lit fraction along the middle row: light in front 100 percent; right 45 degrees about 70 percent, right 90 about 50 percent, behind-right 45 about 20 percent; left lights mirror. Flip the comparison if your texture is stored inverted.

- Direction points **to** the light in world space (measured). Object space follows the head only if the face mesh is a rigid child of the head bone or object. A skinned face keeps the unrotated object matrix: drive two Combine XYZ values (forward and right vectors) from the head bone with drivers (`socket.driver_add("default_value")` works on node sockets, rest unverified).
- UVs: mark the face boundary loop as a seam, unwrap Angle Based, rotate the island upright, symmetric and centred on U = 0.5. Leave out hair, mouth interior and lashes. Texture used only on skin and the sclera.
- Painting the map: draw 7 to 9 black and white shadow shapes for light angles, then combine them into one gradient (SDF) image. Tools (single source): https://github.com/ReefSnax/blender-sdf-face-shadow-baker and https://github.com/xht8723/Anime-SDF-Gen.
- **Python trap**: pixels written to a new image with `image.pixels = ...` did not reach the Eevee render until the image was saved to disk and loaded again (measured).
- Export: this shader does not survive glTF. Rebuild it in the engine or bake looks per frame.

### Seven-image alternative (2AM, single source)

Paint 7 shadow images, one per light angle, switch by light yaw with Math Greater Than as the threshold. Easier to author, less flexible between angles, weaker export.

## Pick

| Need | Use |
|---|---|
| Whole character clean under moving light, rigged | Proxy normals (face and body) |
| Face must never blotch, light moves around the head | SDF |
| Fixed shot, fast | Flatten normals, or paint the shadow into the texture |
