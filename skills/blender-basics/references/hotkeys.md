# Hotkeys per mode (Blender 5.3 default keymap)

Read from the 5.3.1 default keymap through a headless run; menu paths from the 5.3 UI scripts. Columns: key, action, where it lives in menus. Preferences can change several keys (Select With, Spacebar Action, Tool Keys, Tab for Pie Menu).

## Global (any editor)

| Key | Action | Menu |
|---|---|---|
| `Ctrl+N` / `Ctrl+O` / `Ctrl+Shift+O` | New / Open / Open Recent | File |
| `Ctrl+S` / `Ctrl+Shift+S` | Save / Save As | File |
| `Ctrl+Alt+S` | Save with incremented number | File > Save Incremental |
| `Ctrl+Q` | Quit | File > Quit |
| `Ctrl+,` | Preferences | Edit > Preferences |
| `F3` | Search every menu item and operator | |
| `F12` / `Ctrl+F12` | Render image / animation | Render |
| `F11` | Show last render | Render > View Render |
| `Space` | Play animation (default). `Shift+Space` opens the tool or brush popup | |
| `Ctrl+Z` / `Ctrl+Shift+Z` | Undo / redo | Edit |
| `Shift+R` / `F9` | Repeat last / adjust last operation | Edit |

## 3D Viewport, Object Mode

| Key | Action | Menu |
|---|---|---|
| `Tab` / `Ctrl+Tab` | Edit mode toggle / mode pie | mode dropdown |
| `Shift+A` | Add | Add |
| `G` `R` `S` | Move, rotate, scale | Object > Transform |
| `Alt+G` `Alt+R` `Alt+S` | Clear location, rotation, scale | Object > Clear |
| `Ctrl+A` | Apply menu (Location, Rotation, Scale, All Transforms, ...) | Object > Apply |
| `Shift+D` / `Alt+D` | Duplicate / duplicate linked | Object |
| `X` / `Delete` | Delete (`Shift+X` global) | Object > Delete |
| `H` / `Shift+H` / `Alt+H` | Hide / hide others / reveal | Object > Show/Hide |
| `Ctrl+J` | Join | Object > Join |
| `Ctrl+P` / `Alt+P` | Parent / clear parent | Object > Parent |
| `Ctrl+M` | Mirror (interactive) | Object > Mirror |
| `M` / `Shift+M` | Move / link to collection | Object > Collection |
| `Ctrl+G` | New collection from selection | Object > Collection |
| `Ctrl+1` ... `Ctrl+5` | Subdivision Surface modifier, level 1 to 5 (`Ctrl+0` removes) | |
| `I` / `K` | Insert keyframe / keyframe menu | Object > Animation |
| `Alt+Q` | Edit another object while in a mode | |
| `Right-click` | Object context menu (Shade Smooth, Set Origin, ...) | |

## 3D Viewport, view and shading

`Numpad 1 3 7` front, right, top (`Ctrl+` opposite); `5` persp / ortho; `0` camera; `.` frame selected; `Home` frame all; `/` local view; `` ` `` view pie; `Z` shading pie; `Shift+Z` wireframe; `Alt+Z` X-ray; `Shift+Alt+Z` overlays; `N` sidebar; `T` toolbar; `Shift+C` reset cursor and frame all; `Shift+RMB` place cursor; `Shift+S` snap pie; `.` pivot pie; `,` orientation pie; `Shift+Tab` snapping on/off; `Ctrl+Space` maximise area; `Shift+B` zoom to a box; `Ctrl+B` render border.

## Edit Mode, Mesh

| Key | Action | Menu |
|---|---|---|
| `1` `2` `3` | Vertex / edge / face select mode (`Shift` adds, `Ctrl` expands) | header |
| `Alt+LMB` / `Ctrl+Alt+LMB` | Edge loop / edge ring select | Select > Select Loops |
| `Ctrl+LMB` | Shortest path select | |
| `L` / `Ctrl+L` | Select linked under cursor / selected | Select > Select Linked |
| `Shift+G` | Select similar | Select > Select Similar |
| `Ctrl+Shift+M` | Select mirror | Select > Select Mirror |
| `E` | Extrude region along normal. `Alt+E` extrude menu | Mesh > Extrude |
| `I` | Inset faces | Face > Inset Faces |
| `Ctrl+B` / `Ctrl+Shift+B` | Bevel edges / vertices | Edge > Bevel Edges |
| `Ctrl+R` | Loop cut and slide (wheel = number of cuts) | Edge > Loop Cut and Slide |
| `K` | Knife | Mesh > Knife |
| `F` | Fill edge or face from selection | Edge/Face > New Edge/Face from Vertices |
| `Ctrl+Right-click` | Extrude to cursor | |
| `M` | Merge menu (At Center, At Cursor, Collapse, ...) | Mesh > Merge |
| `X` | Delete menu. `Ctrl+X` dissolve | Mesh > Delete |
| `P` | Separate. `Y` split | Mesh > Separate |
| `V` | Rip. `Alt+V` rip fill | Vertex > Rip |
| `J` | Connect vertex path | Vertex > Connect Vertex Path |
| `Shift+V` | Slide vertex. `G G` slides an edge | |
| `Alt+S` | Shrink / fatten | Mesh > Transform |
| `Ctrl+T` / `Alt+J` | Triangulate / tris to quads | Face menu |
| `Shift+N` / `Ctrl+Shift+N` | Recalculate normals outside / inside | Mesh > Normals |
| `Alt+N` | Normals menu | Mesh > Normals |
| `Ctrl+E` | Edge menu (Mark Seam, Mark Sharp, Crease, Bridge) | Edge |
| `Ctrl+F` / `Ctrl+V` | Face menu / vertex menu | Face / Vertex |
| `Shift+E` | Edge crease | Edge > Edge Crease |
| `U` | UV Mapping menu (Unwrap, Smart UV Project, ...) | UV |
| `H` / `Shift+H` / `Alt+H` | Hide / hide others / reveal | Mesh > Show/Hide |
| `O` / `Alt+O` / `Shift+O` | Proportional on / connected / falloff pie | header |
| `Shift+W` | Bend | Mesh > Transform |
| `Shift+Alt+S` | To Sphere | Mesh > Transform |
| `Ctrl+G` | Vertex group menu | Vertex |

Loop Tools in 5.3 are built in: Mesh > Transform > To Circle, Flatten, Space Edge Loops Evenly, Relax Edge Loops, Curve Edge Loops Between Selected, Fit Edge Loops To Annotation.

## Sculpt Mode (5.x brushes are assets; keys pick essential brushes)

`V` Draw, `S` Smooth, `G` Grab, `C` Clay Strips, `Shift+C` Crease Polish, `K` Snake Hook, `I` Inflate/Deflate, `P` Pinch/Magnify, `Shift+T` Scrape/Fill, `M` Mask (toggle). `F` size, `Shift+F` strength (drag, click to confirm). `[` `]` size down/up. `Ctrl+LMB` inverts a stroke, `Shift+LMB` smooths while held, `Alt+LMB` paints mask (5.1+), `Ctrl+Alt+LMB` erases mask. `A` mask pie, `Ctrl+I` invert mask, `Alt+M` clear mask, `Shift+A` expand mask, `Shift+W` expand face set, `H` hide face set, `Alt+H` show all. `R` change voxel size or dyntopo detail (hold and drag), `Ctrl+R` voxel remesh (or detail flood fill with Dyntopo). `Ctrl+0` ... `Ctrl+5` Multires level. `Shift+Space` brush asset popup.

## Weight Paint, Texture Paint, Vertex Paint

Weight Paint: `LMB` paint, `Ctrl+LMB` subtract, `Shift+LMB` smooth, `Shift+X` sample weight, `Ctrl+X` set weight, `F` / `Shift+F` size / strength, `Ctrl+F` weight, `1` `2` `3` face mask / vertex mask / bone selection, `K` vertex-group lock pie. 5.3 defaults: brush Add Weight, Multi-Paint and Auto-Normalize on.
Texture Paint: `LMB` paint, `Ctrl+LMB` erase mode, `Shift+LMB` smooth, `X` swap colours, `Shift+X` sample colour (`Ctrl+Shift+X` merged), `F` size, `Shift+F` strength, `1` face mask, `RMB` clone offset tools, `Esc` cancels the stroke (5.1+).

## Pose Mode

`R` `G` `S`, `Alt+G` `Alt+R` `Alt+S` clear pose, `I` insert key, `K` keying menu, `Shift+I` add IK, `Ctrl+Shift+C` add constraint, `Ctrl+C` / `Ctrl+V` copy / paste pose (`Ctrl+Shift+V` flipped), `Shift+W` bone options, `M` move to bone collection, `Ctrl+E` push, `Alt+E` relax, `Shift+E` breakdown.

## UV Editor

`1` `2` `3` vertex / edge / face (sync on by default since 5.0), `4` island select, `A` / `Alt+A`, `L` / `Ctrl+L` linked, `Ctrl+E` mark seam, `U` unwrap menu, `P` pin, `Alt+P` unpin, `Alt+V` stitch, `V` rip, `Y` split, `M` merge, `Shift+W` align, `Shift+S` snap pie, `Shift+Tab` UV snapping, `Ctrl+B` custom region (pack target), `Numpad 4 6 8 2` move one UDIM tile, `Shift+Numpad` move one pixel, `Ctrl+Numpad` dynamic step, `Home` frame all.

## Node Editor

`Shift+A` add, `Shift+D` duplicate, `X` delete, `Shift+X` delete and reconnect, `Ctrl+X` cut (5.3), `M` mute, `H` collapse, `Ctrl+H` toggle unused sockets, `Ctrl+G` group, `Ctrl+Alt+G` ungroup, `Tab` edit group, `F` join nodes (frame / new link), `J` link from active, `Ctrl+F` find node, `Ctrl+RMB` drag cut links, `Shift+RMB` drag add reroute, `Ctrl+Shift+LMB` connect to viewer / output (preview).

## Animation editors

`Left` / `Right` previous / next frame, `Up` / `Down` next / previous keyframe, `Shift+Left` / `Shift+Right` first / last frame, `Space` play, `Ctrl+Shift+Space` play reverse, `I` insert key, `Alt+I` delete key.

Anything not listed: `F3` search, or see the menu path in Blender's UI. Keys not in this file are unverified.
