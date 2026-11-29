# Map a script to resources, visual changes and sound

Use the [default script structure](default-script-structure.md) to draft a new script. Use this reference to turn the final narration into a shot plan. Acquire actual product logos, app screenshots and published footage before staging, then map clauses onto the resources.

The [full-script review](../../../../analysis/SCRIPT_ARC_REVIEW.json) records an editorial reading of every archived transcript. The supporting `analysis/SCRIPT_STRUCTURE_REPORT.json`, rebuilt with `python scripts/analyze_script_structure.py`, contains six deeper timestamped software case studies and automated role candidates across all 87 transcripts. Caption-derived times are approximate. The 66 software/AI topics and 21 business/psychology topics are broad groups with variation inside each.

## Map meaning before preset names

| Script function | Resource and visual action | Candidate recipes | Sound intention |
|---|---|---|---|
| Identify a product | Genuine logo leads into its actual app screenshot | `brand-pop`, `paper-rise`, `hero-handoff` | One restrained identity/resource arrival |
| State an outcome | Readable result/specimen if available; concise hero thought | `word-punch`, `pill-sweep`, selective `stack-fan` | Emphasize the important result, then allow a hold |
| Expose a problem | Relevant real screenshot crop plus a clear annotation | `focus-push`, `focus-brackets`, `marker-circle` | Focus cue rather than an invented error/success sound |
| Explain a mechanism | Keep the real resource visible; add directional steps or relationships | `connector-flow`, `trace-arrow`, `bullet-stagger` | Follow causal steps with distinct events |
| Develop a list item | Item identity → specific task/problem → capability → consequence | A selected combination, with a different staging decision where useful | Consistent chapter identity, varied event detail |
| Introduce a differentiator | Reuse the current artifact; reveal the new property or role | `hero-handoff`, `focus-push`, `side-reveal` | Mark the new information, not every sentence |
| Compare | Common visual baseline with sourced values or real before/after assets | `stack-fan`, selective `counter-roll`, shared-resource replacement | Comparable arrival and one meaningful contrast |
| Resolve | Result remains readable while a concise takeaway lands | `word-lift`, selective `underline-draw`, often a clean cut/hold | Reduce density and leave the voice clear |

The recipe names come from the motion skill's `references/preset-library.md` and shared catalog. They are authored presets inspired by inspected references, not recovered source-project settings. Underlines, brackets and other annotations are overlays around the actual product pixels. Choose a few fitting recipes; do not automatically cycle every preset.

## Reusable mapping contract

For the **executable native Muse map**, use [Muse's plan contract](../../muse-video-producer/references/plan-contract.md). The schema fragment below describes an editorial intermediate representation; it is not the JSON submitted directly to `start_video_production`. Translate script units into contiguous final-script token ranges, real resource/crop references, semantic anchors and compound preset choices using the executable example returned by Muse's studio tool.

The mapping layer sits between the resource plan/spoken script and the final production manifest. It is independent of a particular brand, video length or list count. This JSON Schema fragment describes its essential fields; project code can add layout-specific properties.

```json
{
  "type": "object",
  "required": ["subject", "resource_plan", "format", "script_units", "beats"],
  "properties": {
    "subject": {"type": "string"},
    "resource_plan": {"type": "string"},
    "format": {"enum": ["listicle", "workflow", "comparison", "authority", "launch", "showcase", "principle"]},
    "script_units": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["id", "text", "function"],
        "properties": {
          "id": {"type": "string"},
          "text": {"type": "string"},
          "function": {"enum": ["promise", "identity", "problem", "authority", "mechanism", "example", "consequence", "differentiator", "setup", "comparison", "recap", "cta"]}
        }
      }
    },
    "beats": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["id", "script_unit_ids", "resource_ids", "visual_action", "events"],
        "properties": {
          "id": {"type": "string"},
          "script_unit_ids": {"type": "array", "items": {"type": "string"}},
          "resource_ids": {"type": "array", "items": {"type": "string"}},
          "visual_action": {"type": "string"},
          "continuity_id": {"type": "string"},
          "events": {"type": "array", "items": {"type": "object", "required": ["id", "preset", "anchor", "purpose"]}}
        }
      }
    }
  }
}
```

Each event's `anchor` identifies a final-narration word/clause and an edge such as onset, end or a deliberate hold offset. Bind to the actual alignment after recording; do not distribute frames by character count. Keep the event ID through motion and sound generation so they share the same semantic event rather than independently guessing a frame.

Use `continuity_id` when the same artifact remains mounted while its scale, crop, position or role changes. Each beat still names the real resource IDs it uses. A pure typography passage can retain the subject context without inventing replacement UI.

## Compilation and review

1. Resolve every resource ID to an inspected, source-attributed asset. Showing an app needs a genuine screenshot; it does not need a new live test. Actual result/performance claims need their own appropriately scoped support.
2. Confirm every spoken clause has a narrative role and every beat adds a visual thought. Flag long introductions that repeat the promise; retain useful authority/context when it earns its place.
3. Record the final narration and resolve event anchors against the whole clause context. Repeated words need a unique occurrence or explicit source token index. Return unresolved/ambiguous anchors for review instead of guessing times.
4. Select frame-addressable presets, crops and continuity poses. Compile the shared event IDs into paired sound cues, choosing measured cue anchors and varied timbres. A sound choice is authored direction, not a statistic inferred from the reference mix.
5. Emit the existing production manifest with actual asset provenance, final narration hash, word timing, beat ranges, motion events and sound cues. Keep caption wording/timing tied to the source alignment; explicit editorial condensation retains source references and review.
6. Review a representative passage, then full playback for comprehension, resource visibility, rhythm and sound. Report automatic suggestions and manually accepted decisions separately. The mapper should help an editor make choices, not conceal uncertain choices behind a confident template.
