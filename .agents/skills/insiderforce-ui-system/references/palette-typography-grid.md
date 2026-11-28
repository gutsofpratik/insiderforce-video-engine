# Palette, typography, and framing

## Evidence and presets

The reference archive supports broad observations: neutral backgrounds, large mixed-weight type, authentic artifacts, soft dimensional shadows, and optional localized grids. Earlier exact color/font/geometry tables were implementation guesses combined with threshold-derived telemetry. Treat all values below as editable presets, not exact original design tokens or compulsory shares.

Native-frame observations from this audit: reference 046 f30 has dark glyph heights about 191px for “Claude” and 249px for “Code”; reference 062 f60 has about 167px for “Skills”. These are measured ink bounding heights, not identified font sizes. They demonstrate why a universal 64–76px hero prescription was inadequate. Confirm font identity visually; Inter is the project's available implementation family, not a verified identification of every source font.

## Type roles at 1080×1920

| Role | Starting font-size range | Decision |
|---|---:|---|
| Oversized one/two-word title | 140–280px | Fill the visual stage; check measured width and silhouette |
| Principal thought | 80–140px | Main explanation on an open canvas |
| Supporting narration | 54–80px | Accompanies a meaningful artifact |
| Benefit list | 44–64px | Limited concise points with clear stagger |
| Small UI/context label | 26–40px | Secondary context; avoid treating as the main message |

Explicitly load the weights/styles used. Current components measure loaded Inter normal/italic 400–800. Per-word sizes and both emphasis-pill types are included in width calculation. Prefer writing a shorter thought or another shot to shrinking a dense paragraph. Use regular/italic/bold hierarchy selectively; every important word does not need a black pill.

## Palette and surfaces

Useful starting colors: canvas `#F2F2F2` or `#F6F6F6`, ink `#141416`, supporting gray `#66666E`, white frames, dark UI from its genuine capture. Use actual brand accents sparingly; preserve colors that carry information in the result.

A white bezel, moderate radius and directional soft shadow can unify artifacts. Frame thickness and radius depend on content scale. Do not double-wrap a capture with a baked bezel/shadow. Compare the final object silhouette with the reference, not only hex values.

## Composition and texture

Do not reserve a permanent first 480px as empty space or force every caption into a lower strip. Reference openings often use oversize centered titles and edge props; proof shots use asymmetric lists, devices, diagrams, and larger media regions.

The project's `StudioCanvas` is clean by default. Optional `gridType`, `gridSpacing`, `gridOpacity`, `gridCenter`, and `gridDrift` allow a localized texture; start around 120px spacing and adjust to the chosen reference shot. Drift is optional, not a substitute for content change.

Inspect with the intended platform overlay. A working starting inset for critical content is approximately 80–100px horizontally, with conservative top/bottom exclusions based on the actual destination. Decorative shapes can crop beyond it. Include shadows and motion overshoot in overlap checks.
