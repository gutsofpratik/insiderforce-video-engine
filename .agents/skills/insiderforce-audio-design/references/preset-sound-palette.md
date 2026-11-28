# User-supplied effects

The default Muse render has narration only. You can add your own sound design to the exported MP4, or have Muse place effects you select.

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

Effects are optional even when a library is supplied. Every effect requires a selected event. Use `sound_profile: "silent"` to omit all effects from a render. If the plan requests cues without a library, the receipt lists that omission. An optional user-supplied `music_path` is handled separately.
