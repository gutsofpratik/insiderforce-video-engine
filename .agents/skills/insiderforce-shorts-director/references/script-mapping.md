# Map a script to resources, visual changes and sound

Use this reference when turning a topic/script into a reusable shot plan. Acquire actual product logos, app screenshots and published footage first. Then choose the narrative format and map clauses onto those resources. Do not replace the named app with a generic sample UI or an abstract preset demonstration.

The supporting analysis is `analysis/SCRIPT_STRUCTURE_REPORT.json`, rebuilt with `python scripts/analyze_script_structure.py`. It covers complete caption streams for 87 archived videos, with six software transcripts interpreted manually. Automatic role labels are candidates across the whole script; they are not exact semantic ground truth. Caption-derived times are approximate, and neither role counts nor runtime fifths establish a universal five-act formula. The 66 software/AI topics and 21 business/psychology topics are broad groups with variation inside each.

## What the complete reference arcs teach

| Reference | Caption-derived passage | Observed progression | Useful mapping decision |
|---|---|---|---|
| `062_0JZtdAtJiyk` | 0–3.6s, then item arcs through about 47s | Specific outcome → first item immediately → distinct problem/capability/consequence units → short finishing action | A useful listicle can begin its first item quickly and omit a category lecture or installation chapter |
| `003_qGuDcRRJAD4` | First item about 5.4s; five item arcs through about 70.8s | Audience/list promise → browser blind spot → database workflow → security risk → design extraction → current documentation | Reuse list context, not the exact same card animation. Let each item's causal idea choose its visual structure |
| `031_g3Mh8Hws-jo` | Authority about 0–16.1s; source/analogy about 16.1–26.4s | Credible person/project → named source → organizing analogy → specialized roles → broader system → learning → friction reduction | Some topics earn a longer opening through concrete authority and useful context. A universal three-second first-item rule would misread this format |
| `046_AAtagrbBOto` | Creation explanation about 18.4–33.9s; revision about 33.9–44.4s | Creative capability → entry point → describe/create → change the existing result → conceptual resolution | The second half should add a meaningful new verb or capability. Here, revision develops the idea beyond initial creation |
| `048_enFgYQvI1dM` | Concept definition about 14.7–27.8s; later memory/collaboration about 36–57.8s | Paid-tool contrast → alternative → intermediary concept → implementation/comparison → memory → collaboration | Explain unfamiliar machinery before escalating claims. Use acquired product identity/UI with a simple explanatory diagram around it |
| `001_23cUNfHdJcc` | Core mechanism about 16.5–26.2s; differentiation about 53.8–75.5s | Publication outcome → entry action → upload/link mechanism → obstacles removed → use cases → updating/management | Preserve the promised artifact while changing its role. The same screenshot/link can connect setup, result and later management details |

These are interpretations of specific source scripts, not verified claims about the products or explanations of their view counts. The full report retains source caption hashes and token/time ranges for checking the observations. The source creator's ebook/follow endings are separate offers; they are not a required ending for the user's video.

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

## Small sourced-product example

This example binds to the existing Claude resource plan. It illustrates the visible app and does not claim to measure performance or demonstrate a completed interaction. Another product uses the same contract with its own acquired resources.

```json
{
  "subject": "Claude Code desktop",
  "resource_plan": "production/claude-resources.json",
  "format": "launch",
  "script_units": [
    {"id": "identify", "text": "This is Claude Code on desktop.", "function": "identity"},
    {"id": "focus", "text": "Start with the workspace.", "function": "example"}
  ],
  "beats": [
    {
      "id": "actual-app", "script_unit_ids": ["identify"],
      "resource_ids": ["claude-wordmark", "desktop-interface"],
      "visual_action": "Reveal the genuine wordmark, then introduce the acquired app screenshot.",
      "continuity_id": "desktop-artifact",
      "events": [
        {"id": "identity-arrival", "preset": "brand-pop", "anchor": {"unit": "identify", "token": "Claude", "edge": "onset"}, "intensity": 0.7, "sound_family": "card_land", "purpose": "Identify the actual subject"},
        {"id": "app-arrival", "preset": "paper-rise", "anchor": {"unit": "identify", "token": "desktop", "edge": "onset"}, "intensity": 0.6, "sound_family": "paper_rise", "purpose": "Show the real interface"}
      ]
    },
    {
      "id": "workspace-detail", "script_unit_ids": ["focus"],
      "resource_ids": ["desktop-interface"],
      "visual_action": "Keep the screenshot mounted and move into a readable workspace crop.",
      "continuity_id": "desktop-artifact",
      "events": [
        {"id": "workspace-focus", "preset": "focus-push", "anchor": {"unit": "focus", "token": "workspace", "edge": "onset"}, "intensity": 0.5, "sound_family": "focus_tick", "purpose": "Guide attention without rebuilding UI"}
      ]
    }
  ]
}
```

## Compilation and review

1. Resolve every resource ID to an inspected, source-attributed asset. Showing an app needs a genuine screenshot; it does not need a new live test. Actual result/performance claims need their own appropriately scoped support.
2. Confirm every spoken clause has a narrative role and every beat adds a visual thought. Flag long introductions that repeat the promise; retain useful authority/context when it earns its place.
3. Record the final narration and resolve event anchors against the whole clause context. Repeated words need a unique occurrence or explicit source token index. Return unresolved/ambiguous anchors for review instead of guessing times.
4. Select frame-addressable presets, crops and continuity poses. Compile the shared event IDs into paired sound cues, choosing measured cue anchors and varied timbres. A sound choice is authored direction, not a statistic inferred from the reference mix.
5. Emit the existing production manifest with actual asset provenance, final narration hash, word timing, beat ranges, motion events and sound cues. Keep caption wording/timing tied to the source alignment; explicit editorial condensation retains source references and review.
6. Review a representative passage, then full playback for comprehension, resource visibility, rhythm and sound. Report automatic suggestions and manually accepted decisions separately. The mapper should help an editor make choices, not conceal uncertain choices behind a confident template.
