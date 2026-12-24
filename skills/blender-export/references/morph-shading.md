# Shading a morph in Blender and after GLB export

Use `blender-rigging/references/mixed-keys.md` to isolate the failing mix. The steps below are a diagnostic workflow. Check each importer with your actual shader.

## Isolate the defect

Lock camera, pose, colour management and exposure. Compare an opaque silhouette, a diffuse material with a moving broad light, unlit albedo, the final bands with ink disabled, then the full result. Toggle cast shadows independently. If the split vanishes, inspect self-shadowing, bias and shadow resolution before editing normals. Scrub continuously. A clean static frame can hide a one-frame pop.

| First place it breaks | Try first |
|---|---|
| Silhouette | inspect profile, ring spacing and modifier order |
| Clay | check curvature, duplicate faces, winding, custom normals and actual triangulation |
| Albedo | check stretch, mip bleed, painted contact and UV seams |
| Band only | visualize the light dot product, normal space and threshold |
| Ink only | inspect shell offset at folds, masking, depth and culling |
| Import only | compare mesh resolution, weights, morph normals, tangents and shader inputs |

For painted skin, block large changes in hue and value on a separate layer. Keep roughness and normal maps Non-Color, albedo in its intended colour space. Check highlight width with the same light on skin, hair and cloth. For a soft stylized material try limited subsurface scattering at the model's real scale; check ears and fingers against the torso under backlight. Excess scatter erases the planes. A controlled rim or warmer shadow may carry the same idea in a limited palette.

## Cel bands

For a simple test, compute `d = dot(normalize(N), normalize(L))` with both vectors in the same space and `L` pointing toward the light. Map `d` through a threshold or a short ramp. Compare a fixed view-space light with a world light while rotating the character. In a Godot spatial fragment shader the ordinary interpolated `NORMAL` is in view space by default. Keep painted values and lighting in a consistent linear workflow. Compare display transforms with neutral swatches before retinting skin.

If a broad cheek, chest or thigh breaks into small moving islands, compare geometry normals against a smoothed field. In Blender Geometry Nodes after deformation, feed **Normal → Blur Attribute** (Vector) **→ Normalize → Store Named Attribute** (Vector, Point, e.g. `cel_normal`), passing the geometry through Store. Blend original and blurred directions with a soft mask before normalization. Start with one iteration. Protect rims, hard edges, neighboring folds and material borders; point data merges corner distinctions. Use separate islands or corner-aware processing where a sharp split matters.

In the material, read the named vector as geometry data, transform the object-space normal to the chosen light space with Vector Transform in **Normal** mode, and normalize again. Visualize it as `0.5*N + 0.5` to check flips. Compare before and after subdivision. For flicker along a clean edge, try a short smooth transition across roughly a pixel using screen derivatives in the engine shader. For a backface outline shell, mask tight inner folds or vary width with distance. Check it at the smallest size and in motion.

## GLB with independent morphs

1. Save a manifest of mesh and key names, ranges, approved values, driver equations, parents, rest transforms, expected units, influence limit and materials. Include deforming helpers and check that every required bone survives filtering. A control rig, constraint, Blender material graph or named normal attribute has no automatic runtime equivalent.
2. On the export copy choose the intended resolution. Start with **Shape Keys**, **Normals**, **Shape Key Normals** and skinning enabled, **Apply Modifiers** off to preserve the keys. Verify target count in the file. The viewport subdivision and procedural shading may be absent. If the resolution must change, evaluate the same deterministic, topology-stable stack for Basis and every isolated target in rest space without armature deformation, rebuild matching shapes and transfer weights and UVs. Verify vertex correspondence and mixed states. Nonlinear modifiers can need extra residuals.
3. Keep the export base and default weights distinct. glTF morphs add weighted deltas before skinning. Inspect default node/mesh weights and animation tracks. Bake known animations where suitable. For arbitrary slider changes rebuild live dependencies on the receiving side. Check missing or renamed controls and reset from the saved preset, including corrective values.
4. A custom shader attribute is separate from glTF `NORMAL`. For bespoke morph shading export base directions and **target minus base** normal deltas in the same coordinate basis for each exported vertex. Renormalize after blending and normal transformation. Preserve corner identity through UV, hard-normal, material and tangent splits. Carry an explicit source-corner map per primitive or export through a path preserving those splits. A position lookup can merge two lips of a fold or a hard seam. Stop on ambiguous matches.
5. Compare a neutral key, each relevant endpoint, the approved mix and an awkward midpoint under a rotating light. Blurring and normalizing after deformation can be nonlinear. For a custom combined target at weight one, use the normal residual `desired − (base + Σ other_weight * other_delta)` **before** normalization in the same pre-skin space, or reconstruct at runtime. Computing the isolated corrective's normal against Basis alone ignores the other active targets. Spreading a residual over unrelated targets can damage every other combination. Confirm the importer actually uses morph normals.
6. Reimport into a clean scene **and** the target runtime. Check facing, units, rest matrices, bind pose, animated bends, influence truncation, mesh surfaces, UV seams, shape names and visible vertex response. Compare the same camera and light with outlines off then on. Test culling bounds at extreme motion. Keep source, export and proof identifiable, including any features left Blender-only.
