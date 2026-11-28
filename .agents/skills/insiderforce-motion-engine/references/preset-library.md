# Reusable motion and optional sound

Use `MotionPresets.tsx` with acquired logos, screenshots and footage. Keep the product pixels intact. `motionPresets.catalog.json` is the shared registry of 19 recipes, reference ranges, default durations and sound families. The settings are authored presets, not recovered original animation parameters. Brackets, circles and several annotation variants are explicitly marked as authored extensions of the reference grammar.

| Preset | Intended use | Sound family |
|---|---|---|
| word-lift | Light narration word arrival | word_tick |
| word-punch | Stressed word emphasis | word_pop |
| brand-pop | Genuine logo entrance | card_land |
| paper-rise | Resource enters the stage | paper_rise |
| side-reveal | Directional artifact entrance | camera_sweep |
| focus-push | Move attention into a resource | focus_tick |
| bullet-stagger | Sequential supporting details | word_tick |
| pill-sweep | Dark phrase emphasis | pill_swipe |
| underline-draw | Drawn stressed-word emphasis | underline_write |
| focus-brackets | Frame a visible UI detail | focus_tick |
| marker-circle | Annotate a visible control | underline_write |
| trace-arrow | Guide attention to a resource | connector_pulse |
| connector-flow | Explain a genuine relationship | connector_pulse |
| hero-handoff | Keep an artifact mounted across layouts | camera_sweep |
| lens-replace | Defocus between thoughts | lens_breath |
| whip-replace | Directional resource replacement | camera_sweep |
| stack-fan | Arrange several real screenshots | stack_shuffle |
| cursor-press | Pointer-contact annotation | pointer_press |
| counter-roll | Emphasize a supplied, sourced value | soft_confirm |

## Use and vary

```tsx
<PresetLayer preset="paper-rise" startFrame={24} intensity={0.7}>
  <Img src={staticFile('real-app-screenshot.png')} />
</PresetLayer>
<PresetAnnotation preset="focus-brackets" startFrame={48}
  width={420} height={180} style={{left: 100, top: 620}} />
```

`PresetLayer` applies frame-addressable entrance state; `samplePreset()` exposes that state for custom compositions. `PresetAnnotation` draws overlays without rebuilding UI. `PresetHandoff` takes from/to poses; `PresetReplace` takes before/after nodes; `PresetStack` takes real media children; `PresetCursor` annotates contact; `PresetCounter` requires an actual value.

For captions, assign `motionPreset: 'word-lift' | 'word-punch'` per `KineticWord`. The existing `highlightSweep` and `underline` flags pair with the corresponding sound cue. Change intensity, timing, placement, sound variant and direction to suit the current idea. Do not apply every preset to every shot.

## Sound is an independent editorial choice

The table records historical candidate pairings, not automatic playback. Muse now uses only explicit sparse sound events from the user’s local effects library; captions remain silent. The old synthesized banks are not loaded by Muse. Both preset galleries are silent so the same motion can receive a different soundtrack in each video.

## One selected audio event, one cue identity

Keep event frame, preset, sound family and purpose together. The sourced Claude example adds `motion_events` and per-word cue identities to its production manifest. `scripts/build_preset_cues.py` selects deterministic timbre variants and measured source anchors. Choose `minimal`, `balanced` or `rich`; these are mix choices, not reference-channel statistics.

The silent gallery (`MotionPresetLibrary`) demonstrates all 19 recipes with actual Claude screenshots. The main Claude video exercises a selected subset in context, retaining the original voice and resources.

## Reference basis and limits

Inspected image strips include 046 f317–338 (artifact/phone movement), f677–688 (defocus reset), f1317–1339 (vertical transport), 062 f0–11 (word/prop arrival) and f399–410 (persistent context through a reset), and 031 f547–569 (directional handoff and numeric reveal). These are visual observations. The sound pairings are our design choices; mixed reference audio does not reveal original stems.

The linked REA project targets application/binary/runtime investigation. Its guidance was inspected; no REA setup was needed for these frame-based recipes and no binary-level recovery is claimed.

Run `check_motion_presets.mjs` for deterministic sampling and rest states, and `sync_examples.py --check` for portable-code consistency. Still inspect the rendered edit for meaning, readability and sound balance.
