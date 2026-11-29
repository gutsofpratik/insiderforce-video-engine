---
name: insiderforce-shorts-director
description: Direct vertical AI and technology explainers by acquiring actual product logos and UI resources first, then staging clear stories and motion around them. Use when scripting, storyboarding, or directing an InsiderForce-inspired short.
---

# InsiderForce Shorts Director

Build a clear, useful short around the actual subject the user requested. For an identifiable app or product, acquire its real logo and relevant UI images before designing the motion. A custom animated sample UI, generic diagram, orbit, or test fixture does not replace the requested product. The local archive contains 87 historical Shorts; `analysis/reference_catalog.json` records the dated live inventory separately.

## Choose the right reference

Select two or three references matching the requested topic, visual family, and narrative format. The software/AI explainers and older business/psychology metaphor videos are different cohorts. Do not average their palettes, staging, pacing, or asset shares into quotas. Specify the source URLs and timestamp ranges you are actually using.

Use **Promise → Mechanism → Example → Payoff** for every new script. Read the [default script structure](references/default-script-structure.md) before drafting. The [editorial decisions](references/hooks-and-scripts.md) explain how lists, workflows and comparisons can develop the middle of that same structure. Use [evidence status](references/channel-telemetry-87.md) when consulting historical numbers.

The full-script review covers all 87 archived caption streams. The [editorial decisions](references/hooks-and-scripts.md) include six detailed timestamped cases. Use [script mapping](references/script-mapping.md) to bind the final narration to resources, continuity, motion and sound. For native OpenMuse production, use the [Muse producer](../muse-video-producer/SKILL.md).

## Acquire the subject before designing shots

The user’s brief or supplied script sets the subject. Use reference analysis for structure and pacing. When there is no brief or script, ask what the video should be about.

Search the internet and the actual app resources first: official brand/download pages for the logo; official product/help pages, press kits, or the actual app for relevant screenshots. Existing web screenshots are sufficient for showing what the app looks like.

Make a small source-asset list before the shot list: source page URL, direct asset URL if different, local path/hash, dimensions, depicted app/state/version when known, and the crop/detail each shot will use. Inspect the acquired images at phone scale. Prefer a tight readable crop, official vector or transparent logo, and meaningful app state over a tiny full desktop capture. If the best resource is already a screenshot, animate that screenshot; recording a live session is optional unless the shot needs an actual changing interaction.

Stage motion around these resources: reveal or crop the real app, move its screenshot into a device, track to a relevant detail, connect genuine brand assets, and add typography or an explanatory diagram. Original graphics support the real subject. Do not redraw a substitute logo or invent replacement app UI unless the user explicitly asks for a conceptual/redesigned interface. If a needed asset is unavailable, try another source/capture and identify the remaining gap instead of silently replacing the product with a generic animation.

## Direct the explanation before the animation

1. Define the viewer, one concrete promise, and the first useful payoff. Give the result, example, or surprising contrast early enough to justify continued attention. A short hook followed by a long product introduction still delays value.
2. Use the acquired logo/UI to show and illustrate the product. A screenshot is enough for a visual introduction or an explanation of visible controls; do not impose a live-demo requirement on those shots. Separately verify quantitative or performance claims from current primary sources or an actual workflow, and distinguish an illustrative walkthrough from a recorded result.
3. Write spoken clauses around distinct ideas. Remove generic setup that repeats the hook. In a listicle, get to the first item promptly; explain technical terms when they become necessary. Choose the length and delivery from the material and voice performance, not a mandatory WPM range.
4. Build a beat sheet from the acquired resources: spoken clause, actual source asset/crop, intended understanding, supporting graphic, state change, focal point, layout, duration, and transition purpose. A logo entrance is not automatically a new explanatory beat. Keep enough reading time for the important detail.
5. Review a static storyboard at phone scale before building full motion. Mix useful typographic, object, comparison, document, diagram, and demo beats according to the content. Avoid repeating the same title-plus-card arrangement for every idea.

Select reusable motion/sound recipes for the beat sheet: text arrival, stressed phrase, resource move, pointer contact, drawn annotation and transition. The motion skill's preset catalog and audio skill's variant palette share event identities. Use more detailed sound when it helps the edit feel connected, while keeping narration intelligible and allowing quiet holds.

## Bind the production

Use `production/production.schema.json`, `production/manifests/`, and `scripts/validate_production.py` from the repository root. Draft validation exposes warnings; delivery validation blocks incomplete evidence/review requirements. Keep approved script, final audio, word timing source, beat ranges, asset provenance, visual events, audio cues, and render revision together. Final voice timing informs the edit; it does not replace editorial timing. Correct alignment against actual audio before locking captions or cuts.

Use `real_product_assets` for product videos, with source URLs on real logos, screenshots, and captures. Mark shots showing product UI/logo accordingly in the manifest. Preserve actual screenshots as the visual foundation; a diagram explains a mechanism alongside them. Label screenshot animation and terminal reconstruction truthfully. An `original_visual_study` is appropriate when the requested subject is original motion/design itself; do not silently substitute that study for a product video. Use the UI, motion, and audio companion skills after acquisition and storyboarding.

Render a representative 10-15 second pilot first. Compare it with selected reference passages at matching narrative moments, both as timed frames and uninterrupted playback. Correct hierarchy, staging, timing, and asset quality before scaling the composition.

## Finish with review

Review the complete render once for story and usefulness, once muted for visual clarity, and once for voice/music/SFX balance. Inspect phone-scale readability and platform overlays. Check the opening, each proof/result, transitions, caption alignment, and final frame. Fix material issues and repeat only affected checks.

Use the user's own branding. A comment keyword, book, follow gate, hub diagram, cursor click, or terminal is conditional on the actual content and available deliverable. Never promise a guide that has not been created or imply an automated delivery flow that does not exist. A clean ending may be a completed result, a concise takeaway, a genuine loop, or an appropriate CTA.

Read [production review](references/production-review.md) for concrete acceptance questions. A successful render or valid JSON is a technical check; it does not establish creative quality or reference fidelity.
