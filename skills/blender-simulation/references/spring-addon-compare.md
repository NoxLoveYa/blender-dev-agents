# Spring-bone add-ons: versions, solvers, pinning

Add-on facts from the Blender Extensions listings and the developer README as read in December 2026. The headless run of Wiggle Bones on 5.3.1 is in `spring-bones.md`; the solver options and pinning below were **not** run `(README, not run)`. Add-ons change often: re-read the listing before a shot.

## Wiggle Bones (Hans_Xwh, GPL-3.0-or-later)

- Version 1.1.2 (listing dated 2026-05-30, 1.1.2 on 2026-09-07). The listing says Blender 4.5 LTS and newer; the README says 5.0 and newer. They disagree: test on your build (it loaded and ran on 5.3.1).
- **Solvers** (per the README): Forward (default, fastest, cannot use pins), Backwards (accurate on long chains), Mixed, Dual (strongest pinning, most cost).
- **Pinning:** enable "Pinning on Armature", then set a Pin Target in the bone's Tail settings. Pinning accuracy follows the scene's Quality setting. Pinning was rewritten in 1.1.0 so it no longer depends on Blender constraints. "Bone Pairs" is still experimental.
- **Collision and bake:** collisions against meshes or collections with friction, bounce and stickiness. Bake turns the visible wiggle bones into keys, with preroll and a loop option. The baked keys are ordinary rotation keys: glTF and FBX carry them (`spring-bones.md`).
- Do not ship baked wiggle keys and an engine spring on the same chain (`engine-side.md`).

## Other add-ons (single source: a comparison written by the author of one of them, treat as biased)

| Add-on | Listed | Notes |
|---|---|---|
| Wiggle 2: RTX Edition | 2.4.0, 4.2 LTS and newer, updated for 5.0 and 5.1 | Predecessor of Wiggle Bones |
| Jiggle Physics (naelstrof) | 4.5.3, Blender 4.2+ | Verlet solver, squash and stretch |
| Jiggle Bake | 0.5.6, tested on 4.2.2, 4.5.15 and 5.2.3 | Bakes into a copy of the action; colliders are spheres, capsules, meshes and bones |

## Choosing

| Need | Route |
|---|---|
| A clip that never changes (cutscene) | any add-on, then bake |
| Engine-simulated gameplay hair or tails | no add-on: author the chain, simulate in the engine (`engine-side.md`) |
| Blender-native secondary motion | none found in the 5.0 to 5.3 release notes; the add-ons or the baker in `spring-bones.md` |

## Sources

- https://extensions.blender.org/add-ons/wiggle-bones/ and https://extensions.blender.org/add-ons/wiggle-bones/versions/
- https://github.com/Hans-xwh/wiggle-bones
- https://poppyos-tools.pages.dev/guides/wiggle-2-wiggle-bones-jiggle-physics-jiggle-bake-compared
