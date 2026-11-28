# Muse script map contract

The native guide returns `production/muse/claude-plan.json`, the live shot registry and acquired example assets. Use those JSON fields; create new editorial content. The compiler accepts an authored map rather than guessing a story from the number of sentences.

Top-level: `id`, `subject`, `script`, `fps` (30), `assets`, `beats`; optional `brand_asset_id`, `voice_path` plus `timing_path`, `music_path`, `tail_frames`, `sound_profile` (`clean`, `silent`; default `clean`). Paths are relative to the editing repository. Media must be inside `remotion-test-v2/public`. The existing primary production manifest remains available for stricter claim/evidence review; this Muse map is a render contract, not an automatic external-claim verifier.

An asset has `id`, `path`, `kind`, `width`, `height`, `sha256`, `source_url`, optionally `source_page`. Actual screenshots, recordings, sourced logos/media and captures are supported. Acquire first; do not write a hash for a nonexistent proposed resource.

A beat has:

```json
{
  "id": "inspect-diff",
  "word_range": [12, 19],
  "role": "mechanism",
  "understanding": "The viewer can locate the code changes beside the conversation",
  "preset": "document-to-detail",
  "headline": "Review the changes.",
  "resources": [
    {"asset_id": "desktop-interface", "label": "Actual workspace"},
    {"asset_id": "desktop-interface", "label": "Code changes", "crop": {"x": 0.592, "y": 0.345, "width": 0.325, "height": 0.16}}
  ],
  "accent_word_indices": [12, 17],
  "caption_effects": {"17": "underline"},
  "motion_anchor_words": [15],
  "sound_events": [{"id": "focus-move", "anchor_word": 15, "offset_frames": 7, "asset_id": "swish-short", "gain": 0.20, "purpose": "Camera moves into the actual diff"}],
  "intensity": 0.8,
  "evidence_mode": "visible_ui_context"
}
```

Indices are **global script tokens** (Unicode words with internal apostrophes retained). Ranges are `[start,endExclusive]`, contiguous and exhaustive. This example's indices illustrate the interface; choose indices from the actual new script. The compile step rejects mismatches with actual narration. Never manufacture word timings to make a map validate.

Roles: hook, contrast, mechanism, walkthrough, proof, payoff, bridge, showcase, listicle, reveal, comparison. `preset: "auto"` can choose a fitting available recipe with sufficient resources and avoid unnecessary repetition; explicit direction generally gives better results. There is no fixed number of beats or mandatory sequence.

Crop coordinates are normalized original-source fractions. Use multiple regions of the same screenshot for detail trajectories. `ui-plane-explode` takes the full screenshot first and three real detail crops. A still's `visible_ui_context` does not prove dynamic behavior; `demonstration` requires an actual recording/capture and still needs editorial evidence review.

The compiler returns local shot frames and caption times, source dependencies, shared motion event IDs and pending reviews. `scripts/muse_job.py` selects varied sounds, mixes actual narration and renders `MuseMappedShort` with `--props`. Change the plan, not React source, for the next subject. Keep one artifact across several clauses in a single compound shot when continuous camera movement is the intended explanation.

To run outside Muse:

```powershell
.\.venv\Scripts\python.exe scripts/muse_job.py --job-id my-new-edit --plan production/muse/my-plan.json
```

Use `--prepare-only` to inspect the exact timeline/cues/master before rendering. Reusing a CLI job directory is a developer operation; native Muse calls enforce operation-ID identity and preserve earlier edits.


Sound is independent of motion. Omit `sound_events` for quiet beats. Each selected event has a unique `id`, actual `asset_id` from Muse's small sound palette, `purpose`, and `anchor_word` plus optional `offset_frames`, or just a local `offset_frames`. Indices are global real narration tokens. No sound is inferred from caption accents, animation stages, preset names or every semantic anchor. `clean` omits crowded/duplicate cues within roughly 0.4 seconds unless intentional `allow_overlap: true` is supplied. `silent` emits no effects. Former dense profiles are retired in Muse and migrate to clean explicit events. An optional supplied music track remains separate.
