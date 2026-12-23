# Study references and licences

## What a study reference may be used for

Measuring (ratios, landmark heights, face-feature boxes, lock counts, edge-flow and density) and looking. Never import a reference mesh into the deliverable's file, never trace or reuse its vertices, never sample its texture pixels. Measure in a separate study file or a headless Blender run. The deliverable is rebuilt from your own code and paint, so its licence is yours.

Exception: a model the owner supplies as the **base** to fix or re-dress. Its licence must allow changes, and it carries over to the result: `fix-and-redress.md`.

## Storage

- `refs/` for screenshots and owner images, `refs/models/<name>/` for downloaded study models, with the page text (licence) saved next to each download.
- Git-ignore `refs/*.png`, `refs/*.jpg`, `refs/*.gif`, `refs/models/`, social-media grabs (`refs/<author>/`) and render folders. "All rights reserved" and "no redistribution" assets must never be committed or pushed.
- Put a `.gdignore` (Godot) in every art-source folder (refs, blockout, concept renders, scripts, blender, renders) so the engine does not import 100+ images and the study models.

## Where free study models come from (2026 experience)

- **itch.io:** many "free" models only link out to **Gumroad**, which needs a checkout with an email: not automatable, and do not enter the user's email without asking. Free itch-hosted files can be fetched: game page -> `csrf_token` -> POST `<page>/download_url` -> download page -> `data-upload_id` -> POST `<page>/file/<id>?source=view_game&as_props=1&after_download_lightbox=true` -> JSON `url` (skip `external: true`). Use 40 s timeouts and retries; itch's CDN times out often (504 / 522 / 525).
- **Sketchfab:** CC-licensed downloads need a logged-in account (the download endpoint returns 401 without one), so the user downloads. The public API (`api.sketchfab.com/v3/models/<uid>`) gives thumbnails and face counts for screening.
- **Screen before downloading:** pull the preview images and look at them yourself. Agents that cannot see images score candidates from text and get it wrong. Reject: realistic or photo faces, helmet hair, flat-colour faces without painted eyes, fan art (flag it), AI-generated meshes for edge flow (Tripo-style shells have no skull and no real topology, though their proportions and face layouts can still be measured).
- **Social posts:** `api.fxtwitter.com/<user>/status/<id>` returns a tweet's text and full-size image URLs; `/2/conversation/<id>` returns the replies (filter by the author for their own follow-ups).

## Licence notes

- "All rights reserved - use in projects with credit, no redistribution": fine to view and measure; never ship or commit the files.
- CC BY / CC BY 4.0: attribution only if you ship the asset itself; measuring creates no obligation, but keep the page record anyway.
- Unknown licence or "AI-assisted, no licence": look only.
