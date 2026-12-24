# Target ranges: game vs film (realistic)

Counts are triangles, not quads. These ranges are ballparks from general guides and vendor docs, not standards or caps: ask the
target engine or studio for the real numbers. Sources are weak where marked.

## Characters

| Target | Triangles | Textures | Notes |
|---|---|---|---|
| Mobile | 3k to 20k | 1K | |
| PC / console hero (LOD0) | 20k to 100k (50k typical) | 2K to 4K | close-ups may go higher |
| Outfit on a vendor hero | 35k to 75k per outfit | 4K = about 60 to 80 MB VRAM (PC high) | 4 to 7 draw calls (Ida Faber doc) |
| Film | no reliable triangle target | 4K to 8K UDIM tiles | quads for subdivision; detail goes in maps |
| Sculpt reference | millions (one paper: 12.08 M polys) | | not a rule |

- Style lexicon (research, unverified rows): realistic PBR game hero 60k to 150k LOD0, photoreal 100k+ with displacement.
- Film: topology is for subdivision and deformation. Blender Studio's Project Heist: base topology, shapes at level 0,
  displacement at level 3, bump at level 5 or 6 (`retopo-bake.md`).
- Game LODs: LOD0 for close-ups, then roughly half each step (our rule of thumb, not sourced).
  Per-engine LOD and export: `blender-export`.

## Textures and density

- Game character textures: 512 to 2048 (acta graphica 2023 paper); high-end 2K to 4K.
- Film: 4K to 8K or higher, UDIM tiles; a max of 10 tiles per row (polycount forum).
- Texel density (px/cm) = texture pixels / UV-mapped length (cm). No standard; shot-dependent.
  Forum examples: about 19 to 20 px/cm on a head at 4K looks soft in close-ups; about 40 px/cm holds (weak source).
- Check on the final render: pixels on screen / texture pixels on that UV area. Face first, then hands, then the rest.
- Texture limit in Cycles (Simplify): `cycles.texture_limit_render` shrinks textures in renders; off unless VRAM runs out.

## Hair and props

- Hair cards for games: range set by the engine; see `blender-characters/references/hair.md`.
- Hair curves in film: every GPU holds every strand; set the Spline Resolution and children count per shot
  (`hair-curves.md`).
- Props: 5k to 50k (PBR game), 5k to 20k (AAA hard-surface) in the style lexicon rows (unverified); details in
  `blender-props`.

## How to use

1. Ask for the target first (platform, LOD count, texture memory).
2. Write the target range at the top of the build notes and print the counts every round, with the gap
   (`blender-scripting` measure steps).
3. Spend triangles where the camera looks: face, hands, silhouette of hair and clothes.
