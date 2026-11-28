# Timing, cue sheets and mix validation

Keep final narration and its alignment JSON together. Store its SHA256, model, method, duration and FPS. The local acoustic helper outputs recognized words with milliseconds and frame conversions, confidence and review flags. Script reconciliation reports discrepancies; it does not invent missing word boundaries. Caption edits that change speech require a new performance and alignment.

ASR boundaries, provider boundaries and manually reviewed onsets are different evidence levels. Record review separately. Low confidence, mismatched technical terms, zero/implausible durations, and unexpected gaps require inspection. Do not describe unreviewed automatic methods as sample-exact.

For existing caption components, `remotion-test-v2/src/CaptionTiming.ts` exports `resolveCaptionTiming(captions, transcript, {sceneStartFrame, fps, searchEndFrame, sourceMethod})`. It matches actual source tokens, returns local scene frames and reports unmatched or ambiguous captions. A unique whole-phrase match provides context for repeated words. It never fills missing matches by distributing phrase duration. Its `complete` status means mapping is complete, not that automatic acoustic boundaries have been manually verified.

## Cue sheet

`mix_audio.py` accepts a JSON object with `fps` and `cues`:

```json
{
  "fps": 30,
  "cues": [
    {"asset": "whoosh_wipe.wav", "event_frame": 72, "anchor": "peak", "gain": 0.24},
    {"asset": "click_tactile.wav", "event_frame": 104, "anchor": "onset", "gain": 0.18},
    {"asset": "pop_woody.wav", "event_frame": 126, "anchor_ms": 8, "gain": 0.2}
  ]
}
```

Asset paths resolve relative to the cue sheet. `peak` measures the strongest 10 ms RMS window. `anchor_ms` overrides the named anchor. Placement is `event_time - anchor_time`; cues extending before frame zero are trimmed rather than shifted, preserving impact timing. Review tails near the composition end. Add variations where repeated identical effects are perceptually obvious; don't randomize narrative impact times.

## Speech-aware music

TypeScript and Python helpers merge adjacent acoustic word intervals into phrases. Music moves smoothly from idle gain to speech gain with short anticipation and longer recovery, then fades at composition edges. Defaults are starting multipliers, not measured channel values. Source music must cover the video, or an intentional loop must be prepared. The mixer rejects a shorter bed rather than silently repeat it.

```powershell
.\.venv\Scripts\python.exe .agents/skills/insiderforce-audio-design/scripts/mix_audio.py --voice public/audio/voiceover.wav --music public/audio/music.wav --alignment public/audio/voice.acoustic.json --cues public/audio/cues.json --out public/audio/master.wav --lufs -14 --true-peak -1.5
.\.venv\Scripts\python.exe .agents/skills/insiderforce-audio-design/scripts/audio_qa.py --media out/final.mp4 --alignment public/audio/voice.acoustic.json --out out/audio-qa.json
```

The offline mixer creates an unmastered temporary WAV, measures the full sum, and uses two-pass FFmpeg loudnorm. QA checks the exported file. Normalizing individual stems does not protect the sum from peaks.

## Reference analytics

Mixed-track quiet windows can contain breaths, consonants, effects and music. Frequency bands do not isolate instruments. Band energies with unequal bandwidths do not establish a flat spectrum. Onset autocorrelation estimates pulse; speech, cuts and half/double-tempo ambiguity can bias it. Nearest-transient-to-cut matches can pair unrelated events. Annotate representative cues by listening and viewing before converting a detector result into a production rule.
