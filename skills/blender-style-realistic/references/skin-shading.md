# Skin shading (Cycles, Principled BSDF, Blender 5.3)

Settings below were read from a fresh Principled BSDF in headless 5.3.1. Method and radius guidance from the Blender
5.3 manual (Principled BSDF) and the 5.0 / 5.2 Cycles release notes.

## 1. Node chain

`Image Texture(albedo, sRGB) -> Principled BSDF(Base Color)`, `Image Texture(roughness, Non-Color) -> Roughness`,
`Image Texture(height, Non-Color) -> Displacement(Height, Midlevel 0.5, Scale) -> Material Output(Displacement)`,
`Normal Map(Tangent) -> Principled(Normal)` for the baked fine detail.
Material > Settings > Displacement: `material.displacement_method` in `BUMP, DISPLACEMENT, BOTH`.

## 2. Subsurface block

| Input | Python name | Value to use | Default in 5.3 |
|---|---|---|---|
| Method | `p.subsurface_method` | `RANDOM_WALK_SKIN` (UI: Random Walk (Skin)) | `RANDOM_WALK` |
| Weight | `inputs["Subsurface Weight"]` | 1.0 (manual: only 0 or 1) | 0.0 |
| Radius | `inputs["Subsurface Radius"]` | leave (skin mode adapts it to the colour) | (1.0, 0.2, 0.1) |
| Scale | `inputs["Subsurface Scale"]` | 0.005 m start, raise for softer | 0.005 |
| IOR | `inputs["Subsurface IOR"]` | 1.4 (skin mode only) | 1.4 |
| Anisotropy | `inputs["Subsurface Anisotropy"]` | 0.0 to 0.8 (compare) | 0.0 |

- Method enum values: `BURLEY, RANDOM_WALK, RANDOM_WALK_SKIN, RANDOM_WALK_LEGACY` (verified). What the 5.3 manual says of each:
  Christensen-Burley is less accurate than Random Walk but can resolve noise faster; Random Walk is Cycles only and best
  on closed meshes (overlapping faces and holes cause problems); Random Walk (Skin) is Cycles only, adjusts the radius
  from the colour texture, enters the surface with a mix of diffuse and specular transmission using a custom IOR, and
  keeps more surface detail and colour; Random Walk (Legacy) keeps the old albedo mapping and the manual says it will be removed.
- Radius channels map X, Y, Z to R, G, B (manual).
- Set the method first: the `Subsurface IOR` socket is disabled (hidden from name lookup) in every other method.
- The manual says skin measured about 0.8 anisotropy. 5.2 remapped anisotropy and radius scaling and allows negative
  values: do not paste numbers from older tutorials, compare against your reference photo.
- 5.0: Random Walk uses multiple bounces (less dark artifacts, slower). 5.2: older files are auto-converted to
  Random Walk (Legacy) mode so they keep their look. Switch them to Skin by hand and re-tune.
- Radius examples in the wild (1.0 / 0.4 / 0.2, or 0.575 / 0.894 / 0.376) are from older Random Walk (single weak
  sources). Red scatters deepest: keep R > G > B.
- Cycles only: the manual marks Random Walk, Skin and the IOR / Anisotropy sockets "Cycles only". EEVEE iterates
  quickly but its subsurface is a different approximation: judge SSS in Cycles.
- Scale is in scene units. A head modelled 10x too big (or in cm) has the wrong softness (too hard or too waxy). Check Dimensions.
- Python: `p.subsurface_method = "RANDOM_WALK_SKIN"; p.inputs["Subsurface Weight"].default_value = 1.0`.
- **Thin Wall** (5.2; boolean input `inputs["Thin Wall"]`, verified): the surface becomes a zero-thickness sheet, and Subsurface Radius, Scale and Method are ignored. Use it for paper, leaves and window sheets, not for face skin. In EEVEE set Thickness to 0 and the thickness mode to Slab (release notes and manual).

## 3. Surface layers

- Roughness: not uniform. Drive it from a map or noise (roughness 0.4 to 0.5 is a common start, our default; forehead,
  nose and cheeks differ). `inputs["Specular IOR Level"]` default 0.5 is right for skin; leave Specular Tint white.
- Fine peach fuzz: Sheen Weight 0.05 to 0.2 `(our start, unverified against reference)`; oily or wet: Coat Weight
  with Coat Roughness 0.03 (default).
- Albedo: avoid pure white or pure black; compare it on a neutral grey card render.

## 4. Detail order (from the Ghost Studios and Sina Sinaie chapter lists)

Multires pores and wrinkles -> base colour (lips, ears, nose redder) -> SSS -> freckles. Freckles as a procedural mask:
`Noise Texture` or `Voronoi Texture` -> `Color Ramp` (narrow range) -> mask on the Base Color mix. Lips get their own
texture. Only chapter lists were retrievable, no spoken steps.

Region masks (Blender Studio): copy bone weights to attributes and read them with an `Attribute` node
(`ShaderNodeAttribute`, verified to exist) as the factor that blends baked wrinkle or shape maps into the material, so only the active expression shows.

## 5. Checks

- Wax: Subsurface Scale or radius too high, or no roughness variation. Stone: Weight 0 or scale too small.
- Glowing ears and nostrils are normal in a back light; blown-out ones mean the key is too strong or the scale too big.
- Render the same crop as your reference photo, same lens, same light (`lookdev.md`).
- Black or noisy skin after switching method: check the Subsurface Weight is 1 and the mesh is closed (Random Walk
  works best on closed meshes; holes and overlapping faces cause trouble, per the manual).
- 5.0 displacement change: with displacement on, the Normal Map node uses the undisplaced normal and tangent. A normal
  map baked together with its matching displacement is correct; a mismatched pair looks wrong.
