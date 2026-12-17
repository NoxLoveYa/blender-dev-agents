# Interface, navigation, selection, modes (Blender 5.3, default keymap)

Every key here was read from the 5.3.1 default keymap (`Blender` preset). Menu paths come from the 5.3 UI scripts.

## What the owner sees at startup

- Default scene: `Cube`, `Light`, `Camera` in `Collection`. Workspace tabs in the Topbar: Layout, Modeling, Sculpting, UV Editing, Texture Paint, Shading, Animation, Rendering, Compositing, Geometry Nodes, Scripting.
- Areas in Layout: 3D Viewport (centre), Outliner (top right), Properties editor (bottom right), Timeline (bottom), Status bar (very bottom; right-click it to show scene statistics and version).
- Viewport parts: header (mode menu, View / Select / Add / Object menus, shading buttons, overlays, gizmos), Toolbar (`T`), Sidebar (`N`: Item, Tool, View tabs), navigation gizmo (top right).
- Properties tabs (top to bottom): Tool, Render, Output, View Layer, Scene, World, Collection, Object, Modifiers, Particles, Physics, Constraints, Data, Material, Texture. Only tabs that apply to the active object show.
- A workspace is a saved layout plus a mode; switching tabs can switch the mode (Sculpting enters Sculpt mode).

## Editors and areas

| Need | How |
|---|---|
| Change an area's editor | Editor-type dropdown (left of the header), or `Shift+F1` File Browser, `F2` Movie Clip, `F3` Node, `F4` Python Console, `F5` 3D Viewport, `F6` Graph, `F7` Properties, `F8` Sequencer, `F9` Outliner, `F10` Image, `F11` Text, `F12` Dope Sheet (all with Shift) |
| Maximise the area under the cursor | `Ctrl+Space` (toggle). `Ctrl+Alt+Space`: fullscreen without panels |
| Split, join, swap | Drag from an area corner; right-click a border for Vertical / Horizontal Split, Join |
| Find any command | `F3` (operator search). Sidebar search: `Ctrl+F` while hovering the sidebar (5.3), `Alt+F` clears |
| Quick favourites | `Q` (right-click a button > Add to Quick Favorites) |
| Open the manual page for a button | Hover it, `F1` |
| Rename active item | `F2`. Batch rename `Ctrl+F2` |
| Repeat last / redo panel | `Shift+R` repeat. `F9` reopens the redo panel. Panel sits bottom-left of the viewport |
| Undo, redo | `Ctrl+Z`, `Ctrl+Shift+Z` |
| Next / previous workspace | `Ctrl+PageDown` / `Ctrl+PageUp` |

## Viewport navigation

| Action | Mouse | Keyboard / laptop route |
|---|---|---|
| Orbit | `MMB` drag | Numpad `4 6 8 2` (step orbit); `Alt+LMB` drag with Emulate 3 Button Mouse; drag the navigation gizmo |
| Pan | `Shift+MMB` drag | `Ctrl+Numpad 4 6 8 2`; hand icon on the gizmo |
| Zoom | wheel, `Ctrl+MMB` drag | `Numpad +` / `-`, `Ctrl+=` / `Ctrl+-`; magnifier icon on the gizmo |
| Front / right / top | Numpad `1` / `3` / `7` | click an axis on the gizmo. `Ctrl+` the key gives back / left / bottom |
| Perspective <-> orthographic | Numpad `5` | gizmo: click the grid icon below it |
| Camera view | Numpad `0` | View > Cameras > Active Camera |
| Frame selection | Numpad `.` | `` ` `` pie, View Selected. `Home` = View All |
| Local view (isolate) | `/` | View > Local View, press again to leave |
| View pie | `` ` `` (backtick) | the way to get front/top/right without a numpad |
| Fly / walk | `Shift+` `` ` `` | View > Navigation > Walk/Fly |
| Roll view | `Shift+Numpad 4` / `6` | |
| Recentre on a point | `Alt+MMB` click | |

Preferences that fix a laptop: `Edit > Preferences > Input > Emulate 3 Button Mouse` (`inputs.use_mouse_emulate_3_button`, Alt) and `Emulate Numpad` (`inputs.use_emulate_numpad`). Keymap tab: `Grave Accent / Tilde Action` = Navigate (default) or Gizmos. Orbit style `inputs.view_rotate_method` is `TURNTABLE` by default. `Zoom to Mouse Position` and `Orbit Around Selection` are off by default.

## Selection (all editors that select)

| Action | Key |
|---|---|
| Click select / add-remove | `LMB` / `Shift+LMB` |
| Select through overlapping objects | `Alt+LMB` (cycles) |
| Box / circle / lasso | `B` or drag with the Select Box tool; `C`; `Ctrl+RMB` drag (`Ctrl+Shift+RMB` subtracts) |
| Cycle select tools | `W` |
| All / none / invert | `A` / `Alt+A` (or double-tap `A`) / `Ctrl+I` |
| Grow / shrink | `Ctrl+Numpad +` / `-` |
| Linked | `L` under cursor (edit mesh), `Ctrl+L` selected, `Shift+L` deselect under cursor |
| Similar | `Shift+G` |
| Parent / child (object mode) | `[` and `]` |

`A` selects all and never toggles unless Preferences > Keymap > Select All Toggles is on.

## Modes

| Mode | Enter | Notes |
|---|---|---|
| Object | default | transforms whole objects |
| Edit | `Tab` (toggle) | mesh vertices / edges / faces. Mesh select mode: `1` vertex, `2` edge, `3` face. `Shift+` adds a mode |
| Mode pie | `Ctrl+Tab` | Sculpt, Vertex / Weight / Texture Paint, Pose |
| Sculpt, paint | mode dropdown or workspace tab | brushes live in the asset shelf (`Shift+Space`) |
| Several objects in Edit mode | select them all, then `Tab` | |

Rules for beginners: edits that change geometry need Edit mode; moving, parenting, modifiers, materials work in Object mode. The header always shows the current mode.

## Transform, pivot, snapping

- `G` move, `R` rotate, `S` scale. Then `X` / `Y` / `Z` (global axis; press again for local), `Shift+X` excludes an axis, type a number, `Enter` confirms, `Esc` or `RMB` cancels. Hold `Shift` for fine control, `Ctrl` to snap increments.
- `Alt+G` / `Alt+R` / `Alt+S` clear location / rotation / scale. `N` > Item tab shows exact values.
- `.` pivot pie (median, 3D cursor, individual origins, bounding box, active). `,` orientation pie (Global, Local, Normal, View...). `Shift+S` snap pie (cursor to selected, selection to cursor).
- Snapping: `Shift+Tab` toggle, `Ctrl+Shift+Tab` popover (increment, vertex, edge, face, volume, origin (5.3)...). While transforming, `B` sets a snap base point (4.0+).
- 3D cursor: `Shift+RMB` places it; `Shift+C` resets it and frames all.
- Proportional editing: `O` toggle, `Alt+O` connected only, `Shift+O` falloff pie.
- Add objects: `Shift+A`, then fix size and segments in the redo panel. 5.3 adds Mesh > Quad Sphere.

## Shading, overlays, collections

- `Z` shading pie (Wireframe, Solid, Material Preview, Rendered). `Shift+Z` wireframe toggle. `Alt+Z` X-ray. `Shift+Alt+Z` overlays on/off.
- Overlays popover: Statistics (triangle and vertex counts), Face Orientation (blue front, red back), Wireframe, Normals (edit mode).
- Collections: `M` move to collection, `Shift+M` link to it, `Ctrl+G` create from selection (object mode). Outliner: eye = viewport, camera = render, `H` hide, `Shift+H` hide others, `C` new collection, `F2` rename. 5.3 adds custom sort order and `Shift+C` for a child collection (release notes; not in the keymap dump, unverified).
- Units: Scene > Units, Metric, scale 1.0, meters by default. Game exports want 1 unit = 1 m.

## Common traps

- "Nothing happens when I click": mouse over the wrong area. Keys act on the area under the cursor.
- Object looks flat-faceted: right-click > Shade Smooth (and see `blender-modeling` for Smooth by Angle).
- Gizmo or panels vanished: `T` / `N` toggle toolbar and sidebar; `Shift+Alt+Z` overlays; header arrow to restore hidden headers.
- Lost in space: `Home`, or Numpad `.` after selecting.
- Scale shows 1.0 but object looks stretched: edit-mode scaling changes the mesh, object scale changes the transform; apply with `Ctrl+A` > Scale.
