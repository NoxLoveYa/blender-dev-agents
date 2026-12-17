# Matrix: prop (hard surface, weapon, furniture, vehicle, organic prop)

How each style changes a prop. `(?)` = unverified estimate. Numbers are triangles. Technique: `blender-props`.

| Style | Geometry and usual range | Texture | Shading, edges, render | Breaks it |
|---|---|---|---|---|
| psx | prop 50-300 (weapon under 200); vehicle 300-800; food blob 20-80 | 64 px, vertex colour, Closest | flat shade, vertex AO; per-polygon sort pops on vehicles | detail from normal maps; smooth shading |
| n64 | prop 200-800; vehicle ~500 (?); food 100-400 | 32-128 px Linear | smooth Gouraud, fog | per-face flat shading; Closest |
| ps2 | prop 200-1,500; weapon 1,000-3,000 (?); car 2,000-5,000 (Gran Turismo 3 and 4); food 500-2,000 | 128-512, hand-painted detail | env-mapped metal, baked shadow | PBR metal; 2K+ textures |
| dc-gc | prop 500-2,000 (?); vehicle cel | 128-256 | cel ramp, outline on silhouette | gradient shading; outline everywhere |
| lowpoly-anime | prop 100-1,500 (?) | vertex colour or 256 | cel or flat, no outline | normal maps; over-smooth |
| lowpoly | prop 300-1,500, hero prop 2,000-5,000, rock 100-500 | shared palette, Closest | Shade Flat; bevel only if it stays faceted | smooth shading; bevels that kill the facets |
| voxel | cube parts, 12 tris per cube | 16 px | flat, no bevel | bevels; greebling with PBR |
| pixel-3d | low-poly 3D, pixel texture, or a sprite | 32-256, Closest | lit by the point light | smooth textures on sprites |
| anime | prop 3,000-20,000 (?); weapon with hard silhouette | painted + matcap metal | cel ramp, outline thinner than character | noisy normals; outline overlap |
| toon | prop 500-5,000 (?); bold chamfered forms | flat colour | 2-step cel + outline | real specular; too many steps |
| ghibli | prop 500-5,000 (?) | painted, soft | painted, soft specular | glossy chrome look |
| spiderverse | any; flat panels | painted or flat | flat, line on silhouette | smooth gradient; no lines |
| handpainted | prop 500-5,000 (?); painted edge wear, chunky bevel painted not modelled | 512-1024 painted | low specular | PBR roughness variation; grunge |
| cartoon | rounded, exaggerated; vehicles stylized | clean 1K | soft Principled | realistic wear |
| clay | soft lumps, few seams | bump only | matte | crisp edges, metal |
| realistic-game | small prop 100-1,000, medium 1,000-5,000, large 5,000-50,000 (one vendor guide); hero vehicle 15,000-100,000 (?) | 2-4K, trim sheets; 512 px/m, hero 1,024 | Weighted Normal after bevel, Smooth by Angle (not Auto Smooth, removed 4.1), high-to-low bake | wrong normal order; skewed texel density |
| photoreal | high-poly, real bevels (edges are never sharp) | 4K+, scans | Cycles, correct IOR and metre scale | razor edges; wrong scale |

Hard-surface shading note (all styles that smooth): Since 4.1 Smooth by Angle replaces Auto Smooth; the operator is
`bpy.ops.object.shade_smooth_by_angle(angle=..., keep_sharp_edges=...)` (verified in 5.3).
