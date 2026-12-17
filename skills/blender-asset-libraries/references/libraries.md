# Libraries: where assets come from

Licence terms were read on the sites on 2026-12-17 unless marked. Rules and the credit line: `licences-and-credits.md`. Getting them into Blender: `asset-browser.md`.

## Free sources, ranked for a shipped game

| Source | Content | Licence | Credit | Notes |
|---|---|---|---|---|
| Poly Haven (polyhaven.com) | HDRIs, PBR textures, models | **CC0** (site license page) | not required | Public API, no key; send a User-Agent that names your tool; do not scrape the site. Everything can be redistributed, even inside a product you sell |
| ambientCG (ambientcg.com) | PBR materials, HDRIs, models | **CC0 1.0** | not required; suggested line "Created using <asset> from ambientCG.com, licensed under CC0 1.0" | Raw files may ship inside a game |
| Kenney (kenney.nl) | Low-poly game kits, UI, audio | **CC0** (support page) | not required; do not use the Kenney logo on its own | Very consistent style per kit |
| Quaternius (quaternius.com) | Low-poly models, rigs, animations | **QAL v1.0** (updated 2026-08-28) for newer packs; some older packs are CC0 | not required | You may use, modify and ship in a game or film; you may **not** resell or redistribute the assets themselves, even changed. Read the licence page of each pack |
| KayKit (kaylousberg.itch.io) | Low-poly rigged characters, dungeon kits | CC0 on the free packs (research) | not required | Do not resell unmodified copies; paid packs have their own terms |
| Poly Pizza (poly.pizza) | Low-poly models | **CC0 or CC-BY per model** | CC-BY: required | The terms bind you to the licence shown on each model at download time |
| Sketchfab (free downloads) | Models of all kinds | **per model**: CC0, CC BY, CC BY-SA, CC BY-ND, CC BY-NC | all but CC0 | NC cannot be used in a commercial game; ND cannot be modified; scans and AI-generated models need extra care |
| OpenGameArt | 2D and 3D | per item: CC0, CC BY, CC BY-SA, OGA-BY, GPL | all but CC0 | Read each item |
| BlenderKit | Models, materials, HDRIs | Royalty Free or CC0 per asset (research) | per asset | Add-on is free, many assets need a paid plan; no reselling |
| Smithsonian Open Access | Scans of museum objects | CC0 items only | caption recommended | Third-party rights are excluded |

Not researched: Textures.com, iHDRI. "HDRI Haven" is now part of Poly Haven (general knowledge, not re-checked).

## Libraries as Blender extensions (5.3)

The Extensions platform accepts CC0 **asset libraries** (min Blender 5.3): they appear in the Asset Browser and download on demand. Listed on 2026-12-17:

| Extension id | Name | Content |
|---|---|---|
| `poly_haven` | Poly Haven Lite | "The Public 3D Asset Library" |
| `ambientCG` | ambientCG Lite | "Free 3D Assets for Everyone and Everything" |
| `rileyb3d` | rileyb3d Models | 136 models for interiors, outdoor scenes and details |
| `cube_diorama` | Cube Diorama | Archviz diorama kit (Blender Studio) |
| `charge` | Charge Open Movie Library | Hard-surface objects, materials, FX setups (Blender Studio) |
| `alex_chamberlain` | Digital Paleontology | Scans, fossil sculpts, a rigged T. rex (needs scripts permission) |
| `bradley_nodes_presets`, `cartesian_caramel_everyday_nodes` | node presets | Geometry nodes groups |

Install and enable: `asset-browser.md`. What "Lite" covers was not compared with the full sites; use the site for the full range.

## Poly Haven API (verified)

```
GET https://api.polyhaven.com/assets?type=hdris&weather=clear     -> 326 HDRIs; each: name, category, attributes (time_of_day, weather, light_type, contrast, environment, sky_view), tags, authors
GET https://api.polyhaven.com/search?q=brick&t=textures           -> slugs, best first
GET https://api.polyhaven.com/info/<slug>
GET https://api.polyhaven.com/files/<slug>                        -> files by map, resolution, format with url, size, md5
```

HDRI file shape: `files['hdri']['1k']['hdr']['url']`, resolutions `1k, 2k, 4k, 8k, 16k`, formats `hdr` and `exr`. A 1k `.hdr` of `kloofendal_48d_partly_cloudy_puresky` is 1.4 MB. Link the asset page when you point a person to it: `https://polyhaven.com/a/<slug>`. Pick 1k to 2k for look-dev and low-poly work, 4k for final lighting plus visible sky, 8k only if the sky is seen large in frame (guideline, not a Poly Haven rule).

```python
import urllib.request, json
req = urllib.request.Request('https://api.polyhaven.com/files/<slug>', headers={'User-Agent': 'my-blender-tool/1.0'})
url = json.load(urllib.request.urlopen(req))['hdri']['2k']['hdr']['url']
```

Download into the project's asset cache (not into the git repo), check size against the API value, then record source, author, licence and date (`licences-and-credits.md`).

## Quality notes per need

- **Realistic lighting**: Poly Haven or ambientCG HDRIs at 2k to 4k; PBR sets from either, same naming of maps (Color, Normal GL, Roughness, Displacement).
- **Low-poly props and scenery**: Kenney, Quaternius, KayKit, Poly Pizza (check each licence); keep one family per scene so palettes match.
- **Characters and animation**: Quaternius and KayKit rigs; Mixamo is a separate Adobe service with its own terms (not researched).
- **Scans and heritage**: Sketchfab and Smithsonian: licence and rights vary; expect high triangle counts and texture sizes that need decimating and rebaking.
- **Stylised (toon, anime, hand-painted)**: libraries rarely match; use CC0 geometry and repaint the textures (`blender-style-*`).
