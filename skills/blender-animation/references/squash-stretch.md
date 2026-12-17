# Squash and stretch with constraints

Numbers measured on Blender 5.3.1 with one bone (length 1) and a target empty. Render target: use these. Game target: constraints never export, so bake the result onto deform bones or use shape keys (`game-export.md`, `blender-rigging/references/shape-keys-drivers.md`); many engines also dislike bone scale.

## Stretch To (pose bone, `STRETCH_TO`)

The bone stretches its local Y axis toward the target.

```python
c = pb.constraints.new('STRETCH_TO'); c.target = ctrl; c.subtarget = "ctrl.tip"
c.rest_length = pb.bone.length          # set it: see the trap below
c.volume = 'VOLUME_XZX'                 # default; others VOLUME_X, VOLUME_Z, NO_VOLUME
c.bulge = 1.0                           # UI label Volume Variation
c.use_bulge_max = True; c.bulge_max = 1.5   # optional clamps: use_bulge_min / bulge_min
```

| Stretch (target distance / rest length) | X and Z scale, `VOLUME_XZX`, `bulge` 1 |
|---|---|
| 4 | 0.5 |
| 2 | 0.707 |
| 1 | 1.0 |
| 0.5 (squash) | 1.414 |
| 0.25 | 2.0 |

- Rule: X = Z = 1 / sqrt(stretch), so the volume holds. `bulge` is an exponent: 2 at stretch 8 gave 0.125 (0.354 squared); below 1 softens the effect. `NO_VOLUME` leaves X and Z at 1. `VOLUME_X` scales only X (1 / stretch) and leaves Z at 1.
- Clamps: `bulge_max` 1.5 held X and Z at 1.225 (the square root of 1.5) at stretch 0.25; `bulge_min` 0.8 held them at 0.894 from stretch 2 up. With the XZ mode each axis is bound by the square root of the limit; with a single-axis mode that axis may reach the full limit (manual).
- Also present: `keep_axis` (`PLANE_X`, `PLANE_Z`, `SWING_Y`, how the roll is kept while the bone turns) and `bulge_smooth` (not measured).
- **Trap:** `rest_length` is 0 until the first evaluation, then takes the distance at that moment. A script that adds the constraint with the target at 0.25 got stretch values 4x too high afterwards. Set `rest_length` explicitly.
- Works in local Y, so it suits bones.

## Maintain Volume (`MAINTAIN_VOLUME`)

`mode`: `STRICT` (exact volume), `UNIFORM` (holds volume under uniform scale only), `SINGLE_AXIS` (only the `free_axis`); `free_axis` `SAMEVOL_X / Y / Z`; `volume` is the rest volume. On a pose-bone scale of (1, 2, 1) with `STRICT`, X and Z came out 0.707 and the product stayed 1. Use it under keyed bone scale (a bouncing ball's control) instead of keying the other two axes by hand. Mode meanings besides `STRICT` are from the manual (4.2), not measured.

## Which one

| Need | Use |
|---|---|
| Stretchy limb or tail that follows a target | Stretch To on the deform bone, target a control |
| Ball or blob squashed by keyed scale | Maintain Volume on the bone or object |
| Game character | shape keys (`blender-rigging`) or baked bone scale if the engine accepts it |

Timing, arcs and the other principles: `character-craft.md`.
