# Motion sound effects

Muse’s default `motion` profile scores major animation stages using 37 selected clips from [Wyzowl SFX Kit](https://wyzowl.com/sfx-kit/). The kit’s CC0 license and pinned source revision are in `remotion-test-v2/public/studio-sfx/`. Each cue uses the source’s authored sync point. The compiler rotates variants across nine families: movement, wipe, reverse, contact, impact, pop, trace, resolve and data.

For a distinct story beat, cue the change the viewer sees: motion during the travel, a contact tick when it docks, or an impact when a reveal lands. Add `sound_events` to override or augment automatic cues. Import an optional local library if you want different sounds.

Put your files in `remotion-test-v2/public/user-sfx/`. Create a local `sound-library.json` next to them. Give each sound a unique ID, a family, its filename relative to the manifest, its intended timing point in milliseconds, and the SHA-256 of the file. Keep licensing information with the library. The files and manifest stay local.

```json
{
  "assets": [
    {
      "id": "approved-move",
      "family": "transition",
      "file": "approved-move.wav",
      "peak_anchor_ms": 50,
      "sha256": "<SHA-256 of approved-move.wav>"
    }
  ]
}
```

Set `sound_library_path` to `remotion-test-v2/public/user-sfx/sound-library.json` in the plan. Add an explicit event to the relevant beat, for example:

```json
{"id":"detail-move","anchor_word":18,"offset_frames":8,"asset_id":"approved-move","gain":0.2,"purpose":"Camera reaches the detail"}
```

Use `sound_profile: "clean"` to keep only explicit cues, or `"silent"` to omit all effects. A supplied file with the same asset ID overrides the bundled asset. Add `music_path` when the user supplies background music. The mixer ducks music around narration and masters the combined track.
