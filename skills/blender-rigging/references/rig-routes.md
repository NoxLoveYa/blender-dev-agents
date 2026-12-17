# Rig routes

Pick one route per character; do not mix two rig systems on one mesh.

| Route | Cost | Best for | Exports | Limits |
|---|---|---|---|---|
| **Hand rig** (`armature-basics.md`) | free | Low-poly, props, creatures, any custom bone set | Direct | You build every bone, weight and test pose |
| **Rig as code** (`blender-character-pipeline/references/rig-as-code.md`) | free | Characters rebuilt from scripts: bones from measured joints, procedural weights, sockets | Direct | Weights must be code too (a rebuild drops painted ones) |
| **Rigify** (`rigify.md`) | free, bundled | Animator-friendly humanoids and animals with IK / FK | Via game-rig copy or `export_def_bones` | 35 to 160 deform bones; needs a game rig for engines |
| **Mixamo auto-rig** | free with an Adobe account (terms unverified: read Adobe's current terms before shipping) | Fast humanoid + a large animation library | FBX | `mixamorig:` bone names, motion on `Hips` (no root bone), armature scale 0.01 on import `(single source)`; not for non-humanoids |
| **Auto-Rig Pro** | paid, about $50 full (Superhive listing, price not re-checked) | Humanoid and quadruped rigs, game export presets for Unity, Unreal, Godot, a Remap retargeter | FBX / glTF | Listed for Blender 2.93 to 5.2; 5.3 `(unverified)` |
| **Game Rig Tools** (`deform-rig-method.md`) | pay what you want, $15 suggested | Control rig to deform-only game rig, Action Bakery | glTF / FBX | 5.x support `(unverified)`; the code in `deform-rig-method.md` replaces it |
| **Engine rig** (Godot humanoid, Unity Humanoid, Roblox R15, UE Mannequin) | free | Reusing the engine's animation | per engine | Bone names and hierarchy are fixed by the engine |

## Mixamo notes

- Upload a T-pose character or use Mixamo's; download FBX with skin for the first clip and without skin for later clips on the same rig `(single source)`. Importer, scale and slot details: `blender-animation/references/mixamo-fbx-import.md`.
- Bone names carry the `mixamorig:` prefix; Unreal community rename tables map them to Epic names.
- Root motion sits on the `Hips` bone; "In Place" versions remove travel. A root bone, if needed, is added by hand or an add-on.
- Retarget by constraints and bake: `blender-animation/references/mocap-retarget.md`.

## Choosing

1. Engine rig fixed (Roblox avatar, UE Mannequin, Godot humanoid library)? Build to that skeleton, export deform bones only.
2. Needs lots of animation from libraries? Mixamo or the engine's rig, retarget in Blender or in the engine.
3. Animator-driven cutscenes with IK? Rigify + game-rig copy.
4. Low-poly, few bones, code-built? Hand or code rig (`blender-character-pipeline/references/rig-as-code.md`), 15 to 25 bones.

Check every rig with `game-rig-checklist.md` before export.
