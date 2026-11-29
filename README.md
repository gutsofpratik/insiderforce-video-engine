# Evidence-led AI explainer production

Five reusable skills, a native OpenMuse adapter and a Remotion engine informed by InsiderForce reference studies. Direct the explanation around a specific promise, relevant evidence, varied staging and reviewed narration timing. The system does not claim to recover the creator's exact fonts, spring physics, soundtrack stems or retention strategy.

The current inventory snapshot has **91 Shorts**, with **87 archived locally**. The [catalog](analysis/reference_catalog.json) distinguishes live and archived coverage. Historical reports remain historical estimates; new analysis labels cut candidates and pixel/audio proxies honestly.

## Current production workflow

1. Start with the user’s topic or supplied script. Draft new scripts with the [default structure](.agents/skills/insiderforce-shorts-director/references/default-script-structure.md), **Promise → Mechanism → Example → Payoff**.
2. Assign suitable evidence to every claim. Documentation proves resource existence; successful behavior needs actual results. Original explanatory graphics do not prove an external product works.
3. Lock narration, generate provider boundaries or align the actual recording, and bind timing to the audio SHA256. Estimated timing stays draft.
4. Bind script, assets, claims, shots, captions, sound anchors, master mix and dependencies in a manifest.
5. Review a short calibration at native and phone size, then review the complete picture and sound. Automated checks cannot certify appeal.

The skills are in [.agents/skills](.agents/skills): Muse producer, director, UI, motion and audio. Detailed references distinguish observations, estimates and implementation defaults.

## Native OpenMuse production

The sibling OpenMuse project now loads [Muse's video skill](.agents/skills/muse-video-producer/SKILL.md) through native agent tools. Both chat and delegated tasks can read the studio, acquire actual product images/logos, submit a script map, inspect its real receipt and cancel work. A delegated job schedules checks while rendering and completes only after export QA; completed videos have owner-scoped signed playback links.

The [OpenMuse adapter patch](integrations/openmuse/video-studio.patch) is based on OpenMuse commit `1ac68f3909f2478ab6280883f1ab5ea65eb5719d`. Run `git apply --check <path-to-patch>` from a clean OpenMuse checkout at that revision, then run `git apply <path-to-patch>`. Set `MUSE_VIDEO_WORKSPACE` to the absolute path of this repository before starting OpenMuse. The patch adds the video adapter and leaves the upstream authentication setup in place.

Write the script and resource map as JSON following [the executable plan contract](.agents/skills/muse-video-producer/references/plan-contract.md). The compiler binds contiguous script word ranges, semantic emphasis and motion anchors to actual final narration. Acquired asset hashes, source bounds, actual audio hashes and renderer dependencies are validated. Each job takes its script and assets from the user’s topic. Text-led topics can use `editorial-type` without visual assets. The writing default is grounded in the [per-video editorial review of 87 scripts](analysis/SCRIPT_ARC_REVIEW.json) and [six timestamped case studies](analysis/SCRIPT_STRUCTURE_REPORT.json).

The library has **50 shot and animation presets** and **112 between-shot transitions**. The transitions combine 14 motion designs with eight directions or reveal origins. Muse discovers these presets and **117 bundled studio sound effects** through `read_video_studio`.

Provide your own plan for a full Muse render. The command below expects the plan you authored for your topic. Use `--prepare-only` to generate props, cues and audio before rendering.

```powershell
.\.venv\Scripts\python.exe scripts/muse_job.py --job-id my-edit --plan path/to/my-plan.json
```

To render an already prepared timeline directly, run this from `remotion-test-v2`:

```powershell
npm run render:muse -- out/my-edit.mp4 --props public/muse_jobs/my-edit/props.json
```

Remotion Studio shows an empty Muse composition until a job supplies its timeline.

## Real resources first

For a named product, acquire its actual logo, app screenshots or published footage before designing shots. For other topics, choose relevant sourced images, documents or footage, or use a text-led beat where words carry the idea. Give each visual a reason to appear in the current script.

## Reusable motion and sound

Reuse 19 basic animations, 19 compound source shots and 12 text-led graphics. Clean cuts are the default, with in-shot motion to keep evidence visible. Choose a named transition when it clarifies the relationship between two shots. See the [archive motion review](.agents/skills/insiderforce-motion-engine/references/archive-motion-review.md) and the [plan contract](.agents/skills/muse-video-producer/references/plan-contract.md). In Remotion Studio, use `TransitionAudition` or `StudioSoundAudition` to preview an individual effect.

The production stage uses monochrome typography and graphics around actual screenshots and footage. See the [reference study](.agents/skills/insiderforce-motion-engine/references/monochrome-reference.md) for the frame timings and how to review the edit.

Muse uses motion sound effects by default. Pass `music_path` for your background track and use the [sound library contract](.agents/skills/insiderforce-audio-design/references/preset-sound-palette.md) for extra cues and optional imported effects.

```powershell
npm run render:presets --prefix remotion-test-v2
npm run render:advanced --prefix remotion-test-v2
npm run render:motion-update --prefix remotion-test-v2
```

The galleries use abstract artwork to preview motion. Use actual topic assets or text-led beats in production.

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
.\.venv\Scripts\python.exe scripts/render_production.py --episode listicle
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

Earlier Krafto compositions remain in Remotion Studio under `Legacy-study-only`. They inherit repaired shared primitives and smooth estimated-phrase music gain, but their old narration timing and product proof need review before reuse. Historical exported MP4s were not overwritten. Eight old footage assets are explicitly unverified/context-only until recaptured. Original studies are optional diagnostics.

Universal 93 BPM, exact spring physics, fixed shot counts, mandatory books/cursors and exact isolated-layer loudness have been removed from current guidance. Retain actual observations and measurements; evaluate visual resemblance and audience response separately.
