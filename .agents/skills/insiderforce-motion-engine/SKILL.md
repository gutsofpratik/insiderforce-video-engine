---
name: insiderforce-motion-engine
description: Direct and implement frame-based motion for vertical AI and tech explainers in Remotion, using reference-led object choreography, editorial typography, focused proof footage, and selective transitions. Use for animated explainers and video implementation.
---

# InsiderForce Motion Engine

Build from a directed shot plan, not a repeated card template. The local archive contains 87 reference Shorts; previous frame-change telemetry measures image activity, not original object velocity, easing curves, or spring parameters. Treat the recipes here as editable implementation presets. Do not claim exact recovered physics or that all references share one style.

## Motion decisions

- Begin with the acquired real product resources. Animate the genuine logo and actual app screenshots/footage with reveal, crop, zoom, reposition, mask, connected labels and selective transitions. Keep the UI's pixels intact; build the motion around it.
- Do not substitute an invented app, original orbit showcase, abstract test fixture, or redrawn logo for the product the user requested. A supplied or published screenshot is a valid motion asset and does not need to be rebuilt in JSX or replaced with a live demo.

- Give each shot a purpose: establish the outcome, expose the problem, reveal the mechanism, demonstrate proof, or resolve the result. Match motion to that purpose.
- Establish attractive results early when the claim is visual. A still catalog or documentation scroll does not prove animation or product quality.
- Choose typography as the main visual when a sentence changes the viewer's understanding. Separate large hero type from supporting narration. Do not put a small caption above the same card throughout the film.
- Use the [monochrome reference study](references/monochrome-reference.md) for Muse's authored graphics. Set hero type in black on the light stage, use inverse plates to emphasize a result, and lift actual source material with neutral shadows. Use a two-line setup and payoff where the narration supports a staggered reveal.
- Preserve an artifact between shots when it carries the idea forward. Reposition, crop, or scale it; keep context rails outside a changing content layer when useful.
- Default to a cut or to motion within the same shot. Use an animated handoff when it lets the viewer track a shared object, follow a meaningful direction, or register a change in focus that matters to the claim. Consult the [archive motion review](references/archive-motion-review.md) for observed examples. Micro-drift does not count as new proof or a new shot.
- Time actions against actual narration and verified word/clause timings. Word timing gives an anchor; it does not dictate every graphic entrance.

## Implementation

Reuse 50 shot and animation presets with new resources, timings, crops and intensity. Choose among 112 shot transitions across 14 styles and eight directions or reveal origins. The Muse motion profile scores visible changes with authored sync points. Use `sound_events` for additional editorial direction.

For more advanced coordinated scenes, use the 19 [compound shot recipes](references/advanced-shots.md): camera/source choreography, lifted actual UI regions, masked reveals, detail trajectories, depth stacks, continuity docks and synchronized typography. These complement the 19 small presets below. The native [Muse producer](../muse-video-producer/SKILL.md) selects them through an authored script map and renders without rewriting JSX for each subject.

The 12 editorial graphics and 14 transition designs are implemented in `EditorialMotion.tsx` and `ShotTransitions.tsx`. Use `ShotHandoff` at the beginning of the incoming sequence with that shot's local frame clock, its visuals and the previous shot's last visual frame. Place continuous UI, branding, or live narration captions above the handoff. See the [plan contract](../muse-video-producer/references/plan-contract.md) for format and duration limits.

Use the [reusable preset library](references/preset-library.md) for recurring text, annotation, object and transition effects. It contains 19 named recipes with reference ranges, configurable timing/intensity and paired sound families. Apply a selected subset to the real resources and reuse it with variation; avoid inventing a new one-off animation for every word or repeating one effect everywhere.

The maintained project implementations are `remotion-test-v2/src/Primitives.tsx`, `TextLayout.ts`, and `MotionToolkit.tsx`. Portable copies live in [examples](examples/Primitives.tsx). Run `python .agents/skills/insiderforce-motion-engine/scripts/sync_examples.py --check` before relying on those copies; after changing canonical code, run the script without `--check`. It copies all required local modules and checks byte identity, so the skill cannot quietly describe a different text engine. The legacy `InsiderForcePrimitives.tsx` is an export facade.

- `KineticWordFlow`: font-loaded Canvas measurements, measured word wrap, per-word sizes, emphasis padding, explicit breaks; choose `layout="reflow"` for growing spoken phrases or `layout="reserved"` for stable editorial placement. Use `verticalAnchor="center"` when the growing block should recenter around its anchor.
- `DirectionalMotionBlur`: actual axis-specific SVG Gaussian blur. Use zero at rest; derive strength from the object's displacement only where blur helps convey movement.
- `StudioCanvas`: clean by default; optional localized texture with configurable spacing, opacity, center, and drift. Branding is supplied by the user/project.
- Toolkit: `HeroStatement`, `SharedObject`, `FocusMedia`, `ShowcaseMosaic`, `DeviceFrame`, `ComparisonReveal`, and `StateDiagram`. Read [motion recipes](references/frame-by-frame-easings.md) for APIs and selection criteria.

## Verification

Run `node .agents/skills/insiderforce-motion-engine/scripts/check_text_layout.mjs` for geometry regressions (mixed sizes/pills, wrapping, oversized words, deterministic seeking, phrase growth). This checks layout with injected metrics; it does not replace font-loaded visual inspection.

Compare a short excerpt against matched reference shots at native size and phone size, full-speed and silent. Inspect consecutive frames for wrapping, collisions, persistent context, crop exposure, and transition readability. Render the final encoded clip; a Studio still or typecheck does not establish playback quality. Follow the user's chosen brand and CTA; studying a reference does not authorize impersonating it.
