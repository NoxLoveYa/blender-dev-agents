# Scene Effects: operators, order, toggles (5.3)

The effect stack lives on `scene.compositor_effects` (code recipe, essentials assets and measured renders: `compositor.md`). This file adds the operator set and the rules of the stack. Names read in Blender 5.3.1.

## Rules of the stack

- The first effect receives the scene's Combined render pass. Each later effect receives the output of the one before it; the last one gives the final image. Order changes the result: the manual's example stack is Exposure, Bloom, Vignette, Colour Grading.
- Each effect has its own switches: `enable_for_preview` (viewport) and `enable_for_render` (final render), both on by default, plus `is_active`, `show_expanded`, `name` and `node_group`.
- Shift-A adds an effect, Shift-D duplicates it (the copy reuses the same node group), X or Delete removes it (manual). A node group can be marked as a Scene Effect asset and reused across scenes.

## Operators (all exist; the first two ran)

| Operator | Parameters | Use |
|---|---|---|
| `scene.new_compositor_effect_node_group` | none | new effect with an empty group (Group Input and Group Output, an Image socket in and out) |
| `scene.duplicate_compositor_effect` | `name` | duplicate the active effect (ran: count went 1 to 2) |
| `scene.add_compositor_effect`, `scene.add_compositor_effect_menu` | none | add menu |
| `scene.add_compositor_effect_node_group_asset` | `asset_library_type`, `asset_library_identifier`, `relative_asset_identifier`, `session_uid` | add an asset effect such as Bloom |
| `scene.duplicate_compositor_effect_node_group` | none | give the active effect its own copy of the group |
| `scene.move_compositor_effect_to_index` | `name`, `index` | reorder |
| `scene.set_active_compositor_effect`, `scene.remove_compositor_effect` | `name` | select, delete |

`Scene.compositing_node_group` still returns the active effect's group but prints a deprecation warning: it is flagged for removal in Blender 6.0. Use `scene.compositor_effects[...]`.

Source: https://docs.blender.org/manual/en/5.3/compositing/scene_effects.html .
