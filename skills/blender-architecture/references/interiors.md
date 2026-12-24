# Interiors: rooms, furniture, lighting

Furniture and props themselves: `blender-props`. Camera and grade: `blender-environment/references/environment-shots.md` and `blender-render`.

## Room layout

1. Room shell from kit pieces or a grey box at the kit footprint; ceiling height from the kit table.
2. Circulation first: hallways at least twice the player's width (Level Design Book); real homes 0.9 to 1.2 m (arch2o); doors narrower than the hall to leave room for the frame.
3. Furniture on the grid or on a 0.25 m sub-grid; leave the full door width as clear floor on the swing side (arch2o); 0.6 to 0.9 m between a bed or table and a wall for a walkway (general reference).
4. Anchor pieces first (bed, table, counter, stove), then seating, then storage, then small props, then clutter (`blender-environment/references/set-dressing.md`).
5. Real sizes: table 0.75 m high, counter 0.9, chair seat 0.45, single bed 0.9 x 2.0 (general reference sizes).
6. Scale test: put the player or a 1.8 m human blockout in the room; check reach, doors and ceilings.

## Detail layers

- Floor, wall and ceiling materials from the kit's trim sheet and tiling materials (`materials-trims.md`).
- Skirting, door frames, cornices as trim pieces; wall thickness visible at openings (reveals).
- Lived-in detail: wear in corners, small objects off-grid, rugs and curtains, a few unique decals.
- Windows decide the light: place them before lamps.

## Lighting an interior (Blender 5.3)

### Cycles

- Windows: a Sun or an HDRI outside, plus an Area light at each opening with Light Portal on (`light.cycles.is_portal = True`, verified) so the sampler finds the openings; the portal is invisible. Portal over the window opening, facing inward.
- Lamps: Point, Spot or Area lights; light power in Blender watts is not physical watts, so set it by eye with the exposure fixed; warm colour about 2700 to 3200 K (Blackbody node or a warm colour).
- Bounces: more add noise (manual), so raise Light Paths > Max Bounces only when stacked glass goes black or corners stay too dark. Small bright lamps cause fireflies: lower Clamping > Indirect a little, and compare the brightness with 0 (off): clamping removes real light.
- Samples and denoiser: `CYCLES_DEFAULT` or the user's own (`blender-render/references/cycles.md`).

### EEVEE (5.x raytracing path)

- `scene.eevee.use_raytracing = True` with `ray_tracing_method` `'SCREEN'` or `'PROBE'`; `use_fast_gi = True` with `fast_gi_method` `'GLOBAL_ILLUMINATION'` or `'AMBIENT_OCCLUSION_ONLY'` (all verified settable). Place Light Probe volumes and spheres where the light changes (large rooms, windows).
- Shadows: `scene.eevee.use_shadows`; per-light `use_shadow`. Window light as a Sun plus an Area light inside the opening for soft fill.
- Volumetrics for god rays: `scene.eevee.volumetric_*`, world or box volume scatter at low density (`blender-environment/references/sky-atmosphere.md`).
- EEVEE has no light portal; place the area light in the opening directly.

### Game targets (baked lighting)

- Bake AO and lightmaps in the engine, or bake lighting to vertex colours for retro styles; avoid per-pixel dynamic lights in PS1 looks (fake with vertex colour and a few lamp sprites).
- Keep interior light colours coherent: one warm key (lamps), one cool fill (window).

## Style notes

- PS1 and N64 rooms: box shells with vertex-colour shading and a 128 px modular texture; lights are painted.
- Low-poly flat: palette colours, one soft light and one ambient colour; no HDRI.
- Toon: a flat key, a rim, outlined edges; keep indoor colours saturated.
- Realistic archviz: Cycles, real light power, filmic lens 18 to 28 mm at eye height 1.2 to 1.6 m (starting values; the render skill fixes the camera).

## Checks

- Triangles per room against the style row; number of unique materials (one trim sheet material plus few uniques).
- Light leaks at wall seams: overlap or extend the wall mesh behind the joint; add a trim cover.
- Light baked once: after moving furniture, rebake.
- Look through the camera and from a player view (eye height 1.6 m) before final.

## Traps

- Furniture off-scale (everything too big): measure against the human blockout.
- Windows with no outside: the room looks dark or blue; place a Sun or an HDRI.
- A portal must cover the whole opening and face inward; a portal elsewhere does not help.
- Ceiling lights with no ceiling fixture geometry: a bulb floating at the ceiling plane.
