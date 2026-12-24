# When two shape keys work alone and fail together

Example: a smile lifts a cheek. A second slider widens it. Together they push a ridge into the eyelid. Keep both controls and the approved expression.

## Find the failing state

Save a working copy. Record the frame, rest or posed state, units, transforms, named defaults, masks, drivers and modifier order. Note differences between the viewport, render and shipping mesh. An approved preset can have several nonzero values.

For each slider write down its range, default, positive direction, moving area, protected area and a measurement. Decide how much drift is visible at the intended size.

| Input | Measure | Watch for drift |
|---|---|---|
| Cheek width | lateral span at a marked height | lid clearance, smile and jaw |
| Sleeve volume | outer arc, depth and low point | cuff, armpit and strap |
| Waist | trunk width and depth at a fixed section | rib and pelvic landmarks |
| Hip breadth | lateral span across the pelvis | rear depth and leg gap |
| Thigh | per-leg width and total span at two levels | hip slope, knee and inner contact |

Compare neutral, approved, each endpoint alone, opposing extremes together and the middle. Turn off ink and compare silhouette, clay under a moving light, colour alone and the final shader. For a shadow that breaks apart while the profile stays clean, see `blender-export/references/morph-shading.md`.

## Pick the repair

Check Relative To, mute and vertex group. Set initial values explicitly. **New Shape from Mix** captures active contributions. For unmasked relative keys sharing Basis, before the modifier stack:

`P = B + Σ wᵢ (Kᵢ − B)`

Work in mesh-local coordinates with matching vertex order. A different relative key changes the subtracted reference; a mask scales the delta per vertex. Evaluate the real dependency graph to judge the result.

- **Same repair everywhere:** add the same local displacement to Basis and every stored shape. Check whether the editing tool already propagated it. Compare the deltas afterward.
- **Different endpoints:** with other controls zero, sculpt targets `L` and `H` at normalized 0 and 1. Set Basis to `L`, the key to `H`, and rebuild unrelated Basis-relative keys as `L + old_delta`. If sculpting over another preset, subtract its unchanged contributions first. Recheck the approved mix.
- **Only the pair fails:** capture the unposed, pre-modifier failing mix `M` with the corrective off. Sculpt a same-order copy to `T`. Store `B + (T − M)` as a new Basis-relative key. Example: the combined peak is 31 mm and the target 27 mm. The correction contributes −4 mm there at full activation. Adding the entire sculpt as another key would count the original mix twice.
- **Only the middle fails:** build the same residual at the failed sample. For normalized `x`, `4*x*(1-x)` has unit weight at 0.5 and vanishes at both ends. For other locations use a local rise and fall peaking at one there. Check quarter points for overshoot.

For the full-high pair, add a driver on the corrective value with two Single Property variables targeting the Key datablock. Use paths such as `key_blocks["Smile"].value`, then `a*b` for 0–1 inputs. For a high/low failure use `a*(1-b)`. Normalize and clamp other ranges first. Narrow the falloff if only the corner fails. Check for unit activation at the sculpted sample and zero where the original is right. Avoid circular dependencies.

For a **pose failure**, compare weights and joint pivot first. Use the Armature modifier's edit cage where supported to edit a fresh relative key while seeing the posed result. Check the actual pre-skin delta at rest, then reapply the pose. For an external posed sculpt, inverse-map the displacement through the local deformation. With linear skinning solve with the weighted linear part per vertex; near-singular joints need a manual fix. Drive from a signed local joint angle or a pose-distance measure. Test both sides of the peak, twist with flexion and both size extremes. Rebuild live driver equations in the engine.

## Measure the transitions

Isolate the part so a nearby hand cannot win a maximum. To slice the evaluated surface at height `h`, take triangle edges including diagonals on nonplanar quads where `a.z <= h < b.z` or the reverse. Interpolate `p = a + (b-a)*(h-a.z)/(b.z-a.z)`. Keep left and right, front and back and peak height separately. For a tilted pose use planes fixed to a stable bone frame. Compare consecutive differences across evenly spaced planes. Equal endpoint widths can hide a dent in between.

Group controls by shared vertices, garment fit and contact. For an increasing width, hold the other settings fixed and compare adjacent stops across each row. Log the worst reversal and its exact input tuple. Add repeatable random interior samples or refine suspicious intervals. Follow with bent, twisted, compressed and released poses.

## Headless inspection

From the checkout, substitute a trusted local file, visible mesh and exact key names:

```text
blender -b --factory-startup --disable-autoexec "mascot.blend" --python-exit-code 1 --python skills/blender-rigging/scripts/sweep.py -- Face Smile "Cheek width" --steps 3
```

The [checker](../scripts/sweep.py) reads the current frame and evaluated **viewport** mesh in Object mode. Use relative keys with Show Only Shape Key off. It varies the selected independent keys across their ranges, leaves the others at their saved settings, restores inputs in memory and never saves. It rejects Key actions, NLA tracks and directly driven inputs. Active drivers on unselected key values can follow the sweep.

- `SWEEP` gives key order and case count. The grid allows 2–9 stops per axis, up to 4,096 grid points plus saved and isolated cases. Start with two keys and two stops on dense models. Coincident shells can produce large overlap lists. Exclude outline geometry on a study copy; inspect clothing and separate objects independently.
- `CASE` reports values, triangle count, minimum quality, severe collapses and non-adjacent overlap pairs. Look up indices in the evaluated loop triangles **for that case**. Check `driven`: for `a*b` expect 0 on either zero axis, 0.25 at half/half and 1 at full/full. The script checks validity, not your intended equation. Disabling automatic scripts can change rig evaluation.
- `SUMMARY` gives flagged case count and largest isolated movement per key at the saved preset in mesh-local units. A corrective may cancel movement there. For zero-response keys the checker also compares position-buffer signatures across matching grid rows and lists keys with no detected change as `inactive`. Numerical noise can count as movement. Flagged cases, inactive keys and errors exit nonzero with the command above.

Quality is twice area divided by longest edge squared. The `1e-6` flag misses many bad shapes, flipped but healthy triangles, shared-vertex crossings, some coplanar contact and unsampled states. Overlap can be intentional. The checker compares ordered polygon connectivity; identical disconnected patches could still swap. Use persistent IDs for generated geometry.

For a rig driven from bone properties, save the source properties on a trusted duplicate, set those instead, tag the rig for update, update the view layer and read the evaluated keys and mesh. Restore sources in `finally`. Inspect the actual surface in motion even after a clean report.
