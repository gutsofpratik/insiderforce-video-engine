---
name: insiderforce-audio-design
description: Produce narration-led mixes for vertical tech explainers, with acoustic word timing, intentional effects, phrase-aware music automation, and measured export QA.
---

# InsiderForce Audio Design

Use the reference channel to study cadence, emphasis, restraint and audiovisual relationships. Its mixed MP4 soundtracks do not reveal original stems, plugins, instruments or exact cue settings. Distinguish manual observations, detector estimates and creative production choices.

## Narration and timing

Finalize the spoken performance before final animation. The archived subtitle-derived reference cadence has a median near 185 WPM (IQR about 173–194); use it as a comparison, not an obligation. Write shorter clauses and perform emphasis before resorting to global time compression. Preserve the user's supplied voice when requested.

`scripts/generate_voiceover.py` provides an optional Edge-TTS workflow. Its provider word boundaries are estimates tied to that generated recording. For existing final narration, run the local acoustic timing helper:

```powershell
.\.venv\Scripts\python.exe .agents/skills/insiderforce-audio-design/scripts/align_narration.py --audio remotion-test-v2/public/audio/skills_voiceover.wav --script-json remotion-test-v2/public/audio/skills_word_timings.json --out remotion-test-v2/public/audio/skills.acoustic.json
```

The optional `faster-whisper` dependency runs locally on CPU; its first invocation downloads the selected model. ASR word boundaries are acoustic estimates, not guaranteed exact forced alignment. The helper retains recognition confidence, source hash, unmatched script tokens and review flags. Never replace unresolved words with character-proportional timestamps and label them aligned. Review mismatches and stressed onsets against the recording. If audio is edited, regenerate timing against the edited file.

## Effects and music

Use the [small recorded sound palette](references/preset-sound-palette.md). Muse defaults to `clean`: captions, emphasized words and preset stages are silent unless the script map explicitly selects a meaningful sound event. Choose a few useful resource moves, focus changes or transitions and leave the rest quiet. The animation and its sound are separate reusable choices.

The active bank has three CC0 physical swish recordings by artisticdude, with source/processing hashes and explicit peak anchors. It replaces the rejected generated ticks, pops, glass chimes and automatic rises. Those experimental banks are retained only where historical fixtures reference them; Muse never loads them and never regenerates them. Do not select sounds by library size or assume a sound is pleasant because it passes meters.

Use supplied/licensed audio when it suits the action. Avoid an automatic music bed; `music_path` is optional and should identify an intentionally chosen track. Do not stack an arrival, settle, word cue and focus sweep on the same event. The clean compiler omits duplicate/crowded accents; an intentional layered cue can explicitly opt into overlap. No per-video effect quota is mandatory.

Anchor each cue explicitly by onset, measured envelope peak or another known sample offset. A blanket −2-frame start is not a measured channel rule: a 420 ms sweep peaks much later in its file than a 30 ms tick. Keep cue sheets editable, with asset, gain, visual event frame and anchor offset. See [sfx-and-music-mix.md](references/sfx-and-music-mix.md).

Measure source stems before setting gains. A Remotion volume multiplier depends on that file's level. Duck music smoothly around actual speech phrases; avoid increasing it automatically at every visual cut. `remotion-test-v2/src/audioTimeline.ts` supplies shared phrase-aware automation and cue anchoring. `scripts/mix_audio.py` can mix those relationships offline and master the summed track.

## Validation

Before a full render, audition an 8–12 second sequence containing narration, typography, a visual action, and one transition. Compare at matched listening level. Check word onsets, effect impact timing, music masking, phrase pauses, and phone playback. ASR confidence and loudness meters cannot replace listening.

Run `scripts/audio_qa.py` on final media and its alignment. Measure integrated LUFS, loudness range and true peak separately. A configurable starting master target is −14 LUFS / −1.5 dBTP; choose a target appropriate to the actual delivery and remeasure the encoded export. Do not equate RMS with LUFS or sample peak with true peak.

The archive's `FULL_AUDIO_FORENSICS.json` and `AUDIO_DEEP_PROFILE.json` contain mixed-signal proxies. Their percentile contrast is not isolated voice/music separation; their transient counts are candidates, not verified clicks or whooshes; their nearest-event offsets do not prove a universal pre-lap. Updated analyzers expose this scope and retain explicitly deprecated aliases for existing consumers.
