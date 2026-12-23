# What breaks each style

Check a finished asset against the request first, then against its style's line. An entry is a fault only when the owner did not ask for it.
Where parts meet: `joins.md`. `(?)` = unverified. Fixes: the family style
skill; the object-specific mistake is in the matrix file (`references/<object>.md`, last column).

## Breaks several styles

- Smooth normals on psx, lowpoly, voxel: facets vanish. Fix: Shade Flat.
- Bilinear or mipmapped textures on psx, voxel, pixel-3d sprites. Fix: Image Texture `Closest`.
- Closest filter on n64 (too crisp: that is PS1) and on painted looks. Fix: `Linear`.
- Soft gradients on cel looks: the step must be hard. Fix: Color Ramp `Constant`, or the Toon BSDF in Cycles.
- Real-time self-shadowing on anime, psx and n64 characters. Fix: `obj.visible_shadow = False`.
- Grunge, pore normal maps and photo textures on handpainted, ghibli and toon.
- Bevels on voxel, and on lowpoly (they kill the facets).
- AgX on flat-colour styles: washed colours and hue shifts. Fix: `Standard` (checked in a Shader to RGB toon video).
- Continuous 24 fps motion on spiderverse and clay. Fix: Stepped Interpolation F-curve modifier, step 2.
- Inverted-hull outlines in Cycles: the whole body renders dark (checked). Use EEVEE, Freestyle or Line Art (`blender-style-toon/references/outlines.md`).
- Mixing styles in one scene by accident (a realistic tree beside a PS1 house).

## Per style

| Style | Typical failure | Check |
|---|---|---|
| psx | smooth normals; texture over 256 px; real-time specular; large quads near the camera with no subdivision (affine warp looks like a bug, not style) | wireframe + 320x240 render |
| n64 | nearest filtering; detailed normal maps; flat per-face shading; no fog | look at the horizon |
| ps2 | modern PBR skin and SSS; 2K+ textures; perfectly smooth shading | texture sizes list |
| dc-gc | gradient shading (wrong era); outline on every piece; no cel steps | silhouette-only outline |
| lowpoly-anime | photoreal normal maps; over-smooth faces | flat view of the head |
| lowpoly | gradients; unique texture per asset; bevels | one palette material count |
| voxel | bevels; smooth normals; Linear filter; PBR greebling | zoom on a cube edge |
| pixel-3d | sprite lit as a 3D surface; billboard not facing the camera; smooth sprite texture | rotate the camera |
| anime | self-shadowing; soft gradient; outline over eyes and mouth; noisy skin normals; one outline thickness for every size | close-up render of the face |
| toon | more than 2-3 steps; real specular; photo textures | squint test: 3 value bands |
| ghibli | photogrammetry noise; hard specular background; uniform clean shading | hold next to a painting |
| spiderverse | smooth 24 fps motion; no lines; too clean | scrub frames: pairs repeat |
| handpainted | photo-noise grunge; normal map everywhere; realistic roughness variation | disable the normal map |
| cartoon | realistic proportions; scanned noise | silhouette |
| clay | crisp specular; high-frequency noise reads as dirt (?) | specular pass; recipe `blender-style-stylized/references/clay.md` |
| realistic-game | wrong colour space on data maps; no AO; uniform roughness; no LODs | image node colour-space list |
| photoreal | low samples (noise); wrong unit scale; stylized shader in a real scene | 100% zoom crop |

## Not a style fault but looks like one

- PS1 jitter missing: Blender has no snap setting; a clean render is not a bug, it is a missing effect (add-on or nodes).
- A toon scene lights differently after the 5.3 update: the Sky Texture sun disc now lights the scene (single source).
- Toon node missing: Shader to RGB, Light Accumulation and Light Evaluation exist only in EEVEE; Toon BSDF only in Cycles.
