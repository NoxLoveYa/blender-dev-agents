# Impact on skin: dent, wobble, travelling ripple

A hand, ball or fist hits a soft surface: it dents, bounces back, and a wave runs outwards. Everything here is built into Blender: no add-on, nothing to buy. Checked headless on 5.3.1 unless marked. Render target: keep the modifiers live. Game target: bake a cutscene (below); in gameplay use spring bones (`spring-bones.md`) or the same formula in a vertex shader `(not run)`.

## Which effect

| You want | Effect | Tool |
|---|---|---|
| Skin gives way under a contact | dent | Shrinkwrap + Smooth |
| The dent pushes volume up around it | rim | sculpted shape key, keyed |
| It bounces after the contact | wobble | `Impact` group below, or a spring bone |
| A ring runs over the skin | ripple | `Impact` group below |
| Two soft bodies press each other | mutual contact | soft body on both (`cloth-softbody-hair.md`) |

Anime and cartoon exaggerate it, realistic keeps it to millimetres, PS1 and low-poly usually skip it. The request decides.

## Setup, in this order

1. **Mask:** a vertex group `Impact`, 1.0 at the hit, falling smoothly to 0. A hard mask edge shows as a seam. Keep it off bone, teeth, nails and the far side of a thin limb.
2. **Modifier order:** Armature > Impact > Dent > Soft > Subdivision. The effect needs the posed mesh; the dent comes after the wave so skin stays out of the collider; Subdivision last keeps it smooth.
3. **Density:** about 5 vertices across `Width`, or the ring looks like spikes. A low-poly body cannot carry a ripple: use the wobble or a bone.
4. Apply the body's scale: the numbers are metres.

## The `Impact` node group (no cache)

The offset is a formula of time and distance, not a simulation: any frame can be rendered alone, and jumping to a frame gives the same mesh as playing to it.

```python
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def impact_group():
    t = bpy.data.node_groups.new("Impact", "GeometryNodeTree"); sock = t.interface.new_socket
    sock("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); sock("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    sock("Hit", in_out="INPUT", socket_type="NodeSocketObject")
    for name, v in (("Mask", 1), ("Hit Time", 0), ("Ripple", .006), ("Speed", .3), ("Width", .02), ("Fade", .35),
                    ("Wobble", .004), ("Wobble Hz", 4), ("Settle", .25), ("Radius", .06)):       # metres, seconds
        sock(name, in_out="INPUT", socket_type="NodeSocketFloat").default_value = v
    new = t.nodes.new; i = new("NodeGroupInput").outputs; out = new("NodeGroupOutput")
    def put(n, args):
        for s, a in zip(n.inputs, args):
            if isinstance(a, bpy.types.NodeSocket): t.links.new(a, s)
            else: s.default_value = a
        return n
    def M(op, *a): n = new("ShaderNodeMath"); n.operation = op; return put(n, a).outputs[0]
    fade = lambda x, length: M("EXPONENT", M("DIVIDE", M("MULTIPLY", x, -1), length))
    hit = new("GeometryNodeObjectInfo"); hit.transform_space = "RELATIVE"; t.links.new(i["Hit"], hit.inputs["Object"])
    far = new("ShaderNodeVectorMath"); far.operation = "DISTANCE"
    d = put(far, (new("GeometryNodeInputPosition").outputs[0], hit.outputs["Location"])).outputs["Value"]
    s = M("MAXIMUM", M("SUBTRACT", new("GeometryNodeInputSceneTime").outputs["Seconds"], i["Hit Time"]), 0)   # since the hit
    x = M("DIVIDE", M("SUBTRACT", d, M("MULTIPLY", s, i["Speed"])), i["Width"]); xx = M("MULTIPLY", x, x)     # from the crest
    ring = M("MULTIPLY", M("SUBTRACT", 1, M("MULTIPLY", xx, 2)), M("EXPONENT", M("MULTIPLY", xx, -1)))        # crest, trough each side
    ring = M("MULTIPLY", M("MULTIPLY", ring, i["Ripple"]), M("MULTIPLY", fade(s, i["Fade"]), M("MINIMUM", M("DIVIDE", s, .08), 1)))
    r = M("DIVIDE", d, i["Radius"])
    wob = M("MULTIPLY", M("SINE", M("MULTIPLY", M("MULTIPLY", s, i["Wobble Hz"]), math.tau)), fade(M("MULTIPLY", r, r), 1))
    wob = M("MULTIPLY", M("MULTIPLY", wob, i["Wobble"]), fade(s, i["Settle"]))
    off = new("ShaderNodeVectorMath"); off.operation = "SCALE"
    t.links.new(new("GeometryNodeInputNormal").outputs[0], off.inputs[0])
    t.links.new(M("MULTIPLY", M("ADD", ring, wob), i["Mask"]), off.inputs["Scale"])
    pos = new("GeometryNodeSetPosition"); t.links.new(i["Geometry"], pos.inputs["Geometry"])
    t.links.new(off.outputs[0], pos.inputs["Offset"]); t.links.new(pos.outputs[0], out.inputs[0])
    return t

def find_hits(body, collider):          # [(first contact frame, release frame, world point)]; run it before adding the effects
    sc = bpy.context.scene; hits = []; start = None
    def tree(o):
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh()
        v = [e.matrix_world @ p.co for p in m.vertices]; f = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear()
        return BVHTree.FromPolygons(v, f), v, f
    for fr in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(fr); (a, v, f), (b, _, _) = tree(body), tree(collider); pairs = a.overlap(b)
        if pairs and start is None:
            c = [v[k] for p, _ in pairs for k in f[p]]; start = (fr, sum(c, Vector()) / len(c))
        elif not pairs and start: hits.append((start[0], fr, start[1])); start = None
    return hits + ([(start[0], None, start[1])] if start else [])

def add_impact(body, collider, hit, mask="Impact", **values):      # one call per hit; then add Subdivision
    sc = bpy.context.scene; frame, _, point = hit
    e = bpy.data.objects.new("Hit_%d" % frame, None); sc.collection.objects.link(e); e.location = point
    m = body.modifiers.new("Impact_%d" % frame, "NODES"); m.node_group = bpy.data.node_groups.get("Impact") or impact_group()
    ids = {s.name: s.identifier for s in m.node_group.interface.items_tree if s.in_out == "INPUT"}
    inp = lambda name: getattr(m.properties.inputs, ids[name])
    inp("Hit").value = e; inp("Mask").type = "ATTRIBUTE"; inp("Mask").attribute_name = mask
    for k, v in {"Hit Time": frame / (sc.render.fps / sc.render.fps_base), **values}.items(): inp(k).value = float(v)
    if "Dent" not in body.modifiers:
        n = body.modifiers.new("Dent", "SHRINKWRAP"); n.target = collider; n.wrap_method = "NEAREST_SURFACEPOINT"
        n.wrap_mode = "OUTSIDE"; n.offset = .001; n.vertex_group = mask
        q = body.modifiers.new("Soft", "SMOOTH"); q.factor = .5; q.iterations = 3; q.vertex_group = mask
    for name in ("Dent", "Soft"): body.modifiers.move(body.modifiers.find(name), len(body.modifiers) - 1)
    return e, m
```

- On a moving character, parent the `Hit_<frame>` empty to the bone under the skin (keep transform), or the ring stays behind in the air.
- `find_hits` compares surfaces: a collider that jumps deep inside between two frames is missed. Put the empty and `Hit Time` by hand then.
- Bounce when the hand leaves: first call with `Wobble=0`, then a second one, `add_impact(body, collider, (release, None, point), Ripple=0, Wobble=.008)`.
- Distance is a straight line, not along the skin: the mask must stop the ring from reaching a second limb nearby.

## Tune one value at a time

| Problem | Change |
|---|---|
| Ring flashes by | lower `Speed` before you raise `Ripple` |
| Ring too sharp, spikes | raise `Width`, or add density |
| Bounce too fast / too long | lower `Wobble Hz` / lower `Settle` |
| Seam at the edge | soften the mask |
| Dent edge too sharp | more `Soft` iterations (more also flattens the masked area slightly at rest: compare a frame with no contact) |
| Nothing moves | mask name, `Hit Time` inside the range, collider really reaches the masked zone |

Check with numbers: the largest offset in mm at the hit, +4, +10 and +24 frames, and how far from the hit the moved vertices reach. The reach must grow, the size must shrink, and before the hit it must be the plain mesh. Test (30 cm ball, 4 cm hitter pressed 18 mm deep, hit at frame 10): reach 23, 57, 89, 98 mm at frames 10, 12, 14, 17; no vertex inside the hitter.

## Other built-in routes

- **Dynamic Paint, Wave surface** (body = canvas, collider = brush): the contact itself makes the ring, and it bounces at the mesh border. It is a simulation: step or bake every frame. It moved the whole test body (156 mm away after 48 frames), so limit it.
- **Wave modifier:** rings only in the object's local XY plane, so on a body side it gives straight bands, not a circle; rotating the start object changed nothing. Good for water and flags.

## Bake for a clip

Use the shape-key recipe in `bake-for-export.md` over the impact frames only. The points already contain the pose: remove Armature **and** the effect from the baked copy, or it deforms twice. Large meshes: Alembic. PC2 and Alembic need the same vertex count and order on the target.

## Learn more

- *How to Add Jiggle and Impact Waves in Blender*, Auron3d, https://www.youtube.com/watch?v=VhgsM_fG4fk, 10:42, beginner, free video. Watch it for how each effect should look and which slider to move first; it uses an add-on whose wave and jiggle effects are paid, and the group above replaces them.
