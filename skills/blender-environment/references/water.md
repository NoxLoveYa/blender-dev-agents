# Water: ocean, lakes, rivers, stylised looks

Terrain-based rivers and lakes (carving, flow maps) belong to `blender-terrain`. This file: the water surface and its shading.

## Per style (lexicon water row)

| Style | Water |
|---|---|
| PS1 | flat quad, UV-scrolling 32 to 64 px texture, blended |
| N64 / PS2 | scrolling texture / translucent with env map |
| Dreamcast / GameCube, toon | cel ripples, flat colour |
| Flat low-poly | flat colour, faceted waves |
| Hand-painted | painted foam blended with a texture (Sea of Thieves) |
| Ghibli | painted reflection |
| Realistic game | screen-space reflections, foam, normal maps |
| Photoreal | path-traced, caustics |

## Ocean modifier (5.3.1 identifiers)

Add Modifier > Physics > Ocean (menu path from the manual's navigation, unverified in the GUI); works on any object and generates a new mesh by default (`geometry_mode 'GENERATE'`). `'DISPLACE'` displaces the existing mesh.

| Setting | Property | Notes |
|---|---|---|
| Resolution | `resolution` (default 7), `viewport_resolution` | higher = finer; low gives a faceted look |
| Size | `spatial_size` (50), `size` | metres per tile; repeat with `repeat_x`, `repeat_y` |
| Waves | `wave_scale` (1.0), `wave_scale_min`, `choppiness` (1.0), `wave_alignment`, `wave_direction`, `damping`, `depth` (200) | choppiness sharpens crests |
| Wind | `wind_velocity` (30) | stronger wind, larger waves |
| Time | `time` | keyframe it: `time` 0 at frame 1, 10 at frame 240 |
| Spectrum | `spectrum` | `PHILLIPS`, `PIERSON_MOSKOWITZ`, `JONSWAP`, `TEXEL_MARSEN_ARSLOE` |
| Normals / foam / spray | `use_normals`, `use_foam`, `foam_layer_name`, `foam_coverage`, `bake_foam_fade`, `use_spray`, `spray_layer_name` | foam is stored as a vertex colour attribute |
| Cache / seed | `random_seed`, `is_cached`, `filepath`, `frame_start`, `frame_end` | bake for rendering farms or exports |

Verified: with `resolution 16`, `use_foam True`, `foam_layer_name "foam"` the evaluated mesh had a `foam` attribute (CORNER, BYTE_COLOR) plus UVMap; wave heights ranged -1.0 to +1.2 m at `wave_scale` 1.0, `choppiness` 1.5, `wind_velocity` 15, `time` 2.0. With the default empty `foam_layer_name` the attribute came out named `Attribute` (verified); set a name so the shader's Attribute node finds it.

Foam shading: Attribute node (`attribute_type 'GEOMETRY'`, `attribute_name 'foam'`) -> Color Ramp -> Mix with white, or drive an emission or colour mask. The Ocean modifier cannot be exported to game engines directly: apply one frame, bake to a flipbook, or rebuild the look with a shader (below).

Animation note: in Blender 5.x an Action no longer has `fcurves` directly (it uses layers, strips and slots); keyframing with `keyframe_insert("time", frame=...)` works as before. Linear time: set the F-Curve interpolation to Linear in the Graph Editor (Key > Interpolation Mode, unverified menu path) or add a Cycles F-Curve modifier.

## Realistic water material (Principled)

- Base Color a dark blue-green (0.02, 0.18, 0.25); `Roughness` 0.02 to 0.05; `IOR` 1.333; `Transmission Weight` 1.0 (all socket names verified).
- EEVEE: Material Properties > Settings: `surface_render_method` `'DITHERED'` (default) or `'BLENDED'`; `use_screen_refraction` (screen-space refraction), `thickness_mode` `'SPHERE'` or `'SLAB'`, `refraction_depth`. Scene `use_raytracing` on for reflections and refraction.
- Depth colour: a Volume Absorption node (`ShaderNodeVolumeAbsorption`, inputs `Color, Density, Weight`) in a water volume mesh (a block under the surface) or in the material's Volume output; absorbs red first so deep water turns blue-green.
- Surface detail: two Noise Textures at different scales, moving in opposite directions, into Bump (or a Normal Map for games); wave height from the Ocean modifier.
- Cycles: the same material gives refraction and caustics-like light; real caustics need many samples.

## Stylised and toon water

All verified node types: `ShaderNodeTexVoronoi`, `ShaderNodeMapRange`, `ShaderNodeMix`, `ShaderNodeTexNoise`, `ShaderNodeTexWave`, `ShaderNodeBump`, `ShaderNodeLayerWeight`, `ShaderNodeFresnel`, `ShaderNodeValToRGB`.

Chain for lines and sparkles (4D Voronoi; Jen S Abbott and SouthernShotty tutorials):

`Texture Coordinate(Object) -> Mapping(Scale) -> Mix(Linear Light, B = Noise) -> Voronoi(4D, Feature Distance to Edge, W = time) -> Math(Greater Than, 0.05) or Map Range -> Mix(colour A, colour B) -> Principled/Emission`.

- Animate: add a driver on the Voronoi `W` input: `fcu = node.inputs["W"].driver_add("default_value"); fcu.driver.type = 'SCRIPTED'; fcu.driver.expression = "frame / 48"` (verified). Two layers moving in opposite directions avoid sliding patterns.
- Cel steps: Color Ramp with Constant interpolation, or Shader to RGB -> Color Ramp (EEVEE) on a Diffuse BSDF (Kaicho's toon ocean).
- Toon Ocean: Ocean modifier with low `resolution` for a faceted look, Foam attribute -> Color Ramp, Add Shader.
- Depth bands: two or three flat colours chosen by distance from the shore or ground: see below.
- Flat low-poly: one Principled colour, `Roughness` 0.2, a few Wave modifier or Ocean low-res waves; faceted with Shade Flat.
- PS1: a flat quad with a scrolling texture (animate the Mapping `Location`), vertex alpha at the shore.
- Hand-painted: baked painted foam texture + Mapping offset animation.
- Looks reuse: the Toon Water add-on (Superhive listing, Blender 4.5 to 5.2) does depth bands, foam rings and caustic lines through geometry nodes; it has no refraction or mirror reflection.

## Shore, depth and foam masks

Geometry nodes can write the distance to the shore into an attribute the material reads:

`Group Input(Geometry) -> Store Named Attribute(Name "shore", Float, Point) <- Geometry Proximity(Target = shore object geometry, Source Position) -> Distance`

Verified node and socket names: Geometry Proximity inputs `Geometry, Group ID, Sample Position, Sample Group ID`, property `target_element` `'POINTS'`/`'EDGES'`/`'FACES'`, outputs `Position, Distance, Is Valid`; Store Named Attribute inputs `Geometry, Selection, Name, Value`, `data_type` `'FLOAT'`, `domain` `'POINT'`. Evaluated on a 20 x 20 grid (10 m) with a cube at its edge: the `shore` attribute ran from 0.0 to 5.66 over 441 points (the Object input set with `mod.properties.inputs[id]["value"] = obj`; shader read-back not rendered). Then Attribute node (`'GEOMETRY'`, `"shore"`) -> Map Range -> colour ramp for depth and foam rings. Water needs enough vertices near the shore for the mask to resolve (a dense plane or a subdivided strip).

## Lakes, rivers, waterfalls

- Lake: a plane at a fixed Z cutting the terrain; add an under-water volume block for depth colour; sink the terrain below.
- River: a curve along the bed (Curve to Mesh, or a ribbon from points), UV along length, scrolling normal or foam texture along V; foam lines behind rocks (a mask from Geometry Proximity to rocks).
- Waterfall: a vertical ribbon with streak texture scrolling down, mist as a billboard or particles at the base; splash as an animated sprite sheet.
- Edge flow: UV the ribbon so U is across and V along the flow, then animate the texture offset along V.

## Game and engine notes

- Real-time water is a shader in the engine: export a flat plane with UVs and vertex colours for depth and foam; do not export the Ocean modifier.
- Flipbook: render one loop from above and import as a texture sheet (Toon Water bakes flipbooks).
- Reflection and refraction costs: use screen-space or planar probes only where the camera needs them.

## Traps

- Ocean Time not animated: the sea is frozen.
- A large flat water plane with no vertex density: no waves and no shore mask.
- Transmission in EEVEE without raytracing or screen refraction: opaque or black water.
- Foam attribute name mismatch between modifier and shader.
- Realistic water on a toon style, or toon on a realistic one: choose per style (`blender-style-lexicon`).
