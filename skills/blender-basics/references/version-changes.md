# What changed since 2.8 / 3.x / 4.x (for people following old tutorials)

Sources: Blender developer release notes 4.0 to 5.3 (CC BY-SA 4.0), plus checks in a headless 5.3.1. When a tutorial's screen does not match, find its version in the video title or upload date, then use this table.

## Still the same since 2.8

Left-click select, `Spacebar` plays, `Shift+A` add, `Tab` edit mode, `G R S`, `Ctrl+R` loop cut, `Alt+A` deselect, `N` and `T` panels. A pre-2.8 tutorial (right-click select, `Ctrl+Space` as menu, layers `M` 1-20, Blender Internal render) is not usable.

## By version

| Version | Change | What old tutorials say | Do now |
|---|---|---|---|
| 3.0 / 3.x | Cycles X, geometry-nodes fields, asset browser (from memory, not re-read) | node names that no longer exist | search by name in `Shift+A` |
| 4.0 | Bone layers became **bone collections** (colours per bone) | "layer 29", numbered bone layers | Armature data > Bone Collections |
| 4.0 | Principled BSDF rewritten: `Subsurface` uses Base Color with `Subsurface Weight` / `Radius` / `Scale`, `Specular` became `Specular IOR Level` + `IOR`, `Coat`, `Sheen`, `Emission Strength`, `Transmission Weight` | "Specular 0.5", "Clearcoat", "Sheen Tint as colour only" | use the new socket names (list in `blender-uv-texturing`) |
| 4.0 | AgX replaced Filmic as the default view transform; Filmic colour spaces still load | "set Filmic" | Scene > Color Management > View Transform: `Standard` for flat colours, `AgX` default |
| 4.0 | `Shift+A` in the Properties editor opens Add Modifier; snap base point with `B` while transforming | menu clicks only | |
| 4.1 | **Auto Smooth removed.** Meshes behave as if smoothing at 180 degrees; sharpness comes from the `sharp_edge` attribute; **Smooth by Angle** is a node-group modifier | "Object Data > Normals > Auto Smooth" checkbox | Object > Shade Auto Smooth (adds the modifier), or `F3` > Shade Smooth by Angle (sets the attribute only) |
| 4.1 | Musgrave Texture node removed (`ShaderNodeTexMusgrave` does not exist in 5.3) | Musgrave node | Noise Texture with Detail, Roughness, Lacunarity (4.0+) |
| 4.2 | EEVEE Legacy replaced by EEVEE (Next) | "Soft shadows", "Screen Space Reflections" tabs, material "Blend Mode" (deprecated, `blend_method`) | Material > Settings > Render Method `Dithered` / `Blended` (`surface_render_method`) |
| 4.2 | **Extensions** platform replaces the add-on browser; Shade Auto Smooth pins the modifier last | "Preferences > Add-ons > Install" | Get Extensions, Install from Disk |
| 4.3 | **Minimum Stretch** unwrap method (SLIM); brush assets and asset shelf; Grease Pencil v3 | | UV > Unwrap > method Minimum Stretch |
| 4.4 | **Slotted actions** (one action can animate several data-blocks); Select Poles; Join Triangles gets Topology Influence | `bpy.data.actions` scripts assuming one slot | use slots in scripts |
| 4.5 LTS | Manifold boolean solver; Retopology overlay default offset 0.2 m to 0.01 m; "free" custom-normal storage | Boolean solver `Fast` vs `Exact` | Solver `Manifold` for closed meshes |
| 5.0 | EEVEE engine id `BLENDER_EEVEE_NEXT` back to `BLENDER_EEVEE`; `use_nodes` on materials, worlds, scenes deprecated (materials always have nodes) | scripts doing `mat.use_nodes = True` | still works, no effect; read `mat.node_tree` |
| 5.0 | Boolean solver renamed `Fast` to `Float` (enum `FLOAT`); new Geometry-Nodes **Array**, Scatter on Surface, Instance on Elements, Randomize Instances, Curve to Tube, Geometry Input modifiers; legacy Array still adds `ARRAY` | | Add Modifier > Generate > Array shows the new one |
| 5.0 | UV sync selection on by default; one selection shared by all UV maps | UVs only show selected faces when sync is off | `ts.use_uv_select_sync` |
| 5.0 | Brush size is the **diameter**, not radius; unified brush settings are per mode; brush colours are scene-linear; `brush.sculpt_tool` became `sculpt_brush_type`; Paint Pixel Art / Erase Pixel Art brushes | | |
| 5.0 | Data-block names 255 bytes; packed linked data; compressed saves default; working colour space per file; ACES views; Point Density texture node and Sky Texture `sun_direction` inputs removed | | |
| 5.1 | Face-centre snapping; Esc cancels a texture-paint stroke; Blur sculpt brush; `Alt+LMB` temporary mask brush; loop / ring select delimiters (redo panel) | | |
| 5.2 LTS | Loop Tools To Circle, Space, Flatten native; Scene Project sculpt brush; UV Select by Winding, `Original Bounding Box` unwrap option; texture-paint auto-save | "Enable Loop Tools add-on" | Mesh > Transform |
| 5.3 | Quad Sphere primitive; Loop Tools complete (Relax Edge Loops, Curve Edge Loops Between Selected, Fit Edge Loops To Annotation); edit-mode Dimensions in the sidebar; Origin snapping; sidebar search `Ctrl+F`; Outliner custom order; **projects**; weight paint defaults (Add Weight brush, Multi-Paint, Auto-Normalize, Mirror Vertex Groups on); Vertex and Weight Paint automasking; Multires shows textures in Sculpt; Node editor `Ctrl+X` cuts; Viewport Compositor on by default; Vulkan default | | |

Not yet in 5.3: the 5.4 alpha notes exist; do not quote 5.4 features as available.

## Checks the agent can run

- Version: `blender --version`, or `bpy.app.version_string` in a script.
- A tutorial step that names a missing node or property: `hasattr(bpy.types, "ShaderNodeTexMusgrave")`, or list `bpy.types.Material.bl_rna.properties.keys()`.
- Never repair a script with `mat.use_nodes = True` as a fix: since 5.0 it does nothing.

## Pitfalls in old files

- A 4.0 file with Auto Smooth opens with a hidden Auto Smooth modifier-like node group; check the modifier stack.
- Bone-layer rigs convert to collections automatically; names stay.
- Extension-era add-ons install under `bl_ext.<repo>.<name>` module names, not `<name>`.
