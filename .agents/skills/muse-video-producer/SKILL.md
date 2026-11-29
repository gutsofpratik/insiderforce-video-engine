---
name: muse-video-producer
description: Produce sourced-resource tech Shorts with the local OpenMuse agent, using reusable compound Remotion shots, meaning-led script maps and synchronized sound.
---

# Muse video producer

Use for Muse's video jobs. The native OpenMuse adapter reads this skill through `read_video_studio`; its delegated worker has `acquire_video_resources`, `start_video_production`, `video_production_status` and `cancel_video_production`. Local host tools operate in this editing repository, separately from Muse's Linux computer. `MUSE_VIDEO_WORKSPACE` can point the adapter at another installation. It defaults to the sibling `editing skills` directory in this local OpenMuse checkout.

## Write and map the idea

Draft each new script with **Promise → Mechanism → Example → Payoff**. Read the director's [default script structure](../insiderforce-shorts-director/references/default-script-structure.md), based on a reading of all 87 archived transcripts. For a list, repeat the mechanism and example inside each item. Finish the substantive payoff before any requested CTA. Use [script mapping](../insiderforce-shorts-director/references/script-mapping.md) after the narration is final.

Make the opening's benefit concrete. Each clause should add an outcome, mechanism, useful distinction, proof or resolution. Replace generic praise and feature lists with visible actions and consequences. Define a technical term only when it becomes necessary. A list can start immediately; a mechanism explanation can earn an analogy first. A comment/follow gate requires a real deliverable and the user's desired CTA. Never borrow unsupported numbers, exclusivity or creator authority from the reference scripts.

Acquire visuals relevant to the topic before staging it. If the topic is a named product, use official logos and its actual screenshots or footage. For other topics, choose relevant sourced images, documents or other media. `acquire_video_resources` accepts a direct image URL or an official page containing a selected inline SVG; it returns original pixels/paths, dimensions, source URLs and hashes. Existing supplied assets can be registered with the same fields. A screenshot is enough to explain visible UI. Narrow unsupported behavior/performance narration instead of inventing a demo or replacing the UI with a fixture.

Build the plan from the user’s requested topic, source material or script. Ask for the topic if it is missing. When asked for ideas, propose angles within the chosen subject. Preserve a supplied final script unless the user asks for rewrites, and return a script alone when that is the requested deliverable. The studio guide supplies a [plan contract](references/plan-contract.md) and a shot catalog. Author beats around the actual spoken text and use assets relevant to that text. Use `editorial-type` for supported text-led beats without visual assets.

## Stage the resources

The motion library has 19 small presets, 19 [compound source shots](../insiderforce-motion-engine/references/advanced-shots.md), and 12 editorial graphics. Use a whole resource to establish context, enlarge the relevant detail, then give the viewer a readable hold. Use `prompt-stack` to build instructions, `workflow-rail` to connect steps, or `comparison-fold` to distinguish options when the script supports those ideas. Several crops of the same real screenshot are valid resources. Keep cropped UI labels honest.

Stage authored graphics in black, white and neutral gray. Give the important phrase or source the most space. Use a soft neutral shadow where a screenshot lifts off the stage, and reserve inverted blocks for clear emphasis. The real logo, screenshot or recording can retain its source colors. For a two-part hero statement, give an `editorial-type` beat a line break between its setup and payoff, with time for both to land.

Vary the visual across the edit. Alternate a readable real source, a detail of that source, and a text-led beat when the script changes what the viewer needs to see. A sourced object can anchor a real-world analogy. Keep that object on screen across related clauses and let the supporting words change.

Cut at changes of idea, step, or evidence by default. When two clauses refer to the same screenshot or object, try keeping it on screen and changing its crop or scale on the spoken phrase. A plain cut is enough when the viewer can already follow the relationship. Choose a named between-shot transition only when its direction, occlusion, or change in focus helps the viewer understand that relationship. An edit can use zero animated transitions. See the [archive motion review](../insiderforce-motion-engine/references/archive-motion-review.md). Captions stay tied to narration.

The renderer and catalog are in `remotion-test-v2/src/`. The compiler `scripts/muse_pipeline.py` checks actual asset/audio hashes, contiguous script ranges, source bounds, caption emphasis, semantic anchors and recipe requirements. It resolves timing from final provider/acoustic word boundaries, never from character counts. Focus trajectories must stay on the same image. Inspect small screens rather than assuming any perspective tilt improves a shot.

## Produce and review

Submit the authored plan through `start_video_production` with a new operation ID for a new edit. Repeating an operation ID with the same plan returns the existing job; a changed plan requires a new ID. Omit voice fields for optional generated narration, or supply `voice_path` and matching `timing_path` to preserve final narration. Muse's delegated worker schedules receipt checks while the renderer works. A direct-chat job can also be inspected with `video_production_status`.

The job produces `plan.json`, actual `words.json`, `timeline.json`, editable `cues.json`, `master.wav`, `video.mp4`, engineering QA and a revision-bound receipt under `remotion-test-v2/public/muse_jobs/<job-id>/`. Muse serves completed MP4s through owner-scoped signed playback links with byte-range support. Cancellation stops the local job; files are retained for inspection.

Use the default `motion` sound profile. Each compound recipe carries the motion and contact cues to make its stages audible. Add explicit `sound_events` when an important action needs a different asset or an extra cue. Keep a readable hold after a reveal. Use `music_path` for the user’s background track. See the [sound palette and cue contract](../insiderforce-audio-design/references/preset-sound-palette.md).

Inspect the script and phone-size storyboard, then a representative excerpt in motion and with narration. Review full playback, captions, silent clarity, sound balance and the last frame. The worker measures export dimensions, frame count, timing freshness, LUFS and true peak. Those checks do not establish listening quality or reference fidelity. Leave creative/listening review pending until actually performed.
