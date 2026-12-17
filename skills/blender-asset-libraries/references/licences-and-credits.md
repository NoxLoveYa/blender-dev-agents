# Licences and credits

General guidance, not legal advice. Site terms read on 2026-12-17 (Poly Haven, ambientCG, Kenney, Quaternius, Poly Pizza); the Creative Commons descriptions are the standard ones.

## What each licence allows in a shipped game

| Licence | Use commercially | Credit | Modify | Put raw files in what you ship / publish | Verdict for a shipped game |
|---|---|---|---|---|---|
| CC0 (Poly Haven, ambientCG, Kenney, extension asset libraries) | yes | no | yes | yes, even inside a product you sell (Poly Haven, ambientCG say so) | Use freely. Still record the source |
| Quaternius QAL v1.0 | yes | no | yes | **no**: you may not resell or redistribute the assets themselves as an asset, pack, stock file or template, modified or not. A finished game or film that uses them is fine | Use in the game; keep the raw files out of public repos, asset packs and templates |
| CC BY | yes | **yes** | yes (state changes) | yes, with credit | OK with a credit line |
| CC BY-SA | yes | yes | yes | adaptations must carry the same licence | Avoid for shipped assets; if used, keep the adapted asset under CC BY-SA and say so |
| CC BY-ND | yes | yes | **no** (no adaptations) | yes unchanged | Rescaling, retopo or retexturing is an adaptation: avoid |
| CC BY-NC (and NC-SA, NC-ND) | **no** | yes | | | Never in a commercial game; only for private study |
| "Royalty free" (BlenderKit, Fab, vendor packs) | yes, within vendor terms | per terms | per terms | usually **no** raw redistribution | Read the vendor licence, keep the receipt |
| No licence stated / unknown | assume no | | | | Do not use |
| Poly Pizza | per model: CC0 or CC BY | per model | | | The model's licence at download time binds you |
| Sketchfab | per model, any CC variant | all except CC0 | per variant | per variant | Filter to CC0 and CC BY; check the model's own page |

Poly Haven's licence page states that all of its assets (HDRIs, textures, models) are CC0, which it describes as effectively public domain: any use, commercial included, no attribution required (https://polyhaven.com/license, read 2026-12-17).

CC0 does not clear what the asset shows: brand logos, faces of real people, and trademarked designs still need their own check.

## The rules

1. **Prefer CC0**, then CC BY, then QAL. Everything else needs the owner's say-so.
2. **Record at the moment of import**: name, author, source URL, licence, licence URL, date, local file, what you changed. A record made later is a guess.
3. **Keep a dated copy of the licence page** (print to PDF or save the HTML) next to the asset. Pages change; QAL says changes do not apply to assets you already obtained under an older version, which only helps if you can show the version.
4. **Credits shipped with the game** list every CC BY / BY-SA asset; CC0 and QAL need none but a thank-you is courteous.
5. **Do not commit downloaded assets to a public repository** unless the licence is CC0 or the owner confirms it; for QAL it is a redistribution risk.
6. **Generated models** (the MCP's `generate_3d`, other AI services): the output licence is whatever that provider's terms say, and it can change; record the provider, the prompt or image, the date, and the terms. Ask the owner before generating (it can cost a credit).
7. **Downloads are untrusted files.** Unzip into a new empty folder, import into a scratch scene, look at the data (object names, scripts, huge textures) before it enters a project. Do not enable "Auto-run Python scripts" for a downloaded `.blend`.

## Credit line formats

CC BY needs title, author, source, licence. One line:

```
"Wooden Barrel" by Jane Doe (https://sketchfab.com/3d-models/...), licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Resized and re-textured.
```

Optional courtesy lines for CC0:

```
Created using <asset name> from ambientCG.com, licensed under the Creative Commons CC0 1.0 Universal License.   (ambientCG's suggested text)
Textures and HDRIs from Poly Haven (polyhaven.com), CC0.
```

Quaternius: no credit required; a mention "Models by Quaternius" is welcome.

## Record template (keep one row per asset)

```
file                         | name         | author      | source URL                 | licence | licence URL      | date       | changes
assets/props/barrel.glb      | Wooden Barrel| Jane Doe    | https://sketchfab.com/...  | CC BY 4.0 | https://creativecommons.org/licenses/by/4.0/ | 2026-12-17 | scaled to 1.1 m, new texture
assets/hdri/clear_sky_2k.hdr | Clear Sky    | Poly Haven  | https://polyhaven.com/a/... | CC0 1.0  | https://polyhaven.com/license | 2026-12-17 | none
```

Store it as `CREDITS.md` or `assets.csv` in the project (not in this repo), and regenerate the in-game credits from it.

## One line per licence (teach)

- **CC0**: no rights reserved; do anything, no credit.
- **CC BY**: do anything, but credit the author with the source and licence.
- **CC BY-SA**: like BY, and adaptations stay under the same licence.
- **CC BY-NC**: not for commercial use.
- **CC BY-ND**: use unchanged only.
- **Royalty free**: a vendor licence; use is allowed, redistribution of the files usually is not.
- **QAL**: use in games and films freely, never resell or hand out the assets themselves.
