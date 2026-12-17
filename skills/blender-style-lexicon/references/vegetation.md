# Matrix: vegetation (tree, bush, grass, flowers)

How each style changes a plant. `(?)` = unverified estimate. Numbers are triangles. Technique: `blender-vegetation` (its ranges, measured there, win).
Wind data in vertex colours and LODs: its `game-ready` file.

| Style | Geometry and usual range | Texture | Shading, edges, render | Breaks it |
|---|---|---|---|---|
| psx | tree: 6-sided trunk + 3-5 crossed alpha cards, 20-60 tris (26 built and counted); grass: cross cards, blade 2-16 | 32-64 px, alpha 0 or 1 (cutout), Closest | vertex-colour shade, unlit | alpha blending (sorting pops); smooth leaves |
| n64 | cone or sphere canopy on a trunk, 50-300 (?); grass = sprite fan or cross cards | 32-64 px Linear | fog fades distance | dense detailed cards |
| ps2 | alpha-card canopy, 200-1,500 (?); dense cards for grass | 256 px with mips (engine side) | baked shade, bloom | high-poly leaves |
| dc-gc | cel canopy blobs; cards with painted edges | 128-256 | cel ramp + outline on the canopy mass | outline per leaf |
| lowpoly-anime | faceted clumps | 256 | cel, thin line | photo leaves |
| lowpoly | icosphere or cone canopy, faceted, 100-600 per tree; grass = small faceted tufts | palette | Shade Flat, colour per face or vertex | smooth shading; leaf textures |
| voxel | stacked cubes, block tufts | 16 px | flat | smooth blobs |
| pixel-3d | billboard sprite canopy over a 3D trunk | pixel sheet, Closest | point-light shadow | mipmapped sprite |
| anime | cel canopy as clumped shapes with normals transferred from a sphere; painted shadow masses | painted leaf alpha | cel step on the canopy, no per-leaf shading | per-leaf normals (noise) |
| toon | cel canopy, 500-3,000 (toon / Ghibli), outline | flat | 2-step cel | photographic leaves |
| ghibli | painted, soft-gradient canopy; grass with painted-style shadows (Data Transfer of normals) | painted leaf cards | low-detail painted, soft | uniform clean shading |
| spiderverse | flat shape, line, halftone | dot texture | flat, outline | smooth gradient |
| handpainted | painted canopy, clean shapes, 1,000-5,000 per tree | painted cards, brush edge | low specular | photo-noise grunge |
| cartoon | stylized sculpted trunk, big simple canopy | clean | soft | scanned leaves |
| clay | soft lumps | bump | matte | fine veins |
| realistic-game | 5,000-20,000 at LOD0 plus LODs; alpha cards, wind in vertex colour; Sapling Tree Gen or geometry nodes | 2-4K bark and leaf atlas | Principled, alpha hashed, two-sided leaves | no LODs; wrong card normals |
| photoreal | scanned or high-poly + displacement; instances | 4K+ | Cycles, translucent leaves | low sample noise |

Notes
- Alpha: material `surface_render_method` is `'DITHERED'` (default, verified enum) or `'BLENDED'`. PS1 cutout = dithered or
  clipped; blended sorts differently (not PS1 behaviour).
- Wind: location keyframes linear with Linear extrapolation in the Graph Editor (one source), or vertex-colour wind masks.
