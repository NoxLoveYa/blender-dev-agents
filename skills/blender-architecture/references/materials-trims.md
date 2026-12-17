# Materials, trim sheets, wear and ruins

UV tools, texel density basics and baking steps: `blender-uv-texturing`. This file is what architecture adds.

## Choose the texturing method

| Method | Use for | Cost |
|---|---|---|
| Tiling material (brick, plaster, stone) with object or UV mapping | big flat surfaces, floors, walls | repeats show; vary with a second large-scale noise |
| Trim sheet | edges, frames, panels, pillars, mouldings | one material for the kit; planning effort |
| Unique texture or paint | hero pieces, one-off props | memory and time |
| Vertex colour or palette | PS1, low-poly flat, voxel | tiny, no UV work |

Trims texture many pieces from one sheet and cut memory and draw calls: all pieces sharing one material batch together (Zen UV docs, BitSoul). AAA environments use them heavily.

## Trim sheet (planning and layout)

1. Plan strips on paper: each horizontal strip is one surface you will use (top-edge chamfer, panel recess, skirting with a small bullnose, pipe, trim moulding). Do not cross strip boundaries.
2. Size: a 1024 x 4096 sheet can serve a whole corridor set; an 8-strip layout on a 2048 canvas gives 256 px per strip (single source: BitSoul). Use a power-of-two canvas and equal strip heights where possible; tileable along U.
3. Model the high-poly strips as flat geometry above planes of the final strip size; texel density for the kit about 512 px/m (secondary source); hero strips higher.
4. Bake high to low with Selected to Active (set ray distance just above the tallest detail); bake Normal (Tangent), AO (32 or more samples), Roughness and any Metallic or Curvature; then pack Occlusion, Roughness, Metallic into one image if the engine wants an ORM map (`blender-props/references/game-ready.md` has the verified bake call).
5. Apply: UV islands slide only horizontally along a strip; vertical position selects the surface; scale along U beyond 0..1 to repeat. Hotspot mapping automates it (DreamUV free, Zen UV paid; 5.3 compatibility unconfirmed).

Strip placement by script (verified, bmesh):

```python
bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
for l in bm.faces[0].loops:
    l[uv].uv = (0.0 if l.vert.co.x < 0 else 1.0, 0.25 if l.vert.co.z < 0 else 0.375)   # strip v 0.25..0.375
bm.to_mesh(o.data); bm.free()
```

## Tiling materials in nodes

- Brick Texture (`ShaderNodeTexBrick`): properties `offset` (0.5), `offset_frequency` (2), `squash`, `squash_frequency`; inputs `Vector, Color1, Color2, Mortar, Scale, Mortar Size, Mortar Smooth, Bias, Brick Width, Row Height`; outputs `Color, Factor` (verified). Use Factor as a Bump height or a roughness mask.
- Mapping: Texture Coordinate (Object) -> Mapping(Scale) -> texture, so size is in metres and consistent across objects of the same scale; use UV for trims.
- Break repetition: mix two scales of the same texture, or multiply by a very large-scale Noise Texture for dirt variation.
- Layered walls: Mix Color with a mask from a Noise Texture -> Color Ramp (Constant) for patchy plaster over brick.

## Wear and edge detail

- Bevel node (`ShaderNodeBevel`, inputs `Radius, Normal`, `samples` 4) rounds hard edges in the shader without geometry; renders with Cycles, not in EEVEE (unverified here).
- Edge wear mask: Geometry > Pointiness (output exists on `ShaderNodeNewGeometry`, Cycles) or Ambient Occlusion node (`ShaderNodeAmbientOcclusion`, inputs `Color, Distance, Normal`, `only_local`, `inside`) -> Color Ramp -> mix paint over base.
- Game styles: bake AO into the texture or vertex colour; flat low-poly and PS1 use vertex-colour shading on boxes instead of shader wear.

## Ruins and damage (verified)

- Noisy boolean: a boolean cutter (icosphere, subdivisions 4, radius 1) with a Displace modifier using a Voronoi texture (`noise_scale 0.8`, `strength 0.5`, `mid_level 0.5`) cuts a ragged bite from a wall: a 12-tri wall became 354 tris, and the Exact, Manifold and Float solvers gave the same count on these closed shapes. Keep the cutter wire and render-hidden; place bites at corners, tops and mid-wall; vary size.
- Remove modules: delete random pieces in a procedural facade, leave some half pieces; add rubble at the base (small low-poly rocks scattered, `blender-environment/references/set-dressing.md`).
- Collapsed arch or leaning pillar: rotate the piece 2 to 10 degrees off axis and sink it; a pillar base clipped into the ground.
- Broken edges on trims: Displace by a texture on the high-poly strip before baking.
- Overgrowth: a vegetation scatter on top faces with a slope mask (`blender-vegetation`), moss as a second material mask driven by a Normal-Z test (`blender-environment/references/set-dressing.md`).
- Game target ranges: ruins add tris fast (the 354-tri wall); apply the stack, decimate dissolve and re-check `check_kit` only on pieces that still snap.

## Per-style notes (building row of the lexicon)

- PS1: box shells, modular 128 px texture, vertex-colour AO.
- N64: boxes with fog; DC and GC: cel boxes with outline; PS2: modular 256 to 512 px.
- Low-poly flat: boxes with vertex-colour panels, palette texture.
- Hand-painted: painted modular textures; hero details painted, no grunge overlays.
- Realistic game: modular 2 to 4K, trim sheets, decals; photoreal: scanned or detailed modular, displacement.

## Traps

- Island crossing a strip boundary: bleeding and visible seams; leave a few pixels of padding between strips (common practice, number unverified).
- Mipmaps bleeding between strips: pad strips and set the engine's mip bias; for pixel styles use Closest filtering.
- Tiling material stretched on a scaled piece: apply scale first.
- Normal map from a trim baked without tangent space matching the engine: re-check in the engine (`blender-export`).
