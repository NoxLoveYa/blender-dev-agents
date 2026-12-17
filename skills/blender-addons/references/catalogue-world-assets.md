# Catalogue: terrain, scatter, trees, sky and light, assets, physics, buildings

Same conventions as `catalogue-modelling-uv.md`: "ext" = extensions.blender.org index read with Blender 5.3.1 on 2026-12-17; "Page" = product page Blender Version field the same day; "(research)" = from the 2026-12 research file, not re-checked.

## Terrain

| Add-on | Cost | 5.x status | Notes | Built-in alternative | Link |
|---|---|---|---|---|---|
| A.N.T. Landscape | free, GPL-2.0+ | ext: min 4.2 (v0.2.0) | Noise terrain generator and displace tool; presets, erosion (Eroder) | Subdivided plane + Displace modifier or a noise network | https://extensions.blender.org/add-ons/antlandscape/ |
| Terrain Mixer | free ext; full version $19 to $59 (research) | ext: min 4.2 (v3.1.3); full version 5.x not checked | Shader-based terrain generator for Cycles | none | https://extensions.blender.org/add-ons/terrainmixer/ |
| PTerrain | free, GPL | ext: min 4.2.21 (v1.0.6) | Real-world progressive terrain | BlenderGIS (legacy, GitHub) | https://extensions.blender.org/add-ons/pterrain/ |
| True Terrain 5 | $49 Full, Lite $9.99 | Page: **5.2 to 5.3** | Terrain, erosion, water, scatter and materials in one | Displace + geometry nodes | https://superhivemarket.com/products/true-terrain |
| BlenderGIS | free, GPL | not verified | Real-world DEM and imagery import | none | https://github.com/domlysz/BlenderGIS |
| TerraNode | $25 (research) | not checked | Geometry-node terrain modifiers | Geometry nodes | https://danielhickox.com/terranode |

Heightmap round trips (Gaea, EXR, adaptive subdivision) are in `blender-terrain`. Gaea's free tier and licence must be read before a paid project.

## Scatter, vegetation, trees

| Add-on | Cost | 5.x status | Notes | Built-in alternative | Link |
|---|---|---|---|---|---|
| Geo-Scatter | $99 individual, $299 team, $899 studio | Page: 2.83 to 5.3 | Biomes, masks, wind, instancing at scale | `Scatter on Surface` asset, Distribute + Instance on Points (`blender-geometry-nodes`) | https://superhivemarket.com/products/scatter |
| Botaniq | $1.99 starter, $39.99 lite, $99.99 full | Page: 4.2 to 5.3 | Plant and tree asset library for Cycles and Eevee | Free libraries (`blender-asset-libraries`) | https://superhivemarket.com/products/botaniq-trees |
| Sapling Tree Gen | free, GPL | ext: **min 5.2** (v1.3.0, run in 5.3.1); not bundled with 5.3 (checked: absent from the bundled add-ons) | Parametric trees with leaves, armature, wind | Geometry-node trees (`blender-vegetation`) | https://extensions.blender.org/add-ons/sapling-tree-gen/ |
| Modular Tree | free, GPL | ext: min 4.5 (v5.6.0) | Node-based procedural trees | Geometry nodes | https://extensions.blender.org/add-ons/modular-tree/ |
| Easy Tree | free, GPL | ext: min 4.5 (v1.0.1) | One-click procedural trees | Geometry nodes | https://extensions.blender.org/add-ons/easy-tree/ |
| BagaPie | free (research) | not on the platform index; not checked | Scatter and city helpers | Geometry nodes | not checked |

## Sky, HDRI and light

| Add-on | Cost | 5.x status | Notes | Built-in alternative | Link |
|---|---|---|---|---|---|
| Physical Atmosphere 2 | $118 | Page: **5.2 to 5.3** | Physically based sky and sun | Sky Texture node (`sky_type` `SINGLE_SCATTERING`, `MULTIPLE_SCATTERING`, `PREETHAM`, `HOSEK_WILKIE`) | https://superhivemarket.com/products/physical-atmosphere/ |
| Gaffer | $19 | Page changelog: fixes for 5.0 and 5.1 (2026-03); 5.3 not stated | HDRI and light manager | World nodes (`blender-asset-libraries/references/hdri-lighting.md`) | https://superhivemarket.com/products/gaffer-light-manager |
| HDRI Rotator | free | ext: min 4.2 | Move and rotate HDRIs, shadows and lights from the viewport | Mapping node Rotation Z | https://extensions.blender.org/add-ons/hdrirotator/ |
| HDRI LightBrush | free | ext: min 4.2 | Paint HDRIs on a sphere for studio light | Area lights | https://extensions.blender.org/add-ons/hdri-lightbrush/ |
| Light It Up | free | ext: min 4.2 | Adjustable studio lighting presets | Three-point rig by hand | https://extensions.blender.org/add-ons/light-it-up/ |
| Photographer 5 | $24 (research) | not checked | Physical camera, exposure helpers | Camera DOF + exposure | https://superhivemarket.com/products/photographer |

## Asset libraries and generators

| Add-on | Cost | 5.x status | Notes | Link |
|---|---|---|---|---|
| Poly Haven Lite, ambientCG Lite (asset libraries) | free, CC0 | ext: **min 5.3** | Remote libraries in the Asset Browser; see `blender-asset-libraries/references/asset-browser.md` | https://extensions.blender.org/asset-libraries/poly-haven/ |
| Poly Haven add-on (full) | $49 or $5 per month on Patreon (page 2026-12) | listed 3.2 to 5.2 (research) | Older paid browser; the Lite library now covers basic use | https://polyhaven.com/plugins/blender |
| BlenderKit | free add-on; assets free or $9.90 per month (research) | vendor page asks for Blender 5.0 or newer (single source) | Large mixed-licence library; read each asset licence | https://www.blenderkit.com/get-blenderkit/ |
| Human Generator | $68 to $128 | Page: 3.6 to **5.2** | Realistic humans | https://superhivemarket.com/products/humgen3d/ |
| MPFB | free, GPL | ext: min 4.2 (v2.0.18) | Human character generator (MakeHuman based) | https://extensions.blender.org/add-ons/mpfb/ |

Generated models: the Blender MCP's `generate_3d` (credit cost, ask first) is in `blender-asset-libraries/references/mcp-assets.md`.

## Physics and simulation

| Add-on | Cost | 5.x status | Built-in alternative | Link |
|---|---|---|---|---|
| FLIP Fluids | $79 | Page: 4.5 to 5.3 | Mantaflow fluids | https://superhivemarket.com/products/flipfluids/ |
| Simply Cloth Studio | about $29 base (research); version 3.1.0 of 2026-12-14 targets 5.3+ | Page text: Blender 5.3 or newer | Cloth modifier, 5.2 experimental physics assets | https://superhivemarket.com/products/simply-cloth/ |

## Buildings and cities (procedural)

| Add-on | Cost | 5.x status | Notes | Link |
|---|---|---|---|---|
| Bonsai (IfcOpenShell) | free, GPL | ext: min 5.1 (v0.9.0) | BIM authoring on IFC; for real building data | https://extensions.blender.org/add-ons/bonsai/ |
| City_pro, TRZX Megacity | free, GPL | ext: min 5.1 | Procedural city generators; untested here | https://extensions.blender.org/ (search "city") |
| Geometry Nodes Architecture Toolkit, Buildify | paid / free (research) | not checked | Modular building kits; module sizes must match your wall kit | see `blender-architecture` |

Terrain, scatter and city tools output dense meshes; check triangle counts against the style's usual range before keeping them (a gap is reported, not a rejection).
