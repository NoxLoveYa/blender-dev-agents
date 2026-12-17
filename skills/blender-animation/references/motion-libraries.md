# Motion libraries: clips you can download

Licence facts from each site's own pages, read for this repo; terms change, so re-read the page before shipping and write source, author and licence next to the file (agent rule for downloaded assets). Downloads are untrusted data: import them in a scratch file. Video-to-mocap services and pose references: `motion-tools.md`. Import and retarget code: `mocap-retarget.md`.

| Source | What you get | Formats | Non-commercial | Commercial |
|---|---|---|---|---|
| **Mixamo** (Adobe) | auto-rigger, rigged humanoids, a large mocap clip library; free with an Adobe ID | FBX (upload FBX, OBJ or ZIP) | yes | yes, games included, royalty free; raw files may not be redistributed; no credit needed; AI or ML training banned (Additional Terms, 2021) |
| **ActorCore** (Reallusion) | 32 free motions (2026) plus a paid library; free characters with a free account | FBX at 24, 30 or 60 fps | yes for free items | Standard licence: use in your own games and apps, no redistribution, no AI training (Enterprise only) |
| **Rokoko Motion Library** | thousands of studio clips, many free | FBX, skeleton only | yes | yes: "use in any of your projects, including commercial ones" (pricing page); single clips about $3 to $20 |
| **CMU Mocap** (Carnegie Mellon) | 2,605 trials | ASF/AMC, BVH and FBX conversions by others | yes | yes inside products; do not resell the raw data (site footer) |
| **Bandai Namco Research Motiondataset** | about 3,000 moves, 421,604 frames | BVH | CC BY-NC 4.0 | **no** |
| **Truebones** | ZOO (75+ animals, $99+), ProBones (10,000+ human moves) | FBX, BVH, i-Motion | yes | royalty free incl. games per ToS; no redistribution of the raw files; credit requested; free-code copies may differ |
| **Quaternius** Universal Animation Library 1 and 2 | 120+ and 130+ humanoid clips, root-motion and in-place versions, 8-way locomotion | FBX, GLB, .blend in the paid tier | yes | yes, CC0 for the free packs; newer releases fall under the Quaternius Asset License (no redistribution) |
| **Sketchfab** animated models | single animated models | varies | per model | per model: read each licence |

## Per source: import and retarget

- **Mixamo**: import with `bpy.ops.wm.fbx_import`, or the legacy `import_scene.fbx(automatic_bone_orientation=True)` when the bone rolls look wrong (only the legacy operator has that option in 5.3; `mixamo-fbx-import.md`). Humanoid only. Tick "In Place" when downloading locomotion you will drive from the engine. Only your last character is stored. Upload your own character so the auto-rig matches the proportions, or retarget onto your rig. Bones are `mixamorig:Hips` and the like (`mocap-retarget.md`).
- **ActorCore**: plain FBX import. An ActorCore Auto Setup add-on exists for Windows (Reallusion). Retarget with the constraint method or Auto-Rig Pro's remap.
- **Rokoko**: import the FBX (`mixamo-fbx-import.md`), then the Rokoko Blender plugin (1.4.4, tested up to Blender 5.2): Retarget panel, Build Bone List, fix wrong rows, Auto Scale, Use Pose (same rest pose on both rigs), Retarget. Floating feet: turn Auto Scale off or use "Current" pose.
- **CMU**: native files are ASF/AMC. Use a BVH conversion, or scale ASF/AMC by 0.056444 for metres `(derived from the CMU FAQ, single source)`. `bpy.ops.import_anim.bvh(...)` (parameters in `mocap-retarget.md`).
- **Bandai Namco**: BVH import, then retarget. It is research data under CC BY-NC 4.0: do not put it in a commercial game.
- **Truebones**: check the skeleton after import (animals have unusual hierarchies), then retarget or keep the native rig.
- **Quaternius**: FBX or GLB import; the .blend carries the rig. Pick the root-motion or in-place version to match your engine setup (`game-export.md`).

## Choose

| Situation | Source |
|---|---|
| Quick humanoid locomotion for a game | Quaternius (CC0), Mixamo |
| Many varied human moves, commercial | Mixamo, Rokoko, Truebones ProBones |
| Animals and creatures | Truebones ZOO |
| Study or a non-commercial project | CMU, Bandai Namco |
| A look you cannot get from a library | hand-key it (`character-craft.md`) |

## Traps

- A clip's rig and rest pose must match your target before a constraint retarget (T-pose to T-pose; `mocap-retarget.md`).
- Free tiers change: Mixamo and ActorCore licence pages are the contract, not this table.
- Mocap fps differs per source (24, 30, 60): set the scene rate to the clip before import or the timing shifts (`blender-animation` rule 1).
- Never train or fine-tune a model on Mixamo or ActorCore data.

## Sources

- https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html and the Mixamo Additional Terms (Adobe).
- https://actorcore.reallusion.com/motion/free and https://www.reallusion.com/license/content.html (Reallusion).
- https://rokoko.com/motion-library and https://support.rokoko.com/hc/en-us/articles/4410463481489-Retarget-an-animation-in-Blender (Rokoko).
- http://mocap.cs.cmu.edu/ (CMU Graphics Lab).
- https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset (Bandai Namco Research).
- https://truebones.gumroad.com/l/skZMC (Truebones).
- https://quaternius.com/packs/universalanimationlibrary.html, https://quaternius.itch.io/universal-animation-library-2 and https://quaternius.com/license (Quaternius).
