# Small recorded palette, sparse placement

Muse's active bank is `remotion-test-v2/public/sourced-sfx/sound-library.json`: three selected physical swish recordings by artisticdude from [Swishes Sound Pack](https://opengameart.org/content/swishes-sound-pack), released under CC0. Source entry/archive hashes, author, source URL, license and processing are preserved beside the files. They are recordings of real objects passing a microphone, not newly synthesized ticks or chimes.

| Asset | Intended action |
|---|---|
| swish-light | One significant resource arrival |
| swish-short | A short crop/focus move |
| swish-low | A larger screenshot separation or transport |

The descriptive names are selection guidance; listen in context before approving timbre. Processing removes rumble, limits the high end, fades edges and sets source peak to -10 dBFS. Start with gains around 0.18–0.24 under narration. Source level, narration and final normalization determine the actual audible balance.

The default `clean` compiler creates **no sound from caption words, accents, underlines, pills or preset stages**. It takes an explicit sound map. A single deliberate sweep may accompany a whole compound shot. Small movements and reading holds can stay silent. The corrected 13.8-second Claude example has four selected cues, replacing 48 automatic ones; that count is an edit decision, not a quota for other films. No synthetic music bed is added.

```json
{"id":"detail-move","anchor_word":18,"offset_frames":8,"asset_id":"swish-short","gain":0.20,"purpose":"The source crop moves into the relevant detail"}
```

An event ID follows the selected visual action into the cue sheet. Peaks use the actual source envelope; duplicate/crowded accents are omitted unless intentional overlap is explicitly requested. `silent` emits no effects. Supplied/licensed audio can replace these files through the same metadata interface. Keep its real license, source hash and anchor.

Reacquire the small bank only when needed with `python scripts/acquire_curated_sfx.py`.

The 34 basic and 28 layered synthesized variants belong to retired experiments and historical fixtures. Muse does not load or regenerate them. Their generation scripts are archived outside active skills. Motion catalogs are silent and reusable independently of the soundtrack.

Validate word timing freshness, final LUFS/true peak and source integrity. These are engineering checks. Never claim a listening review or that the user likes a sound from meters alone.
