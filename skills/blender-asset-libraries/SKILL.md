---
name: blender-asset-libraries
description: "Asset sources for Blender work and their licences: HDRIs, textures and models (Poly Haven, ambientCG, Sketchfab CC, Poly Pizza, Kenney, Quaternius, BlenderKit, Blender Studio and others), what each licence allows, credits, the Asset Browser setup, the MCP's search_assets, import_asset and generate_3d, sizing imported models, and HDRI lighting setups per style (realistic, toon, low-poly). Use before downloading, importing or generating any asset, and when lighting a scene with an HDRI."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Asset libraries, licences and HDRIs

Where assets come from, what you may do with them, how to bring them into Blender and light a scene with them. Terms read 2026-12-17; sites change, so keep a dated copy of the licence you rely on.

## Rules

1. **CC0 first** (Poly Haven, ambientCG, Kenney, 5.3 extension libraries), then CC BY, then Quaternius QAL. Never NC, ND or unlicensed assets in a shipped game.
2. **Record before use**: name, author, source URL, licence, licence URL, date, changes (`references/licences-and-credits.md`). A record written later is a guess.
3. **Quaternius QAL v1.0 (2026-08-28)** allows games and films, no credit, but forbids redistributing the assets themselves: keep raw files out of public repos, packs and templates. Older packs may be CC0; read each pack page.
4. **Per-model licences** on Sketchfab and Poly Pizza: read the model's own page; credit every CC BY item.
5. **Downloads are untrusted.** Fetch into a scratch folder, import into a throw-away scene, inspect, only then copy into the project. Keep Auto Run Python Scripts off. Never commit downloaded assets to this repo.
6. **`generate_3d` can cost a credit and returns one object**: ask first, record the provider and terms.
7. **Size imports from their bounds**, put them on z = 0, compare against a reference of known size (`references/mcp-assets.md`).
8. **Poly Haven**: use the API (no key, send a User-Agent naming your tool), never scrape the site.
9. **HDRI rotation**: at Mapping Z = 0 the image centre faces +X; Z = +90 degrees turns the sky clockwise. The sky and the Sun lamp must agree (`references/hdri-lighting.md`).

## Routing

| Task | Load |
|---|---|
| Which site, licence, API, 5.3 extension libraries, quality per need | `references/libraries.md` |
| What a licence allows, credit lines, record template | `references/licences-and-credits.md` |
| Asset Browser setup, catalogues, Link / Append / Pack, extension libraries, scripts | `references/asset-browser.md` |
| HDRI world chain, orientation, sun matching, hide sky, toon and low-poly lighting | `references/hdri-lighting.md` |
| MCP search / import / generate, scale, ground, inspect an import | `references/mcp-assets.md` |

## Teach

- **CC0** means no rights reserved: use anywhere, no credit. **CC BY** needs a credit. **CC BY-SA** makes adaptations share-alike. **NC** forbids commercial use. **ND** forbids changes. **Royalty free** is a vendor licence: use yes, hand out the files no.
- An **HDRI** is a 360 degree photo with real light values: it lights the scene and shows in reflections; rotate it, do not just brighten it.
- An **asset library** is a folder of `.blend` files with marked assets; Link keeps them in sync, Append copies, Pack embeds.

## Do

1. Ask what the asset is for (style, target ranges, engine) and whether paid or credited sources are allowed.
2. Search CC0 first; show the licence and credit need for each candidate; wait for a yes when not CC0.
3. Fetch into a scratch folder; import into a scratch scene; inspect tris, materials, UVs, textures, scale, scripts.
4. Fit and ground it, render beside a reference, record it, then move it into the project.
5. For HDRI light, build the world chain, align sun and sky, check pixels (`references/hdri-lighting.md`).

## Learn more

- Poly Haven licence and API: https://polyhaven.com/license and https://api.polyhaven.com (free; asset library and docs).
- Blender manual, Asset Libraries and Asset Browser: https://docs.blender.org/manual/en/5.3/editors/preferences/asset_libraries.html and https://docs.blender.org/manual/en/5.3/editors/asset_browser.html.
- Creative Commons licence summaries: https://creativecommons.org/share-your-work/cclicenses/ (CC0 FAQ: https://creativecommons.org/faq/).
