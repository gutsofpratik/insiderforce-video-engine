---
name: muse-video-producer
description: Produce sourced-resource tech Shorts with the local OpenMuse agent, using reusable compound Remotion shots, meaning-led script maps and synchronized sound.
---

# Muse video producer

Use for Muse's video jobs. The native OpenMuse adapter reads this skill through `read_video_studio`; its delegated worker has `acquire_video_resources`, `start_video_production`, `video_production_status` and `cancel_video_production`. Local host tools operate in this editing repository, separately from Muse's Linux computer. `MUSE_VIDEO_WORKSPACE` can point the adapter at another installation. It defaults to the sibling `editing skills` directory in this local OpenMuse checkout.

## Write and map the idea

Read the director's [script mapping](../insiderforce-shorts-director/references/script-mapping.md) when writing. Select references with a matching narrative purpose. The report covers 87 complete caption streams, with six manually interpreted software arcs; automated role labels are candidates. Do not use view counts to claim that a writing pattern causes virality.

Make the opening's benefit concrete. Each clause should add an outcome, mechanism, useful distinction, proof or resolution. Replace generic praise and feature lists with visible actions and consequences. Define a technical term only when it becomes necessary. A list can start immediately; a mechanism explanation can earn an analogy first. A comment/follow gate requires a real deliverable and the user's desired CTA. Never borrow unsupported numbers, exclusivity or creator authority from the reference scripts.

Acquire the subject before staging it. Use official logos and actual app screenshots/footage. `acquire_video_resources` accepts a direct image URL or an official page containing a selected inline SVG; it returns original pixels/paths, dimensions, source URLs and hashes. Existing supplied assets can be registered with the same fields. A screenshot is enough to explain visible UI. Narrow unsupported behavior/performance narration instead of inventing a demo or replacing the UI with a fixture.

The example returned by `read_video_studio` is a working **data contract**, not a script to repeat for every subject. Author a new script and map its zero-based token ranges. Read [the Muse plan contract](references/plan-contract.md) for the concrete interface. Every beat needs its intended viewer understanding, actual resources/crops, role, shot recipe, optional headline, emphasis and semantic motion anchors. Select captions and sounds from meaning; there is no built-in Claude keyword list.

## Stage the resources

The motion library has 19 small presets and 13 [compound shots](../insiderforce-motion-engine/references/advanced-shots.md). Compound shots coordinate perspective, masks, source crops, typography, detail movement and settling. They are authored extensions of studied reference grammar, not recovered project files. Pick recipes by what the sentence needs. Use an attractive whole resource to establish context, enlarge the relevant detail, then give the viewer a readable hold. Several crops of the same real screenshot are valid resources. Keep cropped UI labels honest.

The renderer and catalog are in `remotion-test-v2/src/`. The compiler `scripts/muse_pipeline.py` checks actual asset/audio hashes, contiguous script ranges, source bounds, caption emphasis, semantic anchors and recipe requirements. It resolves timing from final provider/acoustic word boundaries, never from character counts. Focus trajectories must stay on the same image. Inspect small screens rather than assuming any perspective tilt improves a shot.

## Produce and review

Submit the authored plan through `start_video_production` with a new operation ID for a new edit. Repeating an operation ID with the same plan returns the existing job; a changed plan requires a new ID. Omit voice fields for optional generated narration, or supply `voice_path` and matching `timing_path` to preserve final narration. Muse's delegated worker schedules receipt checks while the renderer works. A direct-chat job can also be inspected with `video_production_status`.

The job produces `plan.json`, actual `words.json`, `timeline.json`, editable `cues.json`, `master.wav`, `video.mp4`, engineering QA and a revision-bound receipt under `remotion-test-v2/public/muse_jobs/<job-id>/`. Muse serves completed MP4s through owner-scoped signed playback links with byte-range support. Cancellation stops the local job; files are retained for inspection.

Use the [three recorded swishes](../insiderforce-audio-design/references/preset-sound-palette.md) or silence. `sound_profile` defaults to `clean`; `silent` mutes effects. Caption animation and emphasis never automatically make sound. Add a few explicit `sound_events` to important visual moves in the authored map, choosing an asset ID, meaningful purpose, moderate gain and a real word/frame anchor. Leave holds and small text changes quiet. Music is optional and intentionally supplied; no synthetic bed is added by default. Muse does not load the retired 62-variant experimental banks. The preset galleries are silent motion catalogs, not prescribed soundtracks.

Inspect the script and phone-size storyboard, then a representative excerpt in motion and with narration. Review full playback, captions, silent clarity, sound balance and the last frame. The worker measures export dimensions, frame count, timing freshness, LUFS and true peak. Those checks do not establish listening quality or reference fidelity. Leave creative/listening review pending until actually performed.
