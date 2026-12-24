# Hair with hair curves (Blender 5.3)

Hair Curves exist since Blender 3.3. Everything below was run headless in 5.3.1 unless marked `(unverified)`.
Brush-level steps (sculpt tools) need the GUI and are not verified.

## 1. The 5.0 resolution trap (read first)

A Curves object evaluates each segment with the `resolution` curve attribute. Before 5.0 viewport and EEVEE ignored it;
since 5.0 it is honoured (EEVEE and Viewport release notes: a default hair system from 4.5 renders about 15x more
geometry in 5.0, can run out of memory or fail to display).

Measured in 5.3 (3 curves of 8 points, Curve to Points in Evaluated mode):

| `resolution` attribute | evaluated points |
|---|---|
| missing (new hair has none) | 255 (= 3 x (7 x 12 + 1): the built-in default is 12 per segment) |
| 1 | 24 |
| 3 | 66 |

- Convert to mesh (`bpy.ops.object.convert(target="MESH")`) uses the same count: 2 curves of 6 points gave 122 vertices;
  with Set Spline Resolution 2 they gave 22.
- Fix: put a `Set Spline Resolution` node (`GeometryNodeSetSplineResolution`, inputs `Curve, Selection, Resolution`) in
  the hair modifier stack. Straight hair: 1 or 2. Curls: 3 or 4. Or write the attribute:
  `cd.attributes.new("resolution", "INT", "CURVE")`.
- Check: Spreadsheet, Curve domain, column `resolution`; or the evaluated point count on the Spreadsheet's point domain.

## 2. Create and attach

- Add > Curves > Empty Hair (`bpy.ops.object.curves_empty_hair_add()`). Needs the scalp as the active mesh. Result: a
  Curves object parented to the scalp, `cd.surface = scalp`, `cd.surface_uv_map = "UVMap"`. The scalp must have a UV map.
  Menu wording `(unverified)`; the operator is verified. `bpy.ops.object.curves_random_add` also exists.
- 5.3 also adds a geometry-nodes modifier named `Hair Dynamics` to the new hair. Not studied: gap.
- Re-attach later: `bpy.ops.curves.surface_set()` and `bpy.ops.curves.snap_curves_to_surface(attach_mode="NEAREST")`
  or `"DEFORM"`.
- Legacy particle hair: `bpy.ops.curves.convert_from_particle_system()` (and the reverse `convert_to_particle_system`).
- Python add: `cd.add_curves([8, 8, 8])` appends curves with that many points each (also `resize_curves`,
  `remove_curves`, `set_types`).

## 3. Grooming stack (hair node assets, verified list)

File: `<Blender>/5.3/datafiles/assets/nodes/procedural_hair_node_assets.blend`. Node groups in it: Attach Hair Curves to
Surface, Blend, Braid, Clump, Curl, Displace, Duplicate, Frizz, Generate, Hair Curves Noise, Interpolate, Redistribute
Curve Points, Restore Curve Segment Length, Roll, Rotate, Set Attachment Surface, Set Hair Curve Profile, Shrinkwrap,
Smooth, Straighten, Trim, plus helper groups (Curve Info, Curve Root, Curve Tip, Create Guide Index Map...).
Add through Properties > Modifiers > Add Modifier > Hair (asset menu) `(unverified UI)` or load the file with
`bpy.data.libraries.load(path, link=False)` and use the group in a Nodes modifier.

Typical stack, top to bottom: `Interpolate Hair Curves -> Clump Hair Curves -> Hair Curves Noise -> Set Hair Curve
Profile -> Set Spline Resolution -> Surface Deform (last, if the head deforms)`.

Verified default inputs:

| Group | Inputs worth setting (default) |
|---|---|
| Interpolate Hair Curves | Interpolation Guides 4, Density 10.0, Viewport Amount 1.0, Distance to Guides 0, Resting Surface on |
| Set Hair Curve Profile | Radius 0.01 m (!), Shape 0.5, Replace Radius on |
| Clump Hair Curves | Factor 1.0, Shape 0.5, Tip Spread 0, Existing Guide Map on |
| Hair Curves Noise | Factor 1.0, Distance 0.01, Shape 0.5, Scale 1.0 |

- Trap: default radius 0.01 m is a 2 cm thick strand. Real hair is tens of micrometres; examples used 0.0003 m
  (single source) with Duplicate Hair Curves amount 80 (single source). Pick the radius by render distance.
- Guide to children: an example used 20 children, then 10 combed children on top (80.lv, single source).
- Clump trap: if clumped hair turns into a wreck, untick `Existing Guide Map` and tune the guide mask (anime hair video).
- Density Mask takes a vertex group name; Interpolate needs the Surface and the Surface UV Map.
- Hair-card or mesh conversion: `Curve to Mesh` (`GeometryNodeCurveToMesh`, inputs `Curve, Profile Curve, Scale, Fill
  Caps...`) with a `Curve Line` profile gives a flat strip; see `blender-characters/references/hair.md`.

## 4. Render settings

- Cycles: Render > Curves, `scene.cycles_curves.shape`. UI names (verified enum, 5.3.1): `RIBBONS` = Rounded Ribbons
  (default, fast, fixed subdivision count), `THICK` = 3D Curves (circular geometry, subdivided until smooth, for close
  ups), `THICK_LINEAR` = Linear 3D Curves (faster, can show corners at low resolution, CPU and GPU results differ:
  avoid on mixed-hardware farms). `subdivisions` (power of 2, default 2) applies to ribbons. 5.0 added Linear 3D Curves.
- Viewport / EEVEE shape: `scene.render.hair_type` in `STRAND` (default), `STRIP`, `CYLINDER`. Cylinder (5.0) gives
  thicker curves without the ribbon look and better intersection.
- Every GPU holds all strands: cut children for distant shots before reducing quality (single source).

## 5. Shading: Principled Hair BSDF

`ShaderNodeBsdfHairPrincipled`, Hair Info node (`ShaderNodeHairInfo`) outputs: Is Strand, Intercept, Length, Thickness,
Tangent Normal, Random.

| Setting | Values (verified) | Default |
|---|---|---|
| `model` | `CHIANG`, `HUANG` | CHIANG |
| `parametrization` | `COLOR`, `MELANIN`, `ABSORPTION` | COLOR |

- Chiang inputs: Color (or Melanin set), Roughness 0.3, Radial Roughness 0.3, Coat 0, IOR 1.55, Offset 2 deg
  (0.0349 rad), Random Roughness. Melanin 0.8, Melanin Redness 1.0, Tint white, Random Color 0.
- Huang inputs replace Radial Roughness and Coat with Aspect Ratio 0.85, Reflection, Transmission, Secondary Reflection.
  Manual aspect ratios (via research): Asian 0.8 to 1, Caucasian 0.65 to 0.9, African 0.5 to 0.65.
- Use `MELANIN` for natural colours; add `Random Color` and `Random Roughness` or all strands look identical
  (research summary of the manual and a hair guide).
