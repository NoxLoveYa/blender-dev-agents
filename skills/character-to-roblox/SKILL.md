---
name: character-to-roblox
description: "Get a hand-built low-poly character, accessories and held tools from Blender into Roblox Studio: custom skinned NPC vs avatar-compatible R15 body, the 15 body parts, bones, attachments and cages, triangle and influence limits, FBX / glTF export settings and stud scale, pixel-sharp textures with SurfaceAppearance.ResamplerMode, face swaps vs FACS dynamic heads, rigid accessories and Tools. Facts from the Roblox Creator Hub (checked 2026-12). Use after blender-character-pipeline builds a character for a Roblox experience; art rules come from lowpoly-character."
metadata:
  opencode/autoinvoke: false
---

# Character → Roblox

All facts below are from create.roblox.com/docs pages unless marked; re-check the specification pages before publishing to the Marketplace, they change.

## Decide the target first

| Target | Needs |
|---|---|
| **Custom skinned NPC / in-experience character** (any bones) | General rigging rules only: ≤ 4 influences per vertex, no weight on the Root bone, root at 0, 0, 0, frozen transforms. Our Godot-style humanoid rig works. |
| **Avatar-compatible R15 body** (players can wear it, UGC) | The 15 body parts, the R15 bone hierarchy, attachments, 15 outer cages, and UGC validation. Mostly a re-split of the mesh, not just an export. |

## R15 avatar body

- **15 meshes** named with `_Geo` in Blender: Head, UpperTorso, LowerTorso, Left/RightUpperArm, Left/RightLowerArm, Left/RightHand, Left/RightUpperLeg, Left/RightLowerLeg, Left/RightFoot. Limbs capped and watertight; no n-gons or zero-area faces. Our one-mesh body has to be cut at these joints and capped.
- **Bones:** Root → HumanoidRootNode → LowerTorso → UpperTorso → Head, with the arms and legs per the part names; LowerTorso and Root at 0, 0, 0; export in I / A / T-pose.
- **Attachments** (Blender `_Att` suffix): Head: FaceCenter, FaceFront, Hat, Hair; UpperTorso: LeftCollar, RightCollar, Neck, BodyBack, BodyFront; LowerTorso: Root, WaistFront, WaistBack, WaistCenter; shoulders on the upper arms; RightGrip / LeftGrip on the hands; foot attachments. Map our sockets: HatSocket → Hat, FaceSocket → FaceFront, BackSocket → BodyBack, RodSocket → RightGrip.
- **Cages:** one `<PartName>_OuterCage` per part, from the Roblox template, vertex count and UVs unchanged.
- **Budgets per asset:** Head (DynamicHead) 4,000 tris; torso (upper + lower) 1,750; each arm 1,248; each leg 1,248; total 10,742. Any single mesh ≤ 20,000. A low-poly character is far under these.
- Studio's Avatar Setup can add rig, skinning, cages and attachments to a body; it still has to pass validation.

## Export from Blender

- Importer formats: `.fbx`, `.gltf` / `.glb` (keep rigs, skinning, animation, cages, vertex colours) and `.obj` (static only). glTF turns each primitive into a child MeshPart in a nested Model.
- FBX settings: Apply Scalings = FBX Unit Scale (Scale 1.0), Forward Z, Up Y (Roblox characters face +Z, stand on +Y), Path Mode Copy + Embed Textures, Add Leaf Bones off, Bake Animation off unless keyframed. Default FBX scaling imports huge. glTF needs no scale tricks.
- Scale: 25:7, about 3.57 studs per metre, so a 1.6 m character is about 5.7 studs, inside the Normal range of about 5.75–6.5 studs (from the DevForum importer announcement, June 2026). The importer's default unit is studs.
- Shape keys: generic blend-shape import is not documented; facial animation data becomes `FaceControls`. Do not rely on `hair_tuck` / `hair_pack` keys: give the hat its own hair-fit variant or make the hat sit over the hair.

## Textures and the pixel look

- Upload formats PNG, JPG, TGA, BMP; keep avatar textures ≤ 1024² (the docs conflict between 1024 and 4096); rigid accessory Marketplace textures ≤ 2048².
- **Pixel-sharp:** use `SurfaceAppearance` with `ResamplerMode = Pixelated` (nearest). `MeshPart.TextureID` is always bilinear, so a 256² pixel texture on TextureID blurs. All SurfaceAppearance maps must match the colour map size; one material per mesh, so split meshes by material (body / face / hair).
- **No unlit mode** is documented; only an emissive mask. Paint the lighting into the texture (as the style does anyway) and accept Roblox's lighting on top; keep contrast a little higher than in Godot.

## Faces

- A texture or decal swap on a separate face mesh is the simple route (not covered by the avatar specs).
- **Dynamic heads** (FACS) need at least 17 FACS poses (for example LeftEyeClosed, RightEyeClosed, EyesLookDown, JawDrop) for avatar bodies, a head ≤ 4,000 tris, and head geometry not sharing vertices with the body. Our painted-face style does not map to FACS without new blend shapes.

## Accessories and held props

- **Rigid accessory:** a single mesh ≤ 4,000 tris, Plastic, transparency 0, VertexColor 1, 1, 1, no scripts; attached through an Accessory with a named Attachment (HatAttachment, BodyBackAttachment …). Export with the origin at the attach point and transforms applied (community practice; the docs do not say it outright).
- **Held tool (the rod):** a `Tool` with exactly one part named `Handle`, not anchored; the Handle attaches to RightHand; tune `Tool.Grip` (a CFrame) by experiment. Put the fishing-line start (our `LineTip`) as an Attachment on the Handle.
- **Layered clothing** (vests, jackets) needs an Inner and an Outer cage and R15 weights; jackets use BodyFrontAttachment, pants WaistCenterAttachment.

## Modular parts on Roblox

A character split into slots on one skeleton (see `lowpoly-character/references/modular-parts.md`) maps to Roblox as:
the body as the 15 R15 parts; tops / bottoms as **layered clothing** (each needs its own inner and outer cage, not our
"≥ 3 mm out, ≥ 15 mm overlap" rule alone); hair, hats and back items as **rigid accessories** on HairAttachment /
HatAttachment / BodyBackAttachment; the rod as a Tool. Our shader tinting (shade map + mask + per-instance tints) has
no direct equivalent: Roblox colours come from `SurfaceAppearance.Color` (multiplies the whole map) or separate meshes
per colour region, so split masked regions into separate MeshParts or bake one texture per colourway. Body region
hiding is done by layered clothing's cage deformation, not a hide mask.

## Pitfalls

Non-watertight limbs, n-gons and zero-area triangles fail validation; any weight on Root or unauthorised bones fails; bones with non-identity transforms (freeze, scale 1, rotation 0); multiple `Handle` parts (a random one wins); anchored tool parts stick the character; hats floating off the head break Marketplace policy; changing cage vertex counts or UVs breaks layered fit.
