# Procedural materials (Blender 5.3)

Procedural = the shader computes the pattern from coordinates, no image. Good for variation and tiling-free surfaces. For games, bake them to images first (`baking.md`): engines do not run Blender nodes. Node and socket names below were read in 5.3.1.

## Building blocks

| Node (`type`) | Inputs (verified) | Use |
|---|---|---|
| Noise Texture (`TEX_NOISE`) | Vector, W, Scale, Detail, Roughness, Lacunarity, Offset, Gain, Distortion; `noise_dimensions` 1D / 2D / 3D / 4D; `noise_type`; `normalize` | mottling, clouds, bump. Replaces Musgrave (removed in 4.1; no `ShaderNodeTexMusgrave` in 5.3) |
| Voronoi Texture (`TEX_VORONOI`) | Vector, W, Scale, Detail, Roughness, Lacunarity, Smoothness, Exponent, Randomness; `feature` F1, F2, SMOOTH_F1, DISTANCE_TO_EDGE, N_SPHERE_RADIUS | cells, stone, cracks (DISTANCE_TO_EDGE) |
| Gabor Texture (`TEX_GABOR`) | exists in 5.3 | oriented noise (wood, wind, brushed metal) |
| Wave, Brick, Checker, Magic, White Noise | `TEX_WAVE`, `TEX_BRICK`, `TEX_CHECKER`, `TEX_MAGIC`, `TEX_WHITE_NOISE` | patterns |
| Color Ramp (`VALTORGB`) | `color_ramp.interpolation` EASE / CARDINAL / LINEAR / B_SPLINE / CONSTANT; `color_mode` RGB / HSV / HSL | turn a mask into colours; CONSTANT = flat posterised bands |
| Map Range (`MAP_RANGE`) | `interpolation_type` LINEAR / STEPPED / SMOOTHSTEP / SMOOTHERSTEP | remap a mask range, sharpen |
| Mix (`MIX`, `data_type` RGBA / FLOAT / VECTOR) | Factor, A, B | blend two colours or masks |
| Math (`MATH`), Vector Math (`VECT_MATH`; operation `DOT_PRODUCT` exists) | | build masks |
| Bump (`BUMP`), Displacement (`DISPLACEMENT`) | Strength, Distance, Filter Width, Height, Normal / Height, Midlevel, Scale, Normal | fake or real height |
| Ambient Occlusion (`AMBIENT_OCCLUSION`) | Color, Distance, Normal; outputs Color, AO; `samples`, `inside`, `only_local` | crevice darkening; `inside` True for edge/convex wear |
| Bevel (`BEVEL`) | Cycles only | rounded edge normals without geometry |
| Geometry (`NEW_GEOMETRY`) | outputs Position, Normal, Tangent, True Normal, Incoming, Parametric, Backfacing, Pointiness, Random Per Island | masks by normal and curvature (`Pointiness` is a Cycles value) |
| Texture Coordinate (`TEX_COORD`) | outputs Generated, Normal, UV, Object, Camera, Window, Reflection | choose Object for scale-stable textures; Generated for bounding-box-relative |
| Layer Weight (`LAYER_WEIGHT`) | | fresnel and facing masks |
| Object Info (`OBJECT_INFO`) | Random output | per-object colour variation |

5.0 changes: Point Density node removed; Voronoi is several times faster; Sky Texture inputs `sun_direction`, `turbidity`, `ground_albedo` removed. Noise and Voronoi gained Detail, Roughness, Lacunarity (4.0).

## Mask recipes (chains)

| Mask | Chain |
|---|---|
| Slope (snow on top, moss on top) | `Geometry(Normal) -> Vector Math(DOT_PRODUCT, (0,0,1)) -> Map Range(From Min 0.6, From Max 0.9, Clamp) -> Mix Factor` |
| Height gradient | `Geometry(Position).Z (Separate XYZ) -> Map Range -> Color Ramp` |
| Edge wear | `Bevel(Radius 0.01 to 0.03) normal -> Vector Math(DOT_PRODUCT with Geometry Normal) -> Map Range(0.95, 1.0 inverted) -> Mix` (Cycles); or `Ambient Occlusion(Inside on) -> Color Ramp` |
| Crevice dirt | `Ambient Occlusion(Distance 0.1 to 0.5) -> Color Ramp -> Mix(Multiply)` on Base Color |
| Per-object colour variation | `Object Info(Random) -> Color Ramp -> Mix` on Base Color |
| Breakup (kills tiling) | `Noise(Scale 3 to 10, Detail 2 to 4) -> Map Range -> Mix Factor` between two texture samples |
| Brick or tile | `Brick Texture -> Color Ramp (Constant) -> Base Color; Bump(Height)` |

Numbers are starting values (practice), tune by eye with a Viewer or a Color Ramp preview. The Map Range values depend on object scale (Position vs Object coords).

## Layering workflow

1. Base: Principled BSDF with Base Color, Roughness constant.
2. Large variation: Noise (Scale 2 to 5, Detail 3) multiplies or mixes Base Color by 10 to 30 percent.
3. Detail: small Noise or Voronoi into Bump or Roughness.
4. Masks: slope, AO, edge wear as above, through Mix nodes. Name each node with a label (`Slope mask`) and group the mask with Ctrl+G.
5. Output: Material Output. Use `Frame`s and a Reroute only for layout.
6. Instance: share the material across objects; per-object variation through Object Info.

## Stylised procedural helpers

- Posterise: `Color Ramp (Constant)` or `Map Range (STEPPED, Steps 4)`.
- Stepped light: `Shader to RGB` (EEVEE only) then Color Ramp: `blender-npr/references/cel-shading.md`.
- Subtle variation under painted albedo: Noise (high Scale, low Detail) into Roughness and Bump; painted albedo from an image.

## Bake before export

A procedural material cannot ship in glTF or FBX. Bake Diffuse (colour only), Roughness, Normal and AO to images on a UV-unwrapped mesh, rebuild a simple Principled material, then export (`baking.md`, `blender-export`).

## EEVEE and Cycles support

- EEVEE (Next, 4.2+) renders most nodes; Bevel and `Pointiness` are Cycles-oriented (support in EEVEE: unverified); Ambient Occlusion node works in both.
- Procedural displacement real geometry: Cycles with adaptive subdivision (experimental flag `Subsurf.use_adaptive_subdivision` exists, status unverified) or a baked displacement map on dense geometry.

## Traps

- A Noise Texture on a mesh with scale 1000 shows no detail: set Texture Coordinate to Object and mind object scale.
- Colour Ramp in the wrong colour space: masks feeding Roughness stay Non-Color by construction; only images need the setting.
- UV-based procedural masks need a UV map; Generated coordinates break when the bounding box changes.
- Node groups with Python: `nt.nodes.new('ShaderNodeGroup')`, set `node_tree`.
