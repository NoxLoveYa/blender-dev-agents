# Matrix: terrain (ground, hills, mountains, islands)

How each style changes the ground. `(?)` = unverified estimate. Numbers are triangles unless noted. Technique and
engine export: `blender-terrain`.

| Style | Geometry and usual range | Texture | Shading, edges, render | Breaks it |
|---|---|---|---|---|
| psx | quad grid, subdivided more near the camera; 200-2,000 per tile (?) | 128 px tiled, Closest, vertex colour blend | flat shade, vertex colour; affine warp shows on big quads | one huge quad (warp reads as a bug); smooth normals |
| n64 | coarse grid, vertex-colour painted | 32-128 tiled, Linear | fog blends the edge | detailed heightmap |
| ps2 | height grid 2,000-20,000 (?) | tiled 256-512, splat blend | baked light, fog | 4K splat maps |
| dc-gc | grid, flat colour blocks, cel | 128-256 | flat colour + cel | gradient light |
| lowpoly-anime | grid with painted tile | 256-512 | cel | normal detail |
| lowpoly | tiled grid or faceted triangles; Decimate Planar, Shade Flat | palette, colour per tile or face | flat | smooth shading; photo texture |
| voxel | cube voxels, one block per column | 16 px | flat | smooth hills |
| pixel-3d | 3D tiled ground, pixel-look tiles | 16-64 tile, Closest | point light, tilt-shift | blurry tiles |
| anime | painted tile + cel light, grass as cards with painted shadow | painted | cel step | photoreal PBR ground |
| toon | flat colour, cel | flat | 2-step | photo textures |
| ghibli | painted brush texture, soft | painted 1024-2048 | soft, low specular | clean uniform shading |
| spiderverse | flat colour, line | flat | line | smooth |
| handpainted | painted tile with AO | painted 512-2048 | low specular | grunge |
| cartoon | soft rolling shapes | clean | soft | scan noise |
| clay | soft clay surface | bump | matte | sharp cliffs |
| realistic-game | height-field mesh, LOD chunks; 16-bit heightmap | tiled 2-4K splat, slope and height blends, triplanar | AgX; erosion shapes | 8-bit heightmap terracing |
| photoreal | displacement (adaptive subdivision, Cycles) + scatter | 4K+ tiles | Cycles, HDRI or Sky Texture | stretched UVs; low samples |

Build notes
- A.N.T. Landscape is an extension (not enabled in a factory-startup 5.3; `bpy.ops.mesh.landscape_add` does not exist
  until it is enabled, verified). Check `blender-addons` before relying on it.
- Terrain scale: 1 Blender unit = 1 m (`scene.unit_settings.system` METRIC, `scale_length` 1.0, verified defaults).
- Displace modifier properties: `strength`, `mid_level`, `texture`, `texture_coords` (verified).
