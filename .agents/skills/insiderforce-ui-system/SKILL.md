---
name: insiderforce-ui-system
description: Acquire actual product logos, app screenshots and footage, then art-direct vertical explainer frames and supporting graphics around those resources. Use for visual frames and asset preparation for AI or tech Shorts.
---

# InsiderForce UI System

Use the channel as a visual reference while preserving the user's own topic, branding, and claims. The 87-video local archive contains varied layouts; its aggregate percentages are context, not scene budgets to reproduce. Pixel thresholds do not establish whether a frame is a genuine recording, mockup, or screenshot.

## Before building frames

For a named product, acquire its actual visual resources first. Use its official logo asset and a screenshot of the real app, captured directly or sourced from an existing published image/video. Do not draw a substitute Claude logo, rebuild Claude Desktop as a React chat panel, or replace the requested tool with an original test interface. A screenshot is sufficient when the shot is showing the interface; a live interaction is only needed when the shot depends on changing state.

Search official brand/product/help pages, published demos, press assets and useful existing screenshots. Save the source page/direct URL and inspect the downloaded image. Use a relevant crop rather than defaulting to a webpage screenshot or recreating the UI. `scripts/acquire_media.py` at the repository root accepts a resource plan; `production/claude-resources.json` is a concrete sourced-product example.

Create the framing, camera moves, highlights, connectors, typography and transitions around the acquired resources. Original motion graphics remain useful for explanation, but cannot silently replace the identifiable product. Only invent or redesign the app itself when the user explicitly asks for that.

1. Identify what the viewer should understand or believe after each shot. Choose the artifact that proves it: a finished result, actual execution, focused UI action, before/after, diagram, or typographic thought.
2. Acquire the key proof before styling. Product pages show availability; they do not demonstrate output quality. Use official logos for identification, authentic screenshots for evidence, and clearly explanatory graphics for abstract mechanisms.
3. Make the claim readable at phone size. Large headline and result stages can occupy much of the canvas; supporting text and labels have different roles. Do not apply a fixed upper-card/lower-caption grid to every scene.

## Visual direction

- Light neutral studio surfaces, restrained accents, crisp type and selective dimensional shadows are useful defaults. Dark scenes, device UI, or colorful results can be appropriate when the evidence needs them.
- Texture is optional and localized. The current canvas supports clean, dashed-grid and crosshair modes with adjustable spacing, opacity, center and drift. Grid spacing and corner decoration are composition choices, not universal channel constants.
- Vary visual structures intentionally: oversized typography, outcome montage, device presentation, offset proof plus list, focused crop, comparison, and state diagram. Make a new structure serve the next idea.
- Distinguish title, principal thought, supporting narration and UI label. See [palette and typography](references/palette-typography-grid.md) for calibrated starting roles and evidence limits.
- Observe platform overlays and the final publishing crop. Keep critical results and text inside a checked safe area; decorative props may extend beyond it. Verify spacing including shadows, not just element boxes.
- Provide the user's brand explicitly. No reference watermark, crest, false follower condition, or promised ebook should appear by default.

## Assets and tools

Read [component catalog](references/ui-component-catalog.md) when choosing visual grammar. The motion skill provides portable measured typography and semantic components.

Available helpers in `scripts/`: `fetch_brand_icon.py` produces logo tiles/pucks; `capture_web_screenshot.py` captures and optionally crops/framing real pages; `record_footage_clip.py` prepares web/terminal footage. Inspect helper inputs and output provenance. A terminal rendering is not necessarily a literal OS screen recording; verify the executed command and result. Never present a fabricated success or prompt as proof of a different operation.

For captures, crop around the relevant result or action. Avoid tiny full-page documentation where the audience needs to see the finished UI. For animation products, acquire actual preview clips; synthetic motion over a still catalog must not imply genuine product playback. Match assets to the spoken claim and retain source/timestamp/licensing metadata appropriate to the project.

## Quality gate

Check native frames and a phone-sized full-speed render. Confirm meaningful evidence, one clear visual focus, deliberate type hierarchy, readable crops, clean edges, no unintended clipping or double bezels, varied layouts, and truthful branding/CTA. A technically valid render can still fail this gate.
