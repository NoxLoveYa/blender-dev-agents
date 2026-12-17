# Assets through the Blender MCP: search, import, generate, size, ground

The MCP tool names and what they do come from the Blender MCP server's own instructions: `search_assets` and `import_asset` (Poly Haven, Sketchfab, Poly Pizza), `generate_3d` (one new textured model from text or an image, 1 to 3 minutes, may cost the user a credit), plus `execute_blender_code`, `look`, `get_scene_info`, `get_addon_status`. The MCP was **not** called while writing this file (the owner may be using it), so tool argument names are unverified. Everything in the code blocks ran in headless Blender 5.3.1.

## Order of preference

1. **What the project already has** (own library, earlier imports): reuse before downloading.
2. **A CC0 library** (`libraries.md`): Poly Haven models, textures and HDRIs through `search_assets` / `import_asset`, or the Kenney and Quaternius kits by hand.
3. **A CC BY or per-model-licence source** (Sketchfab, Poly Pizza): only with the licence visible in the result and a credit recorded (`licences-and-credits.md`).
4. **`generate_3d`** only when nothing above fits and the owner has said yes: it can cost a credit, takes minutes, and returns **one object**, never a scene, a ground or parts to assemble. The output licence follows the provider's terms; record them.

## Before importing

- A Poly Haven HDRI import becomes the owner's world lighting: back the file up first and say so (`blender-scripting/references/mcp.md`). `.hdr` / `.exr` load as `Linear Rec.709`: leave the colour space alone.
- State what you will fetch, its source, its licence and its credit need; wait for a yes when the licence is not CC0 or when it costs credit.
- Compare the polygon count with the style's usual range (`blender-style-lexicon`): a Sketchfab scan with 500k triangles is far above a low-poly scene's range; say so and offer a decimate or another asset.
- Work in a scene that can be thrown away; a download is untrusted data (`licences-and-credits.md`, rule 7).

## After importing: measure, size, ground

Imported and generated models arrive at arbitrary scale, offset and sometimes rotation. Read the reported `world_bounding_box` (or compute it) and fix it before building around it. Verified helpers (glTF import of a test file; scale 1.5 to reach 3 m, min z 0.0 and centre xy 0.0 after):

```python
from mathutils import Vector
def world_bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def fit_and_ground(objs, target_height):
    roots = [o for o in objs if o.parent is None]
    lo, hi = world_bbox(objs); f = target_height / (hi.z - lo.z)
    for r in roots: r.scale = r.scale * f; r.location = r.location * f
    bpy.context.view_layer.update()
    lo, hi = world_bbox(objs)
    for r in roots: r.location += Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))   # centre on x, y; base on z = 0
    bpy.context.view_layer.update()
    return f
```

Call `bpy.context.view_layer.update()` after import so `matrix_world` is current. Pick `target_height` from the scene: a character from the style spec (`lowpoly-character`), props from real-world sizes of the objects around them. For export, apply scale on mesh-only assets (`bpy.ops.object.transform_apply(scale=True)` with the object selected); for rigged ones scale the armature object instead and test the pose.

glTF files are Y-up and the importer converts to Blender's Z-up by default (a Blender-to-glTF-to-Blender round trip kept the same height on Z). `bpy.ops.import_scene.gltf` options (5.3): `import_pack_images`, `merge_vertices`, `import_shading`, `bone_heuristic`, `guess_original_bind_pose`, `import_scene_extras`, `import_select_created_objects`, `import_webp_texture`.

## Inspect every import

```python
for o in objs:
    if o.type != 'MESH': continue
    me = o.data; me.calc_loop_triangles()
    print(o.name, 'tris', len(me.loop_triangles), 'verts', len(me.vertices),
          'mats', [m.name if m else None for m in me.materials],
          'neg scale', o.matrix_world.determinant() < 0, 'uv', me.uv_layers.keys(), 'mods', len(o.modifiers))
print([(i.name, tuple(i.size)) for i in bpy.data.images])      # texture sizes
```

Ran on a glTF test cube: 12 tris, 24 vertices, one material, one UV map, no negative scale, no images. What to do with the numbers:

| Finding | Action |
|---|---|
| tris far above the style's range | State the gap; offer Decimate (Collapse) with a silhouette check, or another asset |
| Negative scale (`determinant < 0`) | Apply scale, then Mesh > Normals > Recalculate Outside |
| 4k or 8k textures on a small prop | Downscale or rebake to the style's texel density (`blender-uv-texturing`) |
| Many materials per prop | Merge into one atlas material for game use |
| No UVs on a generated model | Unwrap, then bake (`blender-character-pipeline/references/uv-and-paint.md` for the method) |
| Origin not at the base | Set origin to the base centre (Object > Set Origin) after grounding |
| Missing textures (pink) | Relink or repack: File > External Data > Find Missing Files |
| Messy topology from `generate_3d` | Retopo or rebuild as low-poly; treat it as a reference, not a final mesh |

## Look at it

Render a front and a 3/4 view next to a reference object of known size (a 1.7 m figure, a 1 m cube) with `look` or a review render; scale errors are obvious beside a reference and invisible alone. Then record the asset (`licences-and-credits.md`) and keep the downloaded originals outside the project repo.

## Failure notes

- `search_assets` results can be licence-mixed (Sketchfab); read the licence field per hit, not per source.
- Poly Haven's API asks for a User-Agent naming your tool and forbids scraping; the MCP integration handles that, a hand-written downloader must too (`libraries.md`).
- A generation or import that takes more than a few minutes: report and ask, do not retry in a loop (credits).
