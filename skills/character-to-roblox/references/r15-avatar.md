# R15 avatar body and modular parts on Roblox

Facts from create.roblox.com/docs unless marked; re-check the specification pages before publishing to the Marketplace.

## R15 avatar body

- **15 meshes** named with `_Geo` in Blender: Head, UpperTorso, LowerTorso, Left/RightUpperArm, Left/RightLowerArm, Left/RightHand, Left/RightUpperLeg, Left/RightLowerLeg, Left/RightFoot. Limbs capped and watertight; no n-gons or zero-area faces. Our one-mesh body has to be cut at these joints and capped.
- **Bones:** Root -> HumanoidRootNode -> LowerTorso -> UpperTorso -> Head, with the arms and legs per the part names; LowerTorso and Root at 0, 0, 0; export in I / A / T-pose.
- **Bone count:** the listed hierarchy has 17 names (`Root`, `HumanoidRootNode` and the 15 body parts; a tutorial example counted 16). Advanced R15 allows up to 37 optional extra bones (spine, chest, clavicles, fingers and the like), each skinned and named exactly; advanced rigs need `HumanoidRigDescription` (and `DigitsRigDescription` for articulated hands) added in Studio. Max 4 influences per vertex, none on `Root`. The armature carries the 15 meshes and 19 attachments; outer cages sit under one empty.
- **Blender FBX export for a body:** Path Mode Copy with Embed Textures on; Include > Custom Properties on; Transform > Apply Scalings = FBX Unit Scale; Armature > Add Leaf Bones off; Animation on with NLA Strips, All Actions and Force Start/End Keyframes off and Simplify 0.0; the scene range must cover every keyed frame. Apply or delete modifiers first.
- **Simulation:** Roblox documents no cloth simulation; joints and parts can be physically simulated, so a cape is bones, not cloth (`blender-simulation/references/engine-side.md`).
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
