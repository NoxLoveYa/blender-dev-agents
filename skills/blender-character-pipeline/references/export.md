# Export

## glTF (Godot, and Roblox glTF import)

Script it (`<char>_export.py` -> `export_all()`), never click it. It must leave the saved scene unchanged (visibility, selection, active object, shape-key values, rig pose and action, frame) and verify that afterwards.

- Character file: armature + skinned meshes only. `export_format="GLB"`, `use_selection=True`, `export_yup=True`, `export_apply=True` (Armature excluded automatically), `export_extras=False`, no cameras / lights / tangents, `export_morph=True` + morph normals, `export_skins=True`, `export_influence_nb=4`, **`export_def_bones=False`** (so non-deform socket bones export), `export_rest_position_armature=True`, `export_leaf_bone=False`, `export_image_format="AUTO"` (keeps PNG).
- **Shape keys vs socket bones (Godot):** Godot's docs warn that exporting non-deform bones (`export_def_bones=False`) gives wrong shading on shape-keyed meshes; `export_def_bones=True` is its documented setting there, but it drops the socket bones. This character keeps `False` and was checked in Godot (`character-to-godot`); if a keyed mesh shades wrongly, compare its normals in the engine and use named empties for sockets instead. Details: `blender-export/references/godot.md`.
- Animations: `export_animation_mode="ACTIONS"`, forced sampling, `export_anim_slide_to_zero=True`, `export_reset_pose_bones=True`. Single-frame pose actions become one key at t = 0; the engine keeps only tracks that move, so it must reset to rest before switching poses.
- Shape keys: set the fit keys to their export default (0) for the export, restore afterwards.
- Rigid props: export from temporary copies at identity, renamed to the file name (`hat_bucket`, `back_pack`, `tool_staff`), with child empties (`ToolTip`), no armature; delete the copies after.
- Write a reference JSON next to the engine check: bone heads and axes in Y-up (x, z, -y), posed heads per action, prop corners, tris per object. The engine-side check compares against it.

Blender's "Closest" interpolation exports as sampler mag NEAREST / min NEAREST_MIPMAP_NEAREST. Materials export with back-face culling unless the material is double-sided.

## FBX (Roblox's recommended path)

Apply Scalings = FBX Unit Scale (scale stays 1.0), Forward = Z, Up = Y (Roblox characters face +Z), Path Mode = Copy with Embed Textures, Add Leaf Bones off, Bake Animation off unless keyframed, transforms applied and pivots at 0, 0, 0. See `character-to-roblox`.

## Hand-off

After an owner hand-edit, re-export with the same script from the saved file (check `bpy.data.is_dirty` first), re-run the engine check, and commit the .blend and the exports together.
