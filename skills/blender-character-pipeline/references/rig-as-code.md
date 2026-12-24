# Rig as code

## Armature

`build_rig()` creates the armature from a table of bone heads / tails measured from the built mesh (pivots from the ring centres: shoulder joint, elbow ring pair midpoint, wrist, crotch, knee pair, ankle; head pivot at the neck-skull joint; `HairRoot` at the hair centre). Rest pose = the modelled pose (arms down). Clean rolls: each deform bone's Z axis to the front (-Y in Blender), Foot / Toes Z up. Use the engine's humanoid names (Godot: Hips, Spine, Chest, UpperChest, Neck, Head, Left/RightShoulder, UpperArm, LowerArm, Hand, ThumbProximal, UpperLeg, LowerLeg, Foot, Toes; Roblox avatar bodies need the R15 hierarchy instead, see `blender-rigging/references/humanoid-bone-profiles.md`).

Sockets are child bones with deform off and zero roll, +Y pointing "out" (HatSocket under Head at the crown; FaceSocket at eye height on the face plane; BackSocket under UpperChest behind the shoulder blades; ToolSocket under RightHand inside the grip; NameplateAnchor 0.12 m above the hat top). Orient ToolSocket so the tool mounts with an identity transform.

## Procedural weights

Weights come from ring membership (`VIDX`), vertex groups and object attributes, not from hand painting:

- Head and face fully on Head; neck blends Neck -> Head.
- Joint ring pairs give the falloff (elbow, knee): ring A full on the upper bone, ring B half / half, beyond full on the lower bone.
- Shoulder: the cap top mostly on Shoulder (clavicle), the deltoid ring almost fully on UpperArm, the armpit mostly on UpperArm; the sleeve on UpperArm.
- Raised pockets fully on UpperLeg; hem and boot front follow LowerLeg / Foot.
- Layered pieces (vest, straps): copy the nearest body weights, smooth 2 passes; strap ends at the pack stay on UpperChest.
- Hair: `HairRoot` carries the scalp, fringe and locks; side clumps blend to UpperChest / Shoulder below shoulder height, clumps over the shoulder blend to Shoulder (UpperArm only far out), back clumps to UpperChest / Chest below about 1.30 m, fading to HairRoot at the nape. Normalise; crease vertices belong to both neighbouring clump groups.
- At most 4 influences (3 was enough on the body), all normalised.

Pinned modifier order on the body: Mirror -> GN_face_unmirror (GN) -> Armature -> Smooth by Angle. Hair and layered pieces have only Armature (so their shape keys export).

## Test poses (single-frame actions with fake users)

`idle` (rest + slight relax, arms keep their spread so sleeves do not cut the bust), `tool_hold` (the game's hold, for example right forearm forward and up, left hand near the tool's lower end; may need a small torso turn and collarbone forward to reach), `arms_up` (about 150 deg, shoulder stress), `foot_flex` (toes up 20 deg, hem vs boot), and an extra leg check (thigh forward 50 deg, knee 80 deg). Render each pose x 3 views plus joint close-ups, and count crossings per pose.

## What linear skinning cannot fix

For secondary motion (hair, capes) see `blender-simulation/references/spring-bones.md`.

Hair through raised arms (dozens of crossing pairs at 150 deg), the armpit "web" in arms-up, nape hair into the pack on a 30 deg head turn. Six hair-weight and four vest-weight variants did not beat the baseline. Fixes: spring / jiggle bones on the hair, corrective shape keys driven by the shoulder angle, or an extra ring between the shoulder top and the arm root. Report the counts; the owner decides.
