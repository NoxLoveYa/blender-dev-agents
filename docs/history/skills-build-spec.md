# Skill taxonomy (build spec)

History: the spec the skills were written from. The skills are written; their SKILL.md files are the truth and this file
is kept only as a record. Current design: [DESIGN.md](../DESIGN.md). The `research/` notes it cites are local and not
published.

## Common shape

Every new SKILL.md (under about 5 KB):

- Frontmatter: `name` (= folder), `description` (final, below), `metadata: {opencode/autoinvoke: false, blender-dev-agents: true}`; the hub and the 4 existing skills (`lowpoly-character`, `blender-character-pipeline`, `character-to-godot`, `character-to-roblox`) have only `blender-dev-agents: true` and stay advertised.
- `# Title`, one line of scope and where neighbouring topics live.
- `## Rules`: 5 to 10 rules with numbers, the ones that cost a redo when broken.
- `## Routing`: task -> `references/<file>.md`. The stubs list the planned files with what each holds; a file is
  written by the skill's author.
- `## Teach`: the three concepts to explain first, one line each.
- `## Do`: the build and check steps through the MCP or headless.
- `## Learn more`: the one to three best videos or courses (title, creator, URL, level); every URL is in `SOURCES.md`.

Style skills replace Teach and Do with their per-look sections and a Render presets section.

Research files: R1 `style-lexicon.md`, R2 `lowpoly-psx-ps2.md`, R3 `anime-toon-npr.md`, R4 `realistic.md`,
R5 `assets-trees-hardsurface.md`, R6 `fundamentals-rig-uv-anim.md`, R7 `render-pipeline-export.md`,
R8 `terrain-addons-hdri.md` (all in `research/`). "Gap" marks a topic no research covers yet.

## Router and lexicon

### `blender-hub` (advertised, with the 4 existing deep skills)

Start here for any Blender question or task: teaching, modelling, sculpting, UVs, texturing, materials, rigging, animation, Eevee / Cycles rendering, geometry nodes, terrain, trees, props, buildings, bpy scripting, the Blender MCP and headless runs, and export to Godot, Roblox, Unity or Unreal, in any style (low-poly, PS1 / PS2, anime / toon, hand-painted, cartoon, realistic, voxel). Maps the request to a target (render or game), style, object and task, and names the skills to load next; they load by ID. (The installed description in `SKILL.md` is shorter.)

- SKILL.md: target axis (render: film, short, trailer, still; game: which engine; pointer to
  `blender-export/references/render-vs-game.md`); load order; style words -> style id -> family skill; object words -> object id -> object skill and matrix
  file; task words -> task skill; engines -> export skills; when the 4 deep skills win; 3 to 5 worked examples;
  sources and transcripts. No references: the hub is one file.
- Research: R1 (style words and ids), every file (skill IDs).

### `blender-style-lexicon`

What each art style means in Blender, for every object type. One definition per style (PS1, N64, PS2, Dreamcast / GameCube, low-poly anime, flat low-poly, voxel, pixel-art 3D, anime cel, toon, Ghibli-like, Spider-Verse-like, hand-painted, cartoon, clay, realistic game, photoreal) with visual markers, reference games and films, usual triangle and texture ranges, shading, outlines and render preset, plus per-object matrices (character, prop, building, vegetation, rock, terrain, water, sky) saying how the style changes geometry, texture, shading and render. Load before building or judging anything whose look is named by a style.

- SKILL.md: the 17-row style table; choosing a style when two fit; the object routing table.
- References (written): `styles-retro-flat` and `styles-cel-painted-real` (the full definition per style id, added; the
  SKILL.md table is a summary), `character`, `prop`, `building`, `vegetation`, `rock`, `terrain`, `water`, `sky` (one
  matrix each, 17 rows); `defaults` (cross-style Blender defaults); `mistakes` (what breaks each style).
- Research: R1 Parts 1 to 4; R2 sec. 3; R3 sec. 3; R4 sec. 3; R5 sec. 3; R8 sec. 1 (water, styles) and sec. 4.

## Style families

### `blender-style-retro`

Retro console looks in Blender 5.3: PS1 (PSX), N64, PS2, Dreamcast / GameCube and late-90s low-poly anime. Per-era triangle and texture ranges, texture resolution, nearest filtering and dithering, vertex-colour lighting, imitating affine warp and vertex snapping, low-resolution renders and nearest upscale, fog, and how characters, props and environments change per era. Use when the owner names one of these looks or a game from that era.

- SKILL.md: shared rules; era table; render presets and textures pointers. Characters route to `lowpoly-character`.
- References (written): `psx`, `n64`, `ps2`, `dc-gc`, `lowpoly-anime`, `render-presets`, `psx-effects` (split from
  `render-presets`: vertex-snap and affine Geometry Nodes script), `textures`.
- Research: R2; R1 sec. 1 to 4 and 6; R7 sec. 1 (Pixel / PSX preset).

### `blender-style-lowpoly`

Modern flat low-poly, voxel and pixel-art 3D looks: faceted flat shading, palette-texture or vertex-colour materials, gradient atlases, voxel modelling and MagicaVoxel import, blocky characters, pixel-art 3D and HD-2D dioramas (pixelated renders, tilt-shift depth of field), usual ranges and lighting per look. Use when the owner asks for low-poly (Kenney or Synty-like), voxel or blocky, or pixel-art 3D.

- References (written): `lowpoly-flat`, `palette-texturing`, `voxel`, `pixel-3d`, `hd-2d` (split from `pixel-3d`),
  `render-presets`.
- Research: R1 sec. 5, 11, 15; R2 (flat low-poly rows). Voxel import and remesh steps came from web sources and Blender 5.3 tests.

### `blender-style-toon`

Anime, toon and NPR looks in Blender 5.3: cel shading (Shader to RGB, colour ramps, the 5.3 toon and material-lighting nodes), outlines (inverted hull, Line Art, Freestyle, compositor), face normal editing and face shadows, anime hair and eyes, Ghibli-like painterly scenes, Spider-Verse-like 2D look with stepped animation, NPR foliage, and render and colour settings for NPR. Use when the owner names anime, toon, cel-shaded, NPR, Ghibli, Genshin, Guilty Gear, Wind Waker or Spider-Verse looks.

- References (written, all eight as planned): `cel-shading`, `outlines`, `anime-face`, `anime-hair-eyes`,
  `ghibli-painterly`, `spiderverse`, `environment-npr`, `render-presets`.
- Research: R3 (all); R1 sec. 7, 8, 10, 16; R7 sec. 1 (Toon / NPR preset); transcripts (GG Xrd GDC talk, 5.3 light-node
  videos, face and normal videos); node chains built and rendered in headless 5.3.1.

### `blender-style-stylized`

Stylized 3D looks: hand-painted (WoW, Sea of Thieves or League of Legends-like: painted diffuse with light baked in, chunky shapes), Pixar or DreamWorks-like cartoon (shape language, exaggerated sculpted forms, stylized PBR) and claymation (clay surface, fingerprints, stop-motion timing). Use when the owner asks for stylized, hand-painted, cartoon, Pixar-like or clay looks.

- References (written, all five as planned): `handpainted`, `cartoon-3d`, `clay`, `shape-language`, `render-presets`.
- Research: R1 sec. 8, 9, 12; R3 sec. 3.4, 3.5; Blender Studio sculpting blog; WoW texturing devlog. Clay has no
  authoritative source: the recipe was built and rendered headless and is marked as starting values.

### `blender-style-realistic`

Realistic and photoreal work in Blender 5.3: realistic game assets (AAA-style PBR, high-to-low bake, texel density, scans), photoreal film and archviz scenes (Cycles, real-world scale and light), realistic characters (anatomy, sculpt, retopology, skin with subsurface scattering, eyes, hair with curves, clothing), and the look-dev loop against reference photos. Use when the owner asks for realistic, photoreal or AAA-quality results.

- References (written): `pbr-game-assets`, `photoreal-scenes`, `character-sculpt`, `retopo-bake`, `skin-shading`,
  `hair-curves`, `eyes`, `lookdev`, `render-presets`, `budgets`. `clothing` merged into
  `blender-characters/references/clothing.md`.
- Research: R4; R1 sec. 13, 14 (unverified); R7 sec. 1 (Cycles final).

## Object skills

### `blender-characters`

Characters and creatures in any style: proportions and heads-tall per style, blockout to base mesh, head, face and hand topology, deformation loops, clothing (modelled, solidify, cloth simulation), hair approaches (cards, mesh clumps, curves), eyes and mouths ready for animation, usual triangle ranges per style, and the hand-off to rigging. Use for any character or creature request; style specifics come from the lexicon and the style skill, code-built low-poly characters from lowpoly-character and blender-character-pipeline.

- References (written): `proportions`, `blockout-base-mesh`, `head-face`, `hands-feet`, `clothing`, `hair`,
  `eyes-mouth`, `creatures` (`creatures` and `hands-feet` are thin: general practice plus one article).
- Research: R4 sec. 3; R3 sec. 2.13 to 2.21; R2 sec. 3; `lowpoly-character` (link, not copy). Gap: hands, creatures.

### `blender-props`

Props, hard-surface models and vehicles: blockout to final, bevels and support loops versus the bevel and weighted-normal modifiers, clean booleans, kitbashing, trim sheets, high-to-low baking for game props, LODs, origins and sockets, collision, and usual triangle ranges per style. Use for weapons, furniture, tools, containers, machines, vehicles and any hard-surface object.

- References (written): `workflow`, `hard-surface`, `booleans-kitbash`, `organic-props`, `budgets-lods`, `game-ready`,
  `vehicles`.
- Research: R5, R1 matrix rows; web sources in the skill's Learn more. Verified in 5.3.1 (shading order, Boolean
  solvers, bake). Gap left: vehicle-specific sources (thin).

### `blender-architecture`

Buildings, interiors and modular level kits: grid and snapping, wall, floor and roof modules with metric sizes, doors and windows, trim sheets and tiling materials, procedural buildings with geometry nodes, ruins and damage, interiors, and exporting kit pieces to engines. Use for houses, castles, shops, dungeons, city blocks and any architecture.

- References (written): `modular-kit`, `building-shell`, `interiors`, `procedural-buildings`, `materials-trims`.
- Research: R5 (trims); web sources (Skyrim kit talks, Level Design Book, building codes) in Learn more and
  `SOURCES.md`; `Game-Maker-Skills/skills/blender-model-brief/references/environment-kit.md` (link, not read).

### `blender-vegetation`

Trees, bushes, grass and flowers: the Sapling Tree Gen add-on, geometry-nodes trees, hand-modelled stylized trees, leaf cards and alpha atlases, clumped stylized canopies with normal transfer, grass and ground cover, wind data in vertex colours, LODs and billboards for games, and usual ranges per style. Use for any plant or vegetation request.

- References (written, all five as planned): `trunks-branches`, `leaves-canopy`, `grass-groundcover`,
  `procedural-trees-gn`, `game-ready`.
- Research: R5; R3 sec. 2.17, 2.18, 3.7; R1 matrix (vegetation column); transcripts 3F5qaLC8TRY, 6hyztL8btlY. Gap filled
  by headless tests (Sapling 1.3.0, GN tree, Scatter on Surface, glTF export). Status: written, verified in 5.3.1.

### `blender-terrain`

Terrain in Blender 5.3: A.N.T. Landscape, geometry-nodes terrain and erosion approximations, displacement and heightmaps (16-bit images, height scale, adaptive subdivision), sculpted terrain, round trips with Gaea and World Machine, terrain texturing (slope and height blends, triplanar, splat maps), rocks and scatter on terrain, and terrain for game engines: chunking, LODs, heightmap export for Godot, Unity, Unreal and Roblox, collision. Use for landscapes, mountains, islands, canyons and any ground surface.

- References (written, all seven as planned): `ant-landscape`, `gn-terrain-erosion`, `displacement-heightmaps`,
  `sculpted`, `external-generators`, `texturing`, `game-export`.
- Research: R8 sec. 1; Roblox, Unity, Unreal, Gaea, World Machine and Terrain3D docs fetched for the gaps. Status:
  written, verified in 5.3.1 (engine imports not run).

### `blender-environment`

Rocks, cliffs, water and sky, and dressing a scene: rock and cliff modelling (sculpt, displace, remesh, decimate), rivers, lakes and ocean (Ocean modifier, stylized water), sky (Sky Texture, HDRI world, volumetric clouds), fog and atmosphere, scatter and set dressing, and composing an environment shot. Use for natural environment pieces other than terrain and plants, and for assembling a whole scene.

- References (written): `rocks-cliffs`, `water`, `sky-atmosphere`, `set-dressing`, `environment-shots`.
- Research: R8 sec. 1 (water) and sec. 4; R5 (rocks); R1 matrix (rock, water, sky rows); web sources for clouds and toon
  water. Sky Texture 5.3 enums and Ocean modifier verified.

## Task skills

### `blender-basics`

Teach Blender 5.3 from zero: interface, editors and workspaces, navigation, selection, modes, the hotkeys that matter per mode with their menu paths, transform, pivot and snapping, collections, preferences (GPU, undo, autosave, keymap, extensions), file habits (versions, append and link, pack resources, recover), what changed since 2.8 / 3.x / 4.x for people following old tutorials, and learning paths with the best free courses by level. Use for beginner questions, where-is-it questions, and whenever a step must be explained to the owner.

- References (written): `ui-and-navigation`, `hotkeys`, `preferences`, `files-and-data`, `version-changes`,
  `donut-course` (added: Blender Guru 5.0 donut as the first course), `learning-paths`, `teaching`.
- Research: R7 sec. 2; the YouTube sections of every file (learning paths). Hotkeys come from the 5.3.1 default keymap
  read headless; menu paths from the 5.3 UI scripts.

### `blender-modeling`

Polygon modelling, sculpting and topology in Blender 5.3: edit-mode tools, the modifier stack (mirror, subdivision, bevel, solidify, array, boolean, weighted normal), box, poly, curve and sculpt-first workflows, clean quad topology and edge flow for deformation, poles and support loops, shading (smooth by angle, custom normals), sculpt brushes, remesh and multires, retopology, mesh clean-up and checks (non-manifold, n-gons, applied scale). Use for any how-do-I-model question or topology question, and before building a mesh by hand or by code.

- References (written): `workflows` (added), `edit-tools`, `modifiers`, `topology`, `shading-and-normals`,
  `sculpting`, `retopology`, `mesh-checks`.
- Research: R6 sec. 3; R4 sec. 3; R5 sec. 3, 4; operator and modifier facts verified headless in 5.3.1.

### `blender-uv-texturing`

UVs, materials and textures in Blender 5.3: seams and unwrap methods, packing and texel density, UDIMs, shader nodes and the Principled BSDF for PBR, procedural materials and baking them to images, texture painting, baking (normal, AO, curvature, colour; high to low with a cage), trim sheets and atlases, vertex colours, pixel-art textures with Closest filtering, and round trips with Substance Painter, ArmorPaint or Krita. Use for any UV, material, texture or bake question or step.

- References (written): `uv-unwrap`, `packing-texel-density`, `shader-nodes-pbr`, `procedural-materials`,
  `texture-painting`, `baking`, `trims-atlases-vertex-colour`, `pixel-textures` (added), `external-painters`.
- Research: R6 sec. 3 and digest 11; R5; R4; R7 sec. 3; R2 sec. 4. Unwrap, pack, bake and node facts verified headless in 5.3.1.

### `blender-rigging`

Rigging in Blender 5.3: armatures and bone roles, deform versus control bones, Rigify (meta-rig, generate, exporting only the deform bones to engines), constraints and IK, automatic and painted weights with clean-up, shape keys, drivers and corrective keys, the Mixamo, Auto-Rig Pro and Game Rig Tools routes, and the game-engine rig checklist (at most 4 influences, no scale on bones, root at the origin, naming). Use for any rig, weight-paint, shape-key or driver question or task.

- References (written): `armature-basics`, `rigify`, `constraints-ik`, `weights`, `shape-keys-drivers`,
  `deform-rig-method` (new: CGDive control rig to deform-only game rig, as code), `game-rig-checklist` (with the
  `check_rig` script), `rig-routes`; links `blender-character-pipeline/references/rig-as-code.md`.
- Research: R6 sec. 1 to 3 (digests 1 to 5, 12, 13; game-ready rig checklist). Status: written, verified in 5.3.1.

### `blender-animation`

Animation in Blender 5.3: keyframes, the Graph Editor, actions with slots, the NLA, walk, run and idle cycles, game loops and root motion, camera animation (rigs, shake, focus pull, cuts, turntables), character craft (blocking to splining, motion paths, pose library, IK/FK, lip sync), props on characters (Child Of hand-offs, sockets), animation per art style (anime on twos, PS1, cartoon), motion libraries and licences (Mixamo, Rokoko, CMU), mocap retargeting, and exporting clips to engines. Use for any animation, camera-move or prop-in-hand question or task.

- References (written): `keyframes-graph`, `actions-nla`, `cycles`, `game-export`, `mocap-retarget`, plus
  `camera-animation` (Follow Path + Track To + Noise rig, focus, markers, bake, glTF camera), `character-craft`
  (blocking to splining, motion paths, 12 principles, IK/FK snap, lip sync), `props-on-characters` (Child Of without a
  pop, two-handed props, sockets), `animation-per-style` (anime on twos, PS1 and PS2, cartoon, in-place clips),
  `motion-libraries` (clips and licences) and `motion-tools` (video mocap, Cascadeur, pose references).
- Research: R6 digests 6 to 10 and the walk-cycle checklist; R7 sec. 2 (actions with slots); `research/animation-camera-props-physics.md`
  sec. 1 to 3, 6 and 8. Gap: NLA, mocap (filled by headless tests and web search; see the files). Status: written,
  verified in 5.3.1 (camera, Child Of, IK/FK, motion paths, Stepped, glTF camera and prop checks).

### `blender-simulation`

Secondary motion and physics in Blender 5.3 for characters and scenes: spring and jiggle bones (hair, tails, capes, body-part jiggle on a chest, belly or cheek bone), the Wiggle Bones add-on and a no-add-on spring baker, cloth (pinned capes and skirts), soft body, hair dynamics, rigid bodies, drivers and geometry-nodes simulation zones for reactive effects, baking every simulation for export (keys, shape keys, Alembic, vertex animation textures, flipbooks), what to simulate in Blender versus in the engine (Godot SpringBoneSimulator3D, VRM, Unity, Unreal, Roblox). Use for any jiggle, wiggle, cloth, physics, simulation or secondary-motion question or task.

- References (written): `spring-bones`, `cloth-softbody-hair`, `rigid-body`, `bake-for-export`,
  `interactive-procedural`, `engine-side`; links `blender-geometry-nodes/references/zones-and-sim.md` (zones),
  `blender-animation` and `blender-rigging` (no copy).
- Research: `research/animation-camera-props-physics.md` sec. 4, 5 and 9.7; Godot, Unreal, Unity and VRM pages read for
  the engine side. Status: written, verified in 5.3.1 (spring baker, Wiggle Bones, cloth, soft body, rigid body,
  Alembic, VAT, glTF export); engine behaviour read from docs, not run.

### `blender-render`

Rendering in Blender 5.3: Eevee, Cycles and Workbench settings with preview and final presets, GPU setup (OptiX, HIP, oneAPI, Metal), samples, denoising, light paths, colour management (AgX, Standard, Filmic, looks, exposure), lighting rigs and the world, cameras and lenses, the compositor, output formats and batch renders, turntables and review renders, and render-time budgets. Use for any render, lighting, camera or colour question, and before any final or review render.

- References (written): `eevee`, `cycles`, `workbench-and-review`, `colour-management`, `lighting`, `camera`,
  `compositor`, `presets`, `output-and-batch`, plus `changes-4x-to-53` (new: 4.2 to 5.3 render and API breakers).
- Research: R7 sec. 1, 2; R8 sec. 4 (HDRI chain); every `(?)` path of R7 re-checked in 5.3.1 (several were wrong: Eevee
  `ray_tracing_method` sits on `scene.eevee`, `cycles.use_auto_tile` still exists, Sky `NISHITA` is gone). Status:
  written, verified in 5.3.1.

### `blender-geometry-nodes`

Geometry nodes in Blender 5.3: fields and attributes, instancing and Realize Instances, distribute and scatter, curves to meshes, procedural modelling recipes (fences, stairs, walls, buildings, rocks, trees), repeat and simulation zones, node groups as reusable assets, baking, and making geometry-nodes output exportable to game engines. Use when a request is procedural, parametric, scattered or needs many variants.

- References: `fundamentals`, `scatter`, `curves`, `recipes`, `zones-and-sim`, `bake-and-export`, `node-assets`, plus
  `script-api` (build and evaluate trees by script, 5.2 modifier-input API) and `changes-5x` (4.x to 5.3 traps).
- Research: R5; R8 sec. 1 (geometry-nodes terrain); R3 sec. 2.18; 5.0 to 5.3 release notes; transcript 3F5qaLC8TRY. Status:
  written, node ids, recipes and counts verified in 5.3.1 headless.

### `blender-scripting`

Driving Blender from an agent: the Blender MCP in Code Mode (tools.blender execute_blender_code, look, get_scene_info, get_addon_status, search_assets, import_asset, generate_3d), headless runs (blender -b --factory-startup -P script.py -- args, exit codes, parallel jobs, PowerShell quoting), bpy patterns for 5.3 (data API before operators, context overrides, bmesh, node lookup by type, reading enums), deterministic builder scripts, measuring a scene (triangles, bounds, non-manifold, crossings), review renders from code, the safety rules (backup copy before edits, one job per Blender) and API changes that break old scripts. Load before any build task.

- References (written): `mcp`, `headless`, `bpy-patterns`, `builder-scripts`, `measure-and-check`, `safety`,
  `api-changes`.
- Research: R7 sec. 2, 4, 5; `blender-character-pipeline/references/scene-and-mcp.md` (link); the MCP tool signatures
  (catalog search, no call). Status: written, verified in 5.3.1 (MCP behaviour beyond the signatures unverified).

### `blender-export`

Export from Blender 5.3 to game engines and the web: glTF 2.0 and FBX settings, axes, units and scale, applying transforms, origins, naming and engine import suffixes, materials that survive export and baking procedural ones, LODs and collision meshes, animations and shape keys, per-engine recipes for Godot 4, Roblox, Unity and Unreal, and a verify-after-export check. Use whenever a model leaves Blender; rigged characters also load character-to-godot or character-to-roblox.

- References (written): `gltf`, `fbx`, `godot`, `roblox`, `unity`, `unreal`, `web`, `lods-collision`, `verify`, plus
  `render-vs-game` (render asset vs game asset: differences table and the 15-step conversion checklist).
- Research: R7 sec. 3; R6 digests 1 to 5; R8 sec. 1 (terrain export); `research/animation-camera-props-physics.md` sec. 9; the 2
  character-to skills (link). Gap: Unreal, web
  (filled from Epic and Unity docs and exporter tests; engine-side claims marked). Status: written, verified in 5.3.1.

### `blender-addons`

Which Blender add-ons and extensions to use per task, free and paid, with Blender 5.x compatibility notes: modelling and hard surface, retopology, UV packing, texturing, rigging and animation, terrain and scatter, trees, toon and NPR, import and export, pipeline tools; how to install from the Extensions platform or a zip, enable them from bpy, and check compatibility before recommending one. Use when the owner asks for a tool, or a task would be much faster with one.

- References: `catalogue` split in three by task: `catalogue-modelling-uv`, `catalogue-world-assets`,
  `catalogue-rig-texture-pipeline` (name, cost, 5.x status with date, built-in alternative, link), and `install`
  (GUI, CLI, bpy, compatibility check, permissions).
- Research: R8 sec. 2; extensions index and Superhive product pages read 2026-12-17. Status: written; platform versions and
  the CLI verified in 5.3.1.

### `blender-asset-libraries`

Asset sources for Blender work and their licences: HDRIs, textures and models (Poly Haven, ambientCG, Sketchfab CC, Poly Pizza, Kenney, Quaternius, BlenderKit, Blender Studio and others), what each licence allows, credits, the Asset Browser setup, the MCP's search_assets, import_asset and generate_3d, sizing imported models, and HDRI lighting setups per style (realistic, toon, low-poly). Use before downloading, importing or generating any asset, and when lighting a scene with an HDRI.

- References: `libraries`, `licences-and-credits`, `asset-browser`, `hdri-lighting`, `mcp-assets` (all written).
- Research: R8 sec. 3, 4; licence pages and the Poly Haven API read 2026-12-17. Status: written; HDRI orientation, sky-hiding
  methods, Asset Browser scripting and import fitting verified in 5.3.1 (the MCP itself was not called).

## Existing skills (done, copied in full)

`lowpoly-character`, `blender-character-pipeline`, `character-to-godot`, `character-to-roblox`: bodies unchanged except
that the two engine skills moved their long sections into `character-to-godot/references/modular-characters.md` and
`character-to-roblox/references/r15-avatar.md` (to fit 5 KB), and `blender-character-pipeline/references/export.md`
gained the shape-key note; frontmatter gains `metadata: {opencode/autoinvoke: false}`. Their descriptions are their
existing ones. Roles in
[DESIGN.md](DESIGN.md#the-existing-skills).
