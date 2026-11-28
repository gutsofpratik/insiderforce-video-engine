# Muse script map contract

Begin with the user’s topic or supplied script. The studio guide provides the shot registry and this contract. It supplies no default subject, narration or assets. If the user asks only for a script, stop at that deliverable.

Top-level: `id`, `subject`, `script`, `fps` (30), `assets`, `beats`; optional `brand_asset_id`, `voice_path` plus `timing_path`, `music_path`, `tail_frames`, `sound_library_path`, `sound_profile` (`motion` by default, `clean` for only explicit cues, `silent` to omit effects). Paths are relative to the editing repository. Media must be inside `remotion-test-v2/public`. The existing primary production manifest remains available for stricter claim/evidence review; this Muse map is a render contract, not an automatic external-claim verifier.

An asset has `id`, `path`, `kind`, `width`, `height`, `sha256`, `source_url`, optionally `source_page`. Actual screenshots, recordings, sourced logos/media and captures are supported. Acquire first; do not write a hash for a nonexistent proposed resource.

For a text-led beat, use `preset: "editorial-type"` and `resources: []`. A fully text-led plan uses `assets: []`. If a beat uses a source, set its preset to the appropriate resource shot and add `resources: [{"asset_id":"<actual asset ID>","label":"<optional factual label>"}]`. Provide normalized `crop` coordinates only when the shot needs to isolate part of that source.

Each beat requires `id`, `word_range`, `role` and `understanding`. Optional fields include `preset` (or `auto`), `headline`, `resources`, `accent_word_indices`, `caption_effects`, `motion_anchor_words`, `intensity`, `evidence_mode` and `sound_events`. Base headlines and emphasis on the final script.

Indices are **global script tokens** (Unicode words with internal apostrophes retained). Ranges are `[start,endExclusive]`, contiguous and exhaustive. Choose indices from the final script. The compile step rejects mismatches with actual narration. Never manufacture word timings to make a map validate.

Roles: hook, contrast, mechanism, walkthrough, proof, payoff, bridge, showcase, listicle, reveal, comparison. `preset: "auto"` can choose a fitting resource recipe or use the text-led layout for a beat without resources; explicit direction generally gives better results. There is no fixed number of beats or mandatory sequence.

Crop coordinates are normalized original-source fractions. Use multiple regions of the same screenshot for detail trajectories. `ui-plane-explode` takes the full screenshot first and three real detail crops. A still's `visible_ui_context` does not prove dynamic behavior; `demonstration` requires an actual recording/capture and still needs editorial evidence review.

The compiler returns local shot frames and caption times, source dependencies, shared motion event IDs and pending reviews. `scripts/muse_job.py` mixes narration with any user-selected sound events and renders `MuseMappedShort` with `--props`. Create a new plan for each subject. Keep one artifact across several clauses in a compound shot when continuous movement supports the explanation.

To run outside Muse:

```powershell
.\.venv\Scripts\python.exe scripts/muse_job.py --job-id my-new-edit --plan path/to/my-plan.json
```

Use `--prepare-only` to inspect the exact timeline/cues/master before rendering. Reusing a CLI job directory is a developer operation; native Muse calls enforce operation-ID identity and preserve earlier edits.

The `motion` profile scores significant preset stages and text emphasis. Add explicit `sound_events` with a unique ID, an asset ID or family, a purpose, and an anchor in the beat. It gives explicit cues priority when they fall near an automatic cue. Set `sound: "silent"` on an individual beat to suppress its automatic cues, or `sound_profile: "silent"` for the whole video. Import your own library with `sound_library_path` under `remotion-test-v2/public/user-sfx/` and supply background music separately via `music_path`.
