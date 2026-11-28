# Evidence-led AI explainer production

Five reusable skills, a native OpenMuse adapter and a Remotion engine informed by InsiderForce reference studies. Direct the explanation around a specific promise, relevant evidence, varied staging and reviewed narration timing. The system does not claim to recover the creator's exact fonts, spring physics, soundtrack stems or retention strategy.

The current inventory snapshot has **91 Shorts**, with **87 archived locally**. The [catalog](analysis/reference_catalog.json) distinguishes live and archived coverage. Historical reports remain historical estimates; new analysis labels cut candidates and pixel/audio proxies honestly.

## Current production workflow

1. Choose listicle, workflow, comparison, showcase or launch from the topic and available evidence. Define audience, promise and first useful payoff.
2. Assign suitable evidence to every claim. Documentation proves resource existence; successful behavior needs actual results. Original explanatory graphics do not prove an external product works.
3. Lock narration, generate provider boundaries or align the actual recording, and bind timing to the audio SHA256. Estimated timing stays draft.
4. Bind script, assets, claims, shots, captions, sound anchors, master mix and dependencies in a manifest.
5. Review a short calibration at native and phone size, then review the complete picture and sound. Automated checks cannot certify appeal.

The skills are in [.agents/skills](.agents/skills): Muse producer, director, UI, motion and audio. Detailed references distinguish observations, estimates and implementation defaults.

## Native OpenMuse production

The sibling OpenMuse project now loads [Muse's video skill](.agents/skills/muse-video-producer/SKILL.md) through native agent tools. Both chat and delegated tasks can read the studio, acquire actual product images/logos, submit a script map, inspect its real receipt and cancel work. A delegated job schedules checks while rendering and completes only after export QA; completed videos have owner-scoped signed playback links.

The [OpenMuse adapter patch](integrations/openmuse/video-studio.patch) is based on OpenMuse commit `1ac68f3909f2478ab6280883f1ab5ea65eb5719d`. Run `git apply --check <path-to-patch>` from a clean OpenMuse checkout at that revision, then run `git apply <path-to-patch>`. Set `MUSE_VIDEO_WORKSPACE` to the absolute path of this repository before starting OpenMuse. The patch adds the video adapter and leaves the upstream authentication setup in place.

Write the script and resource map as JSON following [the executable plan contract](.agents/skills/muse-video-producer/references/plan-contract.md). The compiler binds contiguous script word ranges, semantic emphasis and motion anchors to actual final narration. Acquired asset hashes, source bounds, actual audio hashes and renderer dependencies are validated. The example [Claude map](production/muse/claude-plan.json) can be adapted to another subject without editing JSX. Script guidance is supported by [87 complete caption streams and six manually interpreted software arcs](analysis/SCRIPT_STRUCTURE_REPORT.json), with [whole-arc editorial decisions](.agents/skills/insiderforce-shorts-director/references/script-mapping.md).

The expanded library has **32 motion recipes**: 19 small presets plus **13 compound shots**, including perspective source staging, real UI region separation, crop relays, masked reveals, continuity docks and depth stacks. The active sound bank is now **three sourced CC0 recordings**. Captions and preset stages are silent by default; explicit selected moves can use a quiet swish. The rejected 62-variant synthesized experiments are excluded from Muse.

`npm run build --prefix remotion-test-v2` now renders the Muse example by default. `render:sourced` preserves the previous approved sourced-resource baseline. The reusable default Muse example keeps its small media fixture under `public/muse-demo`; live job folders stay outside version control.

```powershell
# Full local job, also callable by Muse's native adapter:
.\.venv\Scripts\python.exe scripts/muse_job.py --job-id my-edit --plan production/muse/claude-plan.json
# The --prepare-only flag writes the timeline, editable cues and master before rendering.
npm run render:advanced --prefix remotion-test-v2
```

The native validation render is copied to `remotion-test-v2/out/muse_claude_premium.mp4`; its receipt is `muse_claude_premium.qa.json`. The silent 39-second `advanced_motion_library.mp4` demonstrates all 13 compound recipes using real Claude pixels. These are reviewable previews, with creative/listening reviews explicitly pending. Muse integration/configuration details live in the OpenMuse project's `docs/video-production.md`.

## Real resources first

For a product video, acquire its actual logo, app screenshots or published footage before designing shots. Animate those resources with crops, zooms, masks, typography and transitions. Do not recreate the product UI or substitute a generic test interface. Published screenshots are sufficient for showing an app; live capture is optional unless the explanation depends on an interaction.

The retained sourced-resource baseline is **ClaudeDesktopSourced**: the official Claude wordmark and screenshot frames from Claude’s official desktop demo, with custom motion around the original pixels. Source URLs, timestamps and hashes are in `remotion-test-v2/public/sourced_claude/assets.json`.

```powershell
.\.venv\Scripts\python.exe scripts/acquire_media.py --plan production/claude-resources.json
.\.venv\Scripts\python.exe scripts/build_claude_sample.py
npm run render:sourced --prefix remotion-test-v2
# Or render and verify the actual MP4:
.\.venv\Scripts\python.exe scripts/render_production.py
```

## Reusable motion and optional sound

All **32 animation recipes** remain reusable: choose real resources, crops, timing and intensity through the Muse script map. The two silent galleries show 19 small presets and 13 compound shots. They do not force a soundtrack onto the next edit.

Muse now uses a small [recorded sound palette](.agents/skills/insiderforce-audio-design/references/preset-sound-palette.md), `clean` or `silent` profiles and explicit `sound_events`. The current example replaces 48 automatic cues with four selected resource/focus sweeps. It has no word ticks, musical chimes or synthetic background bed. The voice and animation are preserved.

```powershell
npm run build --prefix remotion-test-v2
npm run render:presets --prefix remotion-test-v2
npm run render:advanced --prefix remotion-test-v2
```

The previous 11-second Claude baseline and older examples are retained for reference. Their old sound-bank files remain only where those fixtures depend on them. The rejected generation helpers and redundant audition builders are retired outside active skills; they are never loaded by Muse. Do not use their variant counts as a quality target.

## Optional original-engine diagnostics

The following studies exercise layout/audio components only. They are kept in the **Original-engine-tests** folder and are not the product-video template or default build.

| Composition | Duration | Checks |
|---|---:|---|
| ProofFirst-listicle | 31.23s | Result-first opening, varied original animations, hierarchy, object continuity and contact sound |
| ProofFirst-comparison | 21.50s | Same wording, different hierarchy; comparison reveal and purposeful holds |
| ProofFirst-workflow | 25.27s | Actual browser click, computed layout change and readable evidence |

These are original production studies, not advertisements or proof of third-party AI capabilities. [episodes.json](production/episodes.json) builds [manifests](production/manifests) and identical renderer payloads. Capture/narration assets are in `remotion-test-v2/public/production`; rendered MP4s are in `remotion-test-v2/out` (ignored by Git).

From the repository root in PowerShell:

```powershell
node scripts/capture_layout_fixture.cjs
.\.venv\Scripts\python.exe scripts/build_production_examples.py
.\.venv\Scripts\python.exe scripts/mix_production_examples.py
.\.venv\Scripts\python.exe scripts/validate_production.py production/manifests/listicle.json
npm run typecheck --prefix remotion-test-v2
npm run render:original-study --prefix remotion-test-v2
npm run render:comparison --prefix remotion-test-v2
npm run render:workflow --prefix remotion-test-v2
```

For a hash-bound render plus actual MP4 frame/FPS/duration and audio QA, run:

```powershell
.\.venv\Scripts\python.exe scripts/render_production.py
```

Cached narration is reused only if its actual provenance, audio hash and script agree. Use `--regenerate-voice` to intentionally synthesize a new recording.

Use validator `--profile delivery` for release checks. Passed reviews require reviewer, evidence notes and a current production revision hash. Missing listening/phone reviews remain explicit blockers. Draft validation permits unfinished reviews but rejects invalid evidence, stale files, broken timelines and caption drift. See [schema](production/production.schema.json) and [validator](scripts/validate_production.py).

## Reusable implementation

- `Primitives.tsx` + `TextLayout.ts`: loaded fonts, actual measured word widths, wrapping, pill geometry, reserved/reflow modes, explicit branding and axis-specific SVG blur.
- `MotionToolkit.tsx`: hero typography, object continuity, focus crops, showcases, devices, comparisons and state diagrams.
- `audioTimeline.ts` + `CaptionTiming.ts`: smooth phrase gain, explicit cue anchors and lexical mapping to known word boundaries. Ambiguous/missing matches are reported instead of guessed.
- Audio scripts: provider narration, optional acoustic alignment, procedural assets/provenance, stem mixing and measured export QA.
- Capture helper: actual browser capture, animated screenshots and terminal reconstructions are separate modes. Reconstructed terminals are never represented as real recordings.

Canonical portable motion examples are synchronized from the working code:

```powershell
.\.venv\Scripts\python.exe .agents/skills/insiderforce-motion-engine/scripts/sync_examples.py --check
node .agents/skills/insiderforce-motion-engine/scripts/check_text_layout.mjs
.\.venv\Scripts\python.exe -m unittest discover -s scripts -p 'test_*.py'
.\.venv\Scripts\python.exe .agents/skills/insiderforce-audio-design/scripts/test_audio_pipeline.py
```

Run `audio_qa.py --help` and `mix_audio.py --help` in the audio skill scripts directory for soundtrack checks. `align_narration.py` requires its optional `requirements-alignment.txt` packages/model; actual model execution is not yet verified on this machine because external downloads stalled. New provider-boundary narration does not require that dependency.

## Archived experiments

Earlier Krafto, Top3 and MCP compositions remain in Remotion Studio under `Legacy-study-only`. They inherit repaired shared primitives and smooth estimated-phrase music gain, but their old narration timing and product proof need review before reuse. Historical exported MP4s were not overwritten. Eight old footage assets are explicitly unverified/context-only until recaptured. Builds now default to the corrected Muse example. Original studies are optional diagnostics.

Universal 93 BPM, exact spring physics, fixed shot counts, mandatory books/cursors and exact isolated-layer loudness have been removed from current guidance. Retain actual observations and measurements; evaluate visual resemblance and audience response separately.
