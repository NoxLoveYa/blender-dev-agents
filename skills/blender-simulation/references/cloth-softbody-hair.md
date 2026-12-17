# Cloth, soft body and hair dynamics

Checked headless on 5.3.1 unless marked. Render target: keep the live, cached modifier. Game target: bake it (`bake-for-export.md`) or replace it with spring bones (`spring-bones.md`); never export the live modifier.

## Cloth cape, pinned and baked (checked)

```python
import bmesh
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=7, y_segments=11, size=0.5)       # 8 x 12 vertices, 1 x 1 m
me = bpy.data.meshes.new("Cape"); bm.to_mesh(me); bm.free()
for v in me.vertices: v.co = (v.co.x, 0.3, v.co.y + 0.9)                                 # stand it up behind the body
cape = bpy.data.objects.new("Cape", me); sc.collection.objects.link(cape)
cape.vertex_groups.new(name="pin").add([v.index for v in me.vertices if v.co.z > 1.35], 1.0, 'REPLACE')   # top row
cape.parent = body; cape.matrix_parent_inverse = body.matrix_world.inverted()           # pinned row follows the body
body.modifiers.new("Collision", 'COLLISION')                                             # the body must collide
cl = cape.modifiers.new("Cloth", 'CLOTH'); st = cl.settings
st.vertex_group_mass = "pin"; st.quality = 8; st.mass = 0.3; st.air_damping = 1.0
st.tension_stiffness = st.compression_stiffness = 15; st.shear_stiffness = 5; st.bending_stiffness = 0.5
cl.collision_settings.use_collision = True; cl.collision_settings.distance_min = 0.015
pc = cl.point_cache; pc.frame_start, pc.frame_end = 1, 24
with bpy.context.temp_override(scene=sc, active_object=cape, object=cape, point_cache=pc):
    bpy.ops.ptcache.bake(bake=True)                      # FINISHED, pc.is_baked True; free_bake to edit again
```

- UI (labels from memory): Physics tab > Cloth > Shape > Pin Group; Collision on the body (Physics > Collision); Cache > Bake. The cache is protected: Delete Bake before changing settings.
- Result: after the bake, jumping 24 -> 1 -> 24 replays the same vertices (difference 0.000000 m); the cape bottom swung from y 0.30 to 0.50 behind the turning body.
- Unbaked, the cloth only simulates when you step the frames in order from the start frame. A script must loop `frame_set(f)` for every frame, never jump.
- Cloth setting names (checked): `quality, mass, air_damping, tension_stiffness, compression_stiffness, shear_stiffness, bending_stiffness, vertex_group_mass, pin_stiffness, time_scale, use_pressure, use_internal_springs, use_sewing_springs, shrink_min`. Collision: `collision_settings.use_collision, distance_min, use_self_collision`.
- Cloth on a rigged body, shape settings, sewing and cache rules: `cloth-on-characters.md`.
- Body and cape must not start intersecting. Self-collision and fine meshes cost a lot: start at 100 to 300 vertices for a cape.
- For games a cape is better as 3 to 5 bone chains (`spring-bones.md`) or a baked clip; cloth is for hero cutscenes and renders.

## Soft body (checked)

```python
sb = belly.modifiers.new("Softbody", 'SOFT_BODY'); s = sb.settings
s.effector_weights.gravity = 0.0                       # pure jiggle: no sag
s.use_goal = True; s.vertex_group_goal = "goal"        # weight 1.0 = pinned to the animation, low = floppy
s.goal_min = 0.1; s.goal_max = 1.0; s.goal_spring = 0.8; s.goal_friction = 1.0; s.use_edges = True
pc = sb.point_cache; pc.frame_start, pc.frame_end = 1, 30
```

Baking worked with the same `ptcache.bake` call. Other names: `mass, bend, pull, push, damping, use_self_collision`. Traps (measured on a 12 x 8 sphere):

- With default gravity the floppy part fell about 1 m in 30 frames: set `effector_weights.gravity` to 0 or raise the goals.
- A moving object makes the soft vertices lag: a 0.6 m hop gave up to 0.9 m deviation from the rest shape at goal 0.5. Tune goal and friction, or hop less.
- Unbaked and jumped to a later frame, the mesh showed the rest shape (deviation 0 everywhere): step the frames or bake.
- It is slow to tune and does not loop by itself. For a belly or breast, spring bones are the game answer; keep soft body for hero shots, baked to shape keys (`bake-for-export.md`).

## Hair dynamics (names checked, no bake run)

Particle hair: `em.modifiers.new("Hair", 'PARTICLE_SYSTEM')`, `ps.settings.type = 'HAIR'`, `ps.use_hair_dynamics = True`; the solver is a cloth: `ps.cloth.settings.quality`, `ps.cloth.settings.pin_stiffness`. Cache and bake like cloth. Geometry nodes in 5.2 and 5.3 have experimental Hair Dynamics and Cloth Dynamics assets and an XPBD Solver node (`blender-geometry-nodes/references/zones-and-sim.md`). For games hair is cards plus spring bones (`blender-characters/references/hair.md`), not particles.

## Which one

| Need | Render | Game |
|---|---|---|
| Cape, skirt, scarf | Cloth, pinned | bone chains + springs, or a baked clip |
| Belly, breast, cheek | soft body or springs | spring bones |
| Hair | hair particles with dynamics or curves + springs | cards + spring bones |
| Flag, banner in a level | Cloth | small cloth baked to VAT or bones (`bake-for-export.md`) |
| Debris, props | rigid body | rigid body baked to keys (`rigid-body.md`) |

## Learn more

- *Simulate Real-World Physics in Blender (5.2 LTS)*, Kenny Phases, CG Cookie, https://www.cgcookie.com/courses/core-5-2-fundamentals-of-physics, beginner to intermediate, paid (rigid body, soft body, cloth, baking).
- *Fundamentals of Dynamics*, Jonathan Lampel, CG Cookie, https://www.cgcookie.com/courses/fundamentals-of-dynamics, beginner, paid (cloth pinning, sewing springs, hair).
