# Matrix: character (and creature)

How each style changes a character. `(?)` = unverified estimate. Numbers are triangles. Style definitions:
`styles-retro-flat.md`, `styles-cel-painted-real.md`. Technique: `blender-characters`. PS1 / Y2K anime characters built by
code: `lowpoly-character` + `blender-character-pipeline`.

| Style | Geometry and usual range | Texture | Shading, edges, render | Breaks it |
|---|---|---|---|---|
| psx | 300-800; limbs 5-6 sides; hair as polygon chunks; joints are plain seams | 64-128 px, one shared sheet, Closest; face a few px | flat shade, vertex colour, unlit; no outline | smooth normals; bilinear filter; texture over 256 |
| n64 | 500-1,500; rounded organic forms; hair as a shell | 32-128 px, Linear; face smooth Gouraud | smooth shade on low count, vertex tint, fog | Closest filter (reads PS1); normal maps |
| ps2 | usual 1,500-5,000, minor NPCs 1,000-2,500, close-up heroes up to 8,000-10,000 (`blender-style-retro/references/ps2.md`); most triangles in the face, body low, detail painted; eyes are spheres (Western / Konami) or painted (Square Enix: KH, FFX); mid-poly, triangles at knees and elbows; alpha-card hair | original pieces 64-256, face about 2x density; modern one atlas 512 or less, 1,024 when needed; one dominant hue per region, painted light | baked light, soft normals, env-map on metal, bloom; KH / FFX: unlit material, no real-time light | modern SSS skin; 2K textures; perfectly smooth everywhere; hunched posture (use a subtle S curve) |
| dc-gc | 2,000-5,000 (Wind Waker Link 2.8k); separate face meshes with swappable eye and mouth textures | 128-256; tiny shared body sheet, many solid colours on one UV point | cel: 2-step ramp + inverted-hull outline | gradient shading; outline on every piece; no cel step |
| lowpoly-anime | 500-1,500 (Legends hero ~486); silhouette first, chunky head, wedge hair | 128-256 or 512-1,024 painted | cel ramp, thin or no outline | photoreal normal maps; over-smooth faces |
| lowpoly | 1,000-5,000 (?); faceted, 3-5 wedge hair meshes | palette atlas, Closest | Shade Flat, flat colour | smooth shading; gradients; unique texture per character |
| voxel | 1,000-3,000 (?); cuboid limbs, hair as blocks, cube face | 16 px tiles, Closest | flat, no bevel | bevels; smooth normals; Linear filter |
| pixel-3d | sprite = 1 plane billboard facing the camera; face is part of the sprite | sprite sheet, Closest, alpha clip | point-light shadow from the sprite; never lit as a 3D surface | mipmapped sprite; billboard not facing camera |
| anime | 20,000-60,000; clean quads; flat face (no face geometry shading); hair in layered clumps | face 2048, body 1024 (?); painted shadow, light map, hair-shine mask | Shader to RGB ramp + painted shadow; inverted hull; cast shadow off | self-shadowing; soft gradient; outline on eyes and mouth; noisy skin normals |
| toon | 10,000-30,000 (?); bold shapes, simple face | 512-1024 flat colour (?) | 2-step cel, soft outline | too many steps; real specular; photo textures |
| ghibli | 5,000-15,000 (?); soft face, hard edge | painted, low detail | cel + thin outline, Standard view | photogrammetry noise; hard specular |
| spiderverse | 20,000-40,000 (?); any topology | 2048 painted (?) + halftone | stepped ramp, Freestyle or Line Art lines, animate on twos | smooth 24 fps motion; no line work |
| handpainted | 10,000-30,000 (?); box-modelled, chunky, clean edges | 512-2048 painted diffuse, lights and darks painted in | low specular, mostly blank normal map | grunge or pore noise; normal map everywhere |
| cartoon | sculpt then retopo with the fewest quads; proportion sets the cartoon level | 1-2K, clean | soft Principled, optional ramp; Cycles or EEVEE | multires dependence; realistic proportions |
| clay | smooth sculpt, rounded, 20,000-50,000 (?) | fingerprint bump, 1K (?) | matte, low specular, Subsurface 0.1-0.3 (?) | crisp specular; fine noise (reads as dirt) |
| realistic-game | 20,000-100,000 LOD0; quad topology for deformation, FACS shape keys | 2-4K; Non-Color data maps | Principled, Random Walk (Skin) SSS, Cycles or EEVEE, AgX | wrong colour space on data maps; uniform roughness |
| photoreal | 100,000+ sculpt, multires or displacement; hair curves | 4-8K or UDIM, scanned | Cycles final, AgX, real eye (iris ~12 mm, eyeball ~24 mm) | low samples; stylized shader in a real scene |
