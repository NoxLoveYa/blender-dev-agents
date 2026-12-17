# Game-rig checklist

Sources: Playermotion lesson (Blender 5.2.3), CGDive videos, Roblox Creator Hub specs, our tests in 5.3.1. Run `check_rig` on the export copy.

## Checklist

- [ ] Deform bones only in the export; control, IK, pole and helper bones excluded.
- [ ] Deform bones follow controls through constraints, not parenting (`deform-rig-method.md`).
- [ ] One root bone at 0, 0, 0 above the hips. Deform flag on in the **export copy** only, so the exporter keeps it; it carries **no weights** (Roblox rejects any). In the authoring file keep it off, or re-running Automatic Weights puts weights on it.
- [ ] Names: `.L` / `.R`; no `.001` auto-suffixes except Rigify twist bones; for Godot humanoid retargeting use its bone names (`character-to-godot`), for Roblox the R15 names (`character-to-roblox`).
- [ ] At most 4 influences (engine limit; Weights > Limit Total 4, then Normalize All); exporter `export_influence_nb=4`.
- [ ] Vertex groups equal deform bone names; no extra groups; exactly one Armature modifier per mesh.
- [ ] Mesh and rig scale 1, 1, 1, rotation 0 (Ctrl+A). Roblox: all bones frozen, scale 1, rotation 0.
- [ ] Rest pose T or A, pose cleared (Pose Mode, A, Alt+G, Alt+R, Alt+S), `pose_position = 'POSE'`.
- [ ] No scale animation on deform bones unless the engine copes (setup B flat rig only).
- [ ] Bone count recorded. The Playermotion example is 16 (root + 15); no general target was found. Engine profiles (Roblox R15, Godot humanoid 56, Unity at least 15): `humanoid-bone-profiles.md`.
- [ ] Animation baked onto deform bones, constraints cleared or muted after the bake.
- [ ] Re-import the export into an empty scene and compare bones, influences, bounds (`blender-export/references/verify.md`).

## `check_rig` (run in 5.3.1, finds a stray `Group`, scale 2 and unnormalised weights)

```python
def check_rig(rig, meshes, max_inf=4):
    """Return a list of problems; an empty list means pass."""
    bad = []
    deform = {b.name for b in rig.data.bones if b.use_deform}
    roots = [b.name for b in rig.data.bones if b.parent is None]
    if len(roots) != 1: bad.append(f"{len(roots)} root bones: {roots}")   # control rigs have several; check the game rig
    if any(abs(s - 1) > 1e-4 for s in rig.matrix_world.to_scale()): bad.append("rig scale not 1")
    for b in rig.data.bones:
        if b.name[-4:-3] == "." and b.name[-3:].isdigit(): bad.append(f"auto-suffixed bone name {b.name}")
    for m in meshes:
        if any(abs(s - 1) > 1e-4 for s in m.matrix_world.to_scale()): bad.append(f"{m.name}: scale not 1")
        arms = [x for x in m.modifiers if x.type == 'ARMATURE']
        if len(arms) != 1 or arms[0].object != rig: bad.append(f"{m.name}: needs exactly one Armature modifier on {rig.name}")
        names = {g.index: g.name for g in m.vertex_groups}
        extra = [n for n in names.values() if n not in deform]
        if extra: bad.append(f"{m.name}: groups without a deform bone: {extra}")
        worst = unweighted = off = 0
        for v in m.data.vertices:
            ws = [g.weight for g in v.groups if g.weight > 1e-4]
            worst = max(worst, len(ws))
            if not ws: unweighted += 1
            elif abs(sum(ws) - 1) > 1e-3: off += 1
        if worst > max_inf: bad.append(f"{m.name}: {worst} influences on one vertex (max {max_inf})")
        if unweighted: bad.append(f"{m.name}: {unweighted} unweighted vertices")
        if off: bad.append(f"{m.name}: {off} vertices whose weights do not sum to 1")
    return bad
```

Rigify's `.001` twist bones trigger the suffix line: ignore those names. Rigid props that follow one bone are meshes without groups; exclude them from `meshes`.

## Playermotion export steps (glTF, deform bones only, tested on 5.2.3)

1. Save a copy. 2. Groups match bone names, one Armature modifier. 3. Weights > Limit Total 4 (all groups), Normalize All. 4. N panel scale 1, 1, 1 for mesh and rig. 5. Root bone Deform on (copy only). 6. Clear the pose. 7. Select the rig hierarchy (Outliner > right-click > Select Hierarchy). 8. File > Export > glTF 2.0: Format glTF Binary, Include > Selected Objects, Transform > +Y Up, Data > Armature > Export Deformation Bones Only, Skinning on with Bone Influences 4, Animation off for the rig-only test. 9. Import into an empty scene and expect 16 bones for the 15-deform-bone example, no `ik_` or `pole_` bones.

Pitfalls named there: exporting from the authoring file, forgetting Selected Objects (cameras and lights export), influences not 4, posing before export.
