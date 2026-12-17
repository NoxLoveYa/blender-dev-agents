# Humanoid bone profiles: what each engine expects

Facts from the engines' own documentation (links at the end); nothing here was run in an engine. Bone counts are what a profile defines, not a Blender limit: aim for the profile when you want engine retargeting, and report a gap rather than refuse. The hard limits are the Roblox avatar rules and the 4 influences per vertex (`game-rig-checklist.md`).

| Target | Bones | What matters |
|---|---|---|
| Roblox R15 avatar body | The standard hierarchy lists `Root`, `HumanoidRootNode`, `LowerTorso`, `UpperTorso`, `Head`, three bones per arm and three per leg: 17 names, of which 15 are skinned body parts. A tutorial example counted 16 (Root + 15). Advanced R15 allows up to 37 more optional bones (spine, chest, clavicles, fingers, toes) | `LowerTorso` and `Root` at 0, 0, 0; no influence on `Root`; at most 4 influences per vertex; I, A or T pose; optional bones must be skinned and named exactly; advanced rigs need `HumanoidRigDescription` (and `DigitsRigDescription` for hands) inserted in Studio |
| Godot `SkeletonProfileHumanoid` | 56 bones in 4 groups: Body, Face, LeftHand, RightHand | Root `Root`, scale base bone `Hips`. Reference pose: T-pose, facing +Z, +Y from parent joint to child joint, +X rotation bends like a contracting muscle. Details: `character-to-godot/references/retarget-and-springs.md` |
| Unity Humanoid avatar | At least 15 bones | Avatar Mapping marks required bones with solid circles and optional ones with dotted circles; Unity interpolates unmapped optional bones, and mapping more of them improves retargeting. Mapping menu: Clear, Automap, Save, Load (`.ht` human template); Pose menu: Sample Bind-pose, Enforce T-Pose, Reset |
| Mixamo | `mixamorig:` set with motion on `Hips` | `blender-animation/references/mocap-retarget.md` |

Notes:

- The Godot class description once said 54 bones while its property table said 56 (4.4 docs); the current page says 56 in both places. Use 56 and look at the editor's bone map.
- A low-poly character can map only the Body group and leave face and finger bones out. Godot flags missing or duplicate mappings in colour on the bone map; the import still runs, but shared animations may not play right.
- Roblox says each optional bone must follow a fixed hierarchy and naming convention for its body part: copy the names from the specification page.
- Bone counts for custom engine rigs (no profile): no general target was found; record the count in the rig report.

## Sources

- https://create.roblox.com/docs/avatar/character-bodies/specifications and https://create.roblox.com/docs/art/modeling/rigging (Roblox Creator Hub).
- https://docs.godotengine.org/en/stable/classes/class_skeletonprofilehumanoid.html (Godot).
- https://docs.unity.com/en-us/engine/7000.0/manual/animation-section/animation-mecanim/avatar-creationand-setup/class-avatar and https://docs.unity.com/en-us/engine/7000.0/manual/animation-section/animation-mecanim/avatar-creationand-setup/retargeting (Unity).
