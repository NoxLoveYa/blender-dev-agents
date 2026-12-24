# Catalogue: modelling, hard surface, retopology, UV, mesh checks

Status "ext: min 4.5" = listed on extensions.blender.org with `blender_version_min` 4.5 and no max (read from the platform index with Blender 5.3.1 on 2026-12-17). "Page: 4.2 to 5.3" = the Blender Version field on the product page the same day. Prices move: re-check before quoting. "Built-in" names the Blender feature to try first.

## Modelling and hard surface

| Add-on | Cost | 5.x status | What it adds | Built-in alternative | Link |
|---|---|---|---|---|---|
| Bool Tool | free, GPL | ext: min 4.5 (v2.1.0) | Quick boolean operators for hard-surface work | Boolean modifier (Difference / Union / Intersect) | https://extensions.blender.org/add-ons/bool-tool/ |
| Carver | free, GPL | ext: min 4.2 (v1.2.3) | Tools to carve or create objects | Boolean modifier with a cutter object | https://extensions.blender.org/add-ons/carver/ |
| Hardflow | free, GPL | ext: min 4.2 (v1.23.0) | Open-source hard-surface boolean toolkit | Boolean + Bevel modifier + Smooth by Angle | https://extensions.blender.org/add-ons/hardflow/ |
| LoopTools | free, GPL | ext: min 4.2 (v4.7.7) | Circle, Space, Flatten, Relax, Bridge, Gstretch on selections | none direct | https://extensions.blender.org/add-ons/looptools/ |
| Extra Mesh Objects | free, GPL | ext: min 4.2 (v0.4.1) | Gears, gems, pipe joints, extra primitives | Add > Mesh primitives, Geometry Nodes | https://extensions.blender.org/add-ons/extra-mesh-objects/ |
| MACHIN3tools | $8 Prime, $20 DeusEx | Page: 4.2 to 5.3 ("works with 4.2 LTS to 5.3") | Pie menus, mirror, align, clean-up, smart tools | Default pies, Mirror modifier | https://superhivemarket.com/products/machin3tools |
| Hard Ops + Boxcutter bundle | $38 bundle | Page: 3.5 to 5.3 | Non-destructive boolean cutting and modifier management | Boolean + Bevel + modifier stack | https://superhivemarket.com/products/hard-ops--boxcutter-ultimate-bundle |
| Kit Ops 4 | $35 Pro (a free tier is listed) | Page: 4.3 to 5.0, **5.3 not listed** | Kitbash insert libraries and boolean placement | Collection instances, Asset Browser | https://superhivemarket.com/products/kit-ops/ |
| Hard-surface decals: Decalit, Decal Placer Lite | free | ext: min 5.0 and min 4.5 | Place decals with normal snapping | Decal planes with materials | https://extensions.blender.org/ (search "decal") |

Boolean in 5.3: the Mesh Boolean geometry node and the modifier both work; BlenderNation (16 Dec 2026) reports new Boolean tools coming in 5.4, not checked. Hard Ops / Boxcutter / Bool Tool compatibility must be read off the page before any promise.

## Retopology

| Add-on | Cost | 5.x status | Notes | Built-in alternative | Link |
|---|---|---|---|---|---|
| RetopoFlow 4 | $59.99 | Page: 4.2 to **5.2**, 5.3 not listed | Manual quad drawing on a high-poly target | Shrinkwrap + Poly Build tool, Quad Remesh (`object.quadriflow_remesh`) | https://superhivemarket.com/products/retopoflow |
| Quad Remesher | $109.90 Pro, $59.90 Indie (ex VAT, from 2026 research) | not verified for 5.x | Auto quad retopo, strong edge flow | Voxel Remesh, Quadriflow | https://exoside.com/quadremesher/quadremesher-buy/ |
| PolyQuilt Fork, PolyTailor, TopoPot, Grimtopo Free, Bsurfaces GPL | free | ext: min 4.5, 4.5, 5.0, 4.2, 4.3 | Several free retopo tools; not tested here | Poly Build, Shrinkwrap | https://extensions.blender.org/ (search "retopology") |

Low-poly game characters are retopologised by builder scripts or by hand (`blender-characters/references/lowpoly-build.md`); auto retopo is for sculpts and scans.

## UV and texel density

| Add-on | Cost | 5.x status | What it adds | Built-in alternative | Link |
|---|---|---|---|---|---|
| UVPackmaster 4 PRO | $55 | Page: 2.93 to 5.3 | Island packing | UV > Pack Islands | https://superhivemarket.com/products/uvpackmaster |
| Zen UV | $39 Standard | Page: 4.2 to 5.3 | Unwrap, stack, texel density, checker tools | UV editor tools, Smart UV Project | https://superhivemarket.com/products/zen-uv |
| Mio3 UV | free, GPL | ext: min 5.0 (v2.2.0); use 1.5 on 4.x | UV edit assistant tools | UV editor | https://extensions.blender.org/add-ons/mio3-uv/ |
| Texel Density Checker | free, GPL | ext: min 4.2 (v2026.1.1) | Texel density toolset | UV editor stats (manual) | https://extensions.blender.org/add-ons/texel-density-checker/ |
| Texel Kit, UV Snapper | free | ext: min 4.2 | Measure, set and check texel density; snap UVs to a custom atlas | UV Sync Selection + snapping | https://extensions.blender.org/ |
| Low Poly Palette | $6.99 | Page: 4.2 to **5.2** | Palette atlas UVs for flat-colour low-poly | UV editor + palette image | https://superhivemarket.com/products/low-poly-palette |
| TexTools | free (GitHub) | README says 3.2+, not verified for 5.x | Texel density, bakes, UV tools | none | not checked |

Built-in 5.3: UV > Pack Islands, UV > Unwrap, Smart UV Project, and the `UV Unwrap` / `Pack UV Islands` geometry nodes (minimum stretch since 5.1). Try them before buying a packer. For palette-atlas UVs and per-face colour see `blender-uv-texturing`.

## Mesh checks, LODs, target ranges

| Add-on | Cost | 5.x status | Use | Built-in alternative |
|---|---|---|---|---|
| Polygraph (poly, tri, vertex counts and LOD stats) | free | ext: min 4.2 | Range readout | Statistics overlay, `len(mesh.loop_triangles)` |
| LODGen, expLODe, LODify | free | ext: min 4.5, 4.2, 4.2 | Make LOD copies | Decimate modifier (Collapse), then check silhouette |
| ACT: Game Asset Creation Toolset | free | ext: min 4.2 (2025.2.1) | Batch export, LODs, UV tools for Unity, Unreal, Godot | glTF / FBX exporters |

Not tested by this repo; they are listed because the platform marks them 5.x-capable. Say so when recommending.
