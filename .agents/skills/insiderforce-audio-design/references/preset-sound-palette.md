# Motion sound effects

Muse’s default `motion` profile scores major animation stages and between-shot movement using 117 selected clips. The CC0 license, pinned source revision, descriptions, WAV hashes and authored sync points are in `remotion-test-v2/public/studio-sfx/`. In Remotion Studio, open `StudioSoundAudition` and enter any `soundId` to hear it and see where the source's sync mark lands. [Wyzowl SFX Kit](https://wyzowl.com/sfx-kit/)

| Visible moment | Families to audition |
|---|---|
| A subject moves into place or the view switches | `movement`, `wipe`, `reverse`, `foley` |
| Something docks, appears or lands | `contact`, `pop`, `impact` |
| The viewer sees an underline, scan or count | `trace`, `digital`, `data` |
| The screen shows text entry | `keyboard` |
| A section builds, confirms or closes | `build`, `resolve`, `tone`, `stinger` |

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
