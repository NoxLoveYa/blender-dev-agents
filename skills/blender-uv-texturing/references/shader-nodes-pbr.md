# Materials, Principled BSDF and PBR maps (Blender 5.3)

All node types, sockets and enums below were read in 5.3.1. Look nodes up by `node.type`, never by name (names are localised and renamed).

## Material basics

- A material is a node tree: `... -> Principled BSDF (BSDF output) -> Material Output (Surface)`. Since 5.0 every new material has this tree; `mat.use_nodes = True` is deprecated and does nothing (`mat.node_tree` is already set).
- Slots: Properties > Material tab (`object.material_slot_add`); one slot per material; faces choose a slot in Edit Mode: select faces > Assign (`object.material_slot_assign`).
- Lookup by type:

```
mat = bpy.data.materials.new("Stone")
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
out  = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
tex  = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path)
nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
```

Node `type` strings: `BSDF_PRINCIPLED`, `OUTPUT_MATERIAL`, `TEX_IMAGE`, `NORMAL_MAP`, `BUMP`, `DISPLACEMENT`, `SEPARATE_COLOR`, `COMBINE_COLOR`, `MAPPING`, `TEX_COORD`, `UVMAP`, `VERTEX_COLOR`, `ATTRIBUTE`, `VALTORGB` (Color Ramp), `TEX_NOISE`, `TEX_VORONOI`, `AMBIENT_OCCLUSION`, `NEW_GEOMETRY`, `BEVEL`, `MIX` (Mix, `ShaderNodeMix`), `MATH`, `MAP_RANGE`, `CURVE_RGB`, `EMISSION`. Class names to create: `ShaderNodeValToRGB` (not `ShaderNodeColorRamp`), `ShaderNodeMix` with `data_type='RGBA'` (blend types MIX, DARKEN, MULTIPLY, BURN, LIGHTEN, SCREEN, DODGE, ADD...).

## Principled BSDF inputs (5.3, verified list)

Base Color, Metallic, Roughness, IOR, Alpha, Thin Wall, Normal, Weight, Diffuse Roughness, Subsurface Weight / Radius / Scale / IOR / Anisotropy, Specular IOR Level, Specular Tint, Anisotropic, Anisotropic Rotation, Tangent, Transmission Weight (+ Dispersion Scale and Abbe Number), Coat Weight / Roughness / IOR / Tint / Normal, Sheen Weight / Roughness / Tint, Emission Color, Emission Strength, Thin Film Thickness / IOR. Properties: `distribution` GGX or MULTI_GGX; `subsurface_method` (Cycles).

Old tutorials (before 4.0) say Specular, Clearcoat, Transmission, Subsurface Color: map them to Specular IOR Level, Coat Weight, Transmission Weight, and Base Color (see `blender-basics/references/version-changes.md`).

## PBR map to socket table

| Map | Colour space (Image node) | Node chain |
|---|---|---|
| Base Color / Albedo | sRGB | `Image Texture(Color) -> Base Color` |
| Roughness | **Non-Color** | `Image(Color) -> Roughness` |
| Metallic | Non-Color | `Image(Color) -> Metallic` |
| Normal (tangent space, OpenGL / Y+) | Non-Color | `Image(Color) -> Normal Map(space TANGENT, Strength) -> Normal` |
| Height / Displacement | Non-Color | `Image(Color) -> Displacement(Height, Midlevel 0.5, Scale) -> Material Output(Displacement)`; or `-> Bump(Height) -> Normal` for shading-only |
| Ambient occlusion | Non-Color | `Image(Color) -> Mix(Multiply, Factor 1) with Base Color`; not a Principled input |
| Emission | sRGB | `Image(Color) -> Emission Color`; set Emission Strength |
| Alpha / opacity | Non-Color (use the Alpha output of a PNG, or a mask) | `Image(Alpha) -> Alpha`; set Material > Settings > Render Method Dithered or Blended |
| ORM packed (R occlusion, G roughness, B metallic) | Non-Color | `Image(Color) -> Separate Color(mode RGB)`, then Red / Green / Blue to the sockets |
| Vertex colour | linear | `Color Attribute(Color) -> Base Color` (`ShaderNodeVertexColor`, `layer_name`) |

Wrong colour space is the commonest PBR bug: a roughness map left as sRGB looks too light or too dark; a Base Color in Non-Color looks washed out. Set it on the image (`image.colorspace_settings.name = 'Non-Color'`, enum verified) or on the Image Texture node's Color Space dropdown.

Normal map flavours: Blender and glTF use OpenGL (green up). DirectX maps (Unreal, many Substance presets) have the green channel inverted: fix with `Separate Color(RGB)`, then `Math(SUBTRACT, 1.0, Green)`, then `Combine Color(RGB)` (Red and Blue pass through) `-> Normal Map`, or re-export as OpenGL.

`Normal Map` space options (verified): TANGENT, OBJECT, WORLD, BLENDER_OBJECT, BLENDER_WORLD. Use TANGENT for game assets. Tangent maps need a UV map; the `uv_map` property chooses which.

## Image Texture node settings

| Setting | Enum (verified) | Use |
|---|---|---|
| `interpolation` | `Linear`, `Closest`, `Cubic`, `Smart` | Closest for pixel art; Linear default; Cubic smoother, good for bump maps |
| `extension` | `REPEAT`, `EXTEND`, `CLIP`, `MIRROR` | REPEAT for tiling; CLIP for decals; EXTEND for atlases and trims to avoid bleeding |
| `projection` | `FLAT`, `BOX`, `SPHERE`, `TUBE` | BOX with blend for triplanar |
| `image.alpha_mode` | `STRAIGHT`, `PREMUL`, `CHANNEL_PACKED`, `NONE` | PNG with soft edges: Straight; `NONE` ignores alpha |
| `image.source` | FILE, SEQUENCE, MOVIE, GENERATED, VIEWER, TILED | TILED = UDIM |
| `image.colorspace_settings.name` | `sRGB`, `Non-Color`, `Linear Rec.709`... (many ACES / log spaces) | |

Vector input: connect `Texture Coordinate(UV)` (or `UV Map` node with `uv_map` name) -> `Mapping(Location, Rotation, Scale)` -> Image Vector for tiling or offset.

## EEVEE material settings (5.x)

Material > Settings: `surface_render_method` `DITHERED` (no sorting problems, noisy alpha) or `BLENDED` (sorted, can show order errors); `displacement_method` `BUMP` / `DISPLACEMENT` / `BOTH`; `use_backface_culling`; `thickness_mode` `SPHERE` / `SLAB`. `blend_method` (OPAQUE, CLIP, HASHED, BLEND) is deprecated: use `surface_render_method` (verified description string).

## Exports

- glTF 2.0 exporter reads the Principled BSDF when the image nodes plug straight into the sockets (no chained Mix or Math beyond the supported AO case). Bake complex node trees first (`baking.md`).
- FBX exports material names and texture paths; textures need re-linking in the engine.
- Use Closest filtering in the engine too, or the pixel look is lost. See `blender-export`.

## Colour management

- Scene > Color Management > View Transform: `AgX` (default, filmic-like), `Standard` for flat colours that match the texture 1:1 (use for game-style, pixel, toon). Filmic still loads as a legacy colour space; ACES 1.3 / 2.0 views came in 5.0. Details: `blender-render`.
- Painting colours are scene-linear since 5.0 (brush colour picker still edits sRGB).

## Traps

- Texture imported from a path with a `//` relative path moved: Pack or File > External Data > Find Missing Files.
- Normal map strength > 1 behaves differently since 4.0 (better interpolation).
- A material with an Image node whose image is empty renders magenta in Cycles: assign the image.
- Alpha shows black on pixel textures: Alpha Mode Straight and Render Method Dithered; or make a hard cut-out with `Image(Alpha) -> Math(GREATER_THAN, 0.5) -> Alpha`.
