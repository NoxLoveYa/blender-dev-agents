# Mocap from video, posing tools and pose references

Plans and prices change monthly: read the pricing and licence page before you pay or ship. Some figures differ between pages; those are marked. Clip libraries: `motion-libraries.md`. Import and retarget: `mocap-retarget.md`.

| Tool | What it does | Output | Free tier | Commercial use |
|---|---|---|---|---|
| **Cascadeur** (Nekki) | AI-assisted posing, AutoPhysics, retargeting (Pro) | free: `.casc` only; Indie and Pro: FBX, DAE, USD, glTF | yes, non-commercial | Indie under $100k revenue, about $8 a month billed yearly; Pro about $33 a month billed yearly, unlimited; free tier: no commercial use |
| **Rokoko Vision** | video to mocap | FBX; BVH on paid | 30 s a month | not stated on the pricing page |
| **Move AI** | phone video to mocap (Move One) | FBX, BVH, USD, BLEND | personal plan, non-commercial | Standard and Advanced plans allow it (docs.move.ai); public prices differ between pages |
| **DeepMotion Animate 3D** | video to rigged animation, face and hand tracking | FBX, BVH, MP4, GLB | personal only; the allowance is quoted as 60 s a month in the FAQ and 25 credits a month on an aggregator | paid plans |
| **Plask** | browser mocap, multi-person | FBX, GLB, BVH | 15 s a day | not stated on the pricing page; a live link to Blender exists (2026) |
| **Posemaniacs** | free pose and 3D muscle references | online viewer only (FAQ: 3D data not usable in other apps yet) | yes | art you make from it may be sold (FAQ) |
| **Line of Action** | timed figure-drawing practice and photo sets | online only | yes | practice tools; subscriptions from $1.49 a month for extras |

## Use them

- **Video to mocap** gives rough clips: expect foot sliding and jitter. Import FBX or BVH (`bpy.ops.import_scene.fbx`, `bpy.ops.import_anim.bvh`), retarget by constraints, then clean (`action.clean`), plant the feet with IK and key the fingers by hand. Treat a clip as blocking, not as the final take.
- **Cascadeur** is a posing tool: export FBX from an Indie or Pro plan, import in Blender, bake and retarget. Its physics pass helps jumps and falls that are hard to key by feel.
- **Reference rule**: use your own or licensed footage for timing and silhouette only. Do not import a downloaded video or clip as a texture or asset unless its licence allows it.
- **Posemaniacs and Line of Action** train the eye; neither gives you Blender data.

## Learn more

- *Mocap and Retargeting*, CGDive Academy, https://academy.cgdive.com/courses, intermediate, paid.
- *Retarget an animation in Blender*, Rokoko Support, https://support.rokoko.com/hc/en-us/articles/4410463481489-Retarget-an-animation-in-Blender, text, free.

## Sources

- https://cascadeur.com/plans (Nekki).
- https://docs.move.ai/knowledge/move-ai-pricing-plans-credits (Move AI).
- https://plask.ai/en-US/pricing (Plask).
- https://deepmotion.com/animate-3d (DeepMotion).
- http://www.posemaniacs.com/faq (Posemaniacs).
- https://line-of-action.com/ (Line of Action).
