# A.N.T. Landscape (extension)

Verified in Blender 5.3.1 headless with extension `antlandscape` 0.2.0 (GPL-2.0-or-later, Blender 4.2+, from extensions.blender.org). It is not bundled with Blender 5.x: install it first.

## Install and find it

- Edit > Preferences > Get Extensions > search "A.N.T." > Install (needs Online Access). Offline: drag the extension zip onto Blender, or Install from Disk.
- Headless: `bpy.ops.extensions.package_install_files(filepath=zip, repo="user_default", enable_on_install=True)`. A `--factory-startup` run does not keep the enable flag: in each script call `addon_utils.enable("bl_ext.user_default.antlandscape", default_set=False)`.
- Where: Add > Mesh > Landscape; sidebar (N) > Create tab > panels Landscape, Landscape Tools, then (with a landscape selected) Landscape Main, Landscape Noise, Landscape Displace. Weight Paint mode > Weights > Landscape Eroder.
- Operators: `mesh.landscape_add`, `mesh.ant_landscape_regenerate`, `mesh.ant_displace` (displace any mesh), `mesh.ant_slope_map`, `mesh.eroder`.

## Make a landscape from a script

```python
bpy.ops.mesh.landscape_add(refresh=True, ant_terrain_name="Land",
    subdivision_x=128, subdivision_y=128, mesh_size_x=1000.0, mesh_size_y=1000.0,
    noise_type='ridged_multi_fractal', random_seed=3, noise_size=0.75, noise_depth=12,
    offset=0.88, gain=4.2, height=100.0, height_offset=0.0,
    maximum=500.0, minimum=-500.0, edge_falloff='3', falloff_x=2.0, falloff_y=2.0)
```

- **`refresh=True` is required in a script.** Without it `execute` returns `PASS_THROUGH` and makes nothing (the UI sets it in `invoke`).
- **Height is clamped by `maximum` and `minimum` (defaults 1.0 and -1.0).** `height=100` on a 1000 m grid gave z 0 to 1.0; with `maximum=500` it gave 142.5. Output heights are in Blender units after clamping: size the clamp to your real height range.
- Default `subdivision_x/y` 128 gives 16,384 vertices; `mesh_size_x/y` are in metres (Blender units). Spacing = size / subdivisions.
- Presets (32 shipped: mountain_1, mountain_2, canyons, canyon, volcano, dunes, mesa, lakes_1, river, planet ...) are Python files `presets/operator/mesh.landscape_add/<name>.py` of `op.key = value` lines. From a script, parse each line with `ast.literal_eval` and pass the dict as keywords, then override size. In the UI: the preset dropdown at the top of the operator panel. Presets are tuned for a 2 m grid: `mountain_1` on 2000 m still gave 0.56 m of height, so raise `height` and `maximum` or scale Z afterwards.
- `edge_falloff` is an enum `'0'` to `'3'` (default `'3'`; labels unverified); `falloff_x/y` set the width and `edge_level` the height at the edge: use it to make an island or a tile that fades out.
- Regenerate after editing the parameters in the sidebar with Regenerate (`mesh.ant_landscape_regenerate`); the settings live in `ob.ant_landscape`.

## Noise settings that matter

`noise_type` items: `multi_fractal`, `ridged_multi_fractal`, `hybrid_multi_fractal`, `hetero_terrain`, `fractal`, `turbulence_vector`, `variable_lacunarity`, `marble_noise`, `shattered_hterrain`, `strata_hterrain`, `ant_turbulence`, `vl_noise_turbulence`, `vl_hTerrain`, `distorted_heteroTerrain`, `double_multiFractal`, `rocks_noise`, `slick_rock`, `planet_noise`, `blender_texture`. `basis_type` includes `BLENDER`, `PERLIN_*`, `VORONOI_F1..F4`, `VORONOI_CRACKLE`, `CELLNOISE`. Controls: `noise_size` (feature size), `noise_depth` (octaves, 8 default), `dimension`, `lacunarity`, `offset`, `gain`, `random_seed`, `height`, `height_invert`, `height_offset`, `strata` (terracing), `sphere_mesh` (planet), `tri_face`, `water_plane` and `water_level`.

Quick looks (names suggest, not compared in ANT here `(unverified)`): ridged = sharp ridgelines; hetero or hybrid = flat valleys with peaks (that held for the Noise Texture node, see `gn-terrain-erosion.md`); `strata_hterrain` plus `strata` = terraced mesas; `VORONOI_*` basis = cell shapes.

## Eroder (`mesh.eroder`)

Works on a **square ANT grid** only (`ant_landscape` data present and not a sphere). Runs in seconds: iterations 1, river 30, avalanche 5, diffuse 5 on a 128 x 128 grid took 0.12 s. Presets: default, light_erosion, medium_erosion, strong_erosion, thermal_diffusion. Parameters: `Iterations`, `IterRiver`, `IterAva`, `IterDiffuse`, `Ef` (rain on plains, 1 = even), `Kd` (thermal diffusion), `Kt` (talus angle, radians), `Kr` (rain amount), `Kv`, `Ks`, `Kdep`, `Kz`, `Kc`, `Ka`, `Kev`, `Pd`, `Pa`, `Pw`, `userainmap`, `numexpr`, `smooth`. It writes vertex groups: `rainmap`, `scree`, `avalanced`, `water`, `scour`, `deposit`, `flowrate`, `sediment`, `sedimentpct`, `capacity`. Use `deposit` or `flowrate` as texture masks (`texturing.md`): the groups read as masks in a shader through an Attribute node.

## Weight from slope (`mesh.ant_slope_map`)

Adds a `Slope` vertex group from `z_method` (`SLOPE_Z` default) with `group_name`, `select_flat`, `select_range`. Use it for a rock / grass mask or for scatter selection.

## Which tool when

| Need | Tool |
|---|---|
| Quick terrain with presets, erosion, no node work | A.N.T. + Eroder |
| Parametric, animatable, editable chain, game extents | geometry nodes (`gn-terrain-erosion.md`) |
| Exact real-world shape or true hydraulic erosion | Gaea / World Machine (`external-generators.md`) |
| Other free options on the extensions site (index read 2026-12-17, not run) | Erosion terrain generator 1.0.0 (5.2+), Terrain Mixer 3.1.3, SRTM Terrain Importer 1.0.5, PTerrain 1.0.6 |
| Paid | True Terrain 5 ($49 listed for 5.2 to 5.3), TerraNode, Geo-Scatter: see `blender-addons` |

## Learn

"This Free Blender Add-on Builds Entire Landscapes" (My Quick Path, 2026-09, https://www.youtube.com/watch?v=tq7RUAokDVM); "How To Create Terrain and Landscapes" (ChuckCG, https://www.youtube.com/watch?v=FOMmvspCcQk; A.N.T., erosion, materials, scatter; 4.2/4.3). Chapter lists only were read.
