# Texturing and scatter

Verified in Blender 5.3.1 headless (nodes created, one EEVEE render looked at: green lowlands, grey rock on slopes) unless marked.

## Slope and height blend (shader)

`Attribute(GEOMETRY, "slope").Factor -> Map Range(From 0.05..0.25, To 0..1) -> Mix(RGBA, Factor).` with `A = grass`, `B = rock`;
`Geometry.Position -> Separate XYZ.Z -> Map Range(From 25..45 m) -> Mix(Factor)` with `A = previous mix`, `B = snow`; `-> Principled BSDF.Base Color`.

Node ids: `ShaderNodeAttribute` (`attribute_type = "GEOMETRY"`, `attribute_name`; outputs `Color`, `Vector`, `Factor`, `Alpha`), `ShaderNodeNewGeometry` (outputs `Position`, `Normal`, `Tangent`, `True Normal`, `Incoming`, `Parametric`, `Backfacing`, `Pointiness`, `Random Per Island`), `ShaderNodeMapRange`, `ShaderNodeMix` (`data_type = "RGBA"`; inputs `Factor`, `A`, `B`; replaces Mix RGB), `ShaderNodeSeparateXYZ`, `ShaderNodeVectorMath` (`DOT_PRODUCT` output `Value`).

- Without a geometry-nodes attribute (an imported or displaced mesh): slope = `1 - dot(Geometry.Normal, (0,0,1))`, the same quantity.
- `slope = 1 - cos(angle)`: 10 deg = 0.015, 20 = 0.060, 30 = 0.134, 40 = 0.234, 50 = 0.357, 60 = 0.5. Rock from 18 to 41 degrees is `From 0.05..0.25`.
- Height and slope are world values: `Position` is world space; if the terrain object is not at the origin or is scaled, use the object coordinate (Texture Coordinate > Object) or apply transforms.
- Sharpen a transition with a Color Ramp or Map Range `SMOOTHSTEP`; add noise (Noise Texture, scale 1 to 5, strength 0.1) to the factor so rock edges are not a clean line.
- Geometry-nodes attributes are readable in shaders only while the modifier stays in the stack; for export bake them (below).

## Triplanar for cliffs (no UV stretching)

`Texture Coordinate.Object -> Mapping(Scale 0.05 = a 20 m tile) -> Image Texture(projection BOX, projection_blend 0.25, extension REPEAT)`. `projection` items: `FLAT`, `BOX`, `SPHERE`, `TUBE`; `extension`: `REPEAT`, `EXTEND`, `CLIP`, `MIRROR`; Mapping inputs: `Vector`, `Location`, `Rotation`, `Scale`. Use a different tile per layer (grass, rock, snow) and the slope / height masks above to mix them. Tile size, starting values: 2 to 4 m for close play, 10 to 20 m for aerial views.

## Per style

| Style | Terrain texture |
|---|---|
| PS1 | 128 px tiles, vertex colour for large-scale colour, nearest filtering, grid subdivided by distance |
| Flat low-poly | colour per face from slope / height bands, no textures; Planar dissolve for facets |
| Toon / anime | flat colours + cel ramp, grass cards for the detail |
| Hand-painted | 256 to 512 px painted tiles, painted slope variant, no grunge |
| Realistic | 2 to 4K PBR tiles, 4 to 8 layers by splat map, displacement |

## Splat map for engines (computed from the height array)

Weights per layer from slope degrees and height, normalised to sum 1:

```python
gy, gx = np.gradient(H, spacing); ang = np.degrees(np.arctan(np.hypot(gx, gy)))
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rock = sm(ang, 25, 40); snow = sm(H, 30, 40) * (1 - rock)
grass = np.clip(1 - rock - snow, 0, 1); w = np.stack([grass, rock, snow, np.zeros_like(rock)], -1)
w /= np.maximum(w.sum(-1, keepdims=True), 1e-6)
```

Save the RGBA array as a Non-Color image (`is_data=True`, 8-bit PNG, `color_mode = "RGBA"`): the round-trip error was 0.002. 4 layers per RGBA image; a second image for layers 5 to 8. Engines have their own layouts: Godot Terrain3D uses its own control map (proprietary; export only from the tool, its docs say), Unity and Unreal paint layers inside the editor: give them the masks as images to paint from. For vertex-colour engines or PS1 look, write the same weights to a `FLOAT_COLOR` / `POINT` attribute (`me.color_attributes.new("splat", "FLOAT_COLOR", "POINT")`, `foreach_set("color", ...)`; verified on 66,049 verts).

Bake the procedural material to an image for export (Cycles Bake, Diffuse Color only, `bpy.ops.object.bake`) `(not run)`; the sidecar mask route above is simpler and exact.

## Scatter on terrain (verified counts)

Mine, on the 1 km GN terrain (`Scatter` modifier after the `Terrain` modifier in the stack):
`Group Input.Geometry -> Distribute Points on Faces(Random, Density 0.0004 per m2, Selection = (Named Attribute("slope") < Max Slope) x (Position.Z > Min Height)) -> Instance on Points(Instance = Object Info(Rock, As Instance), Rotation = Distribute.Rotation, Scale = Random Value FLOAT 0.7..1.4) -> Join Geometry (with the terrain) -> Group Output`.

| Mask | Rocks placed |
|---|---|
| none | 425 (about 400 expected for 1 km2) |
| slope < 0.08 | 357 |
| slope < 0.08 and z > 10 m | 6 |

Instance heights followed the surface (10.1 to 30.7 m). `Compare` nodes (`FunctionNodeCompare`, `data_type FLOAT`, `LESS_THAN`, `GREATER_THAN`) feed a Math MULTIPLY as AND.

Ready-made: the essentials `Scatter on Surface` asset (`blender-vegetation/references/grass-groundcover.md`): `Density Method = Amount`, `Amount = 150` placed exactly 150; `Distribution Method = Poisson Disk` with `Minimum Distance` for even spacing (the count with Poisson was not compared). Its `Distribution Mask` field did not respond to a named attribute set from script in my run `(unverified)`: use the node recipe above for masked scatter.

Starting densities, tune by eye (not sourced): trees 0.0001 to 0.001 per m2, rocks 0.0001 to 0.0005, grass 20 to 100 per m2 (instanced, see vegetation). Forest clearing: mask by distance to a path curve (`Proximity`, not run). Rocks themselves: `blender-environment`.

## Checks

Render the terrain from 3 angles with the material; print the share of area per layer (mean of each weight); scatter counts with and without each mask; confirm no instance below the water level or on the steepest 5 % slope.
