# R15 avatar body and modular parts on Roblox

Facts from create.roblox.com/docs unless marked; re-check the specification pages before publishing to the Marketplace.

## R15 avatar body

- **15 meshes** named with `_Geo` in Blender: Head, UpperTorso, LowerTorso, Left/RightUpperArm, Left/RightLowerArm, Left/RightHand, Left/RightUpperLeg, Left/RightLowerLeg, Left/RightFoot. Limbs capped and watertight; no n-gons or zero-area faces. Our one-mesh body has to be cut at these joints and capped.
- **Bones:** Root -> HumanoidRootNode -> LowerTorso -> UpperTorso -> Head, with the arms and legs per the part names; LowerTorso and Root at 0, 0, 0; export in I / A / T-pose.
- **Attachments** (Blender `_Att` suffix): Head: FaceCenter, FaceFront, Hat, Hair; UpperTorso: LeftCollar, RightCollar, Neck, BodyBack, BodyFront; LowerTorso: Root, WaistFront, WaistBack, WaistCenter; shoulders on the upper arms; RightGrip / LeftGrip on the hands; foot attachments. Map our sockets: HatSocket -> Hat, FaceSocket -> FaceFront, BackSocket -> BodyBack, ToolSocket -> RightGrip.
- **Cages:** one `<PartName>_OuterCage` per part, from the Roblox template, vertex count and UVs unchanged.
- **Avatar-item limits per asset (platform limits, hard; warn before, offer a split or LOD):** Head (DynamicHead) 4,000 tris; torso (upper + lower) 1,750; each arm 1,248; each leg 1,248; total 10,742. Any single mesh <= 20,000 (engine limit). A low-poly character is far under these.
- Studio's Avatar Setup can add rig, skinning, cages and attachments to a body; it still has to pass validation.

## Modular parts on Roblox

A character split into slots on one skeleton (see `lowpoly-character/references/modular-parts.md`) maps to Roblox as:
the body as the 15 R15 parts; tops / bottoms as **layered clothing** (each needs its own inner and outer cage, not our
">= 3 mm out, >= 15 mm overlap" rule alone); hair, hats and back items as **rigid accessories** on HairAttachment /
HatAttachment / BodyBackAttachment; the held tool as a Tool. Our shader tinting (shade map + mask + per-instance tints) has
no direct equivalent: Roblox colours come from `SurfaceAppearance.Color` (multiplies the whole map) or separate meshes
per colour region, so split masked regions into separate MeshParts or bake one texture per colourway. Body region
hiding is done by layered clothing's cage deformation, not a hide mask.
