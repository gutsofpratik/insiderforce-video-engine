# Historical reference evidence and its limits

The archive contains 87 Shorts downloaded in November 2026. Source upload metadata spans November 2025 to November 2026. The dated live inventory is maintained separately in `analysis/reference_catalog.json`; do not call 87 the current channel total.

## Evidence classes

| Source | What it supports | What it cannot establish |
|---|---|---|
| `data/channel/index.json` and per-video `.info.json` | Historical IDs, URLs, titles, download metadata, snapshot counts | Current inventory, current views, audience retention |
| Media probe and decoded frame counts | Resolution, codec, frame rate, duration | Perceptual smoothness or creative quality |
| `telemetry.json`, `QUANTITATIVE_METRICS.json` | Heuristic pixel/audio activity and candidate boundaries | Exact editorial shots, object velocity, spring constants, semantic SFX identity |
| `full_scan/full_scan.json`, `FULL_TIMELINE_STATS.json` | Brightness, saturation, dark-region proxies sampled about every 0.5 seconds | Reliable percentage of typography, footage, screenshots, or logos |
| `breakdown.json`, `deep_audit.json`, `DEEP_AUDIT_87_SUMMARY.json` | Historical human/model descriptions and whole-video estimates | Frame-labeled ground truth or precision implied by decimal aggregation |
| Auto captions and regex phrase counts | Searchable draft transcripts and phrase occurrence | Exact word alignment, causal hook performance, confirmed product claims |
| Explicit timestamp ledger with inspected source frame | The appearance at that source moment | Uninspected intervals, measured physical animation curves, audio observations |

Historical figures such as a roughly 88-second duration median describe that corpus, not a target length. Its older metaphor-led business content and newer software/AI explainers should be analyzed separately. Select a smaller coherent cohort matching the requested output.

## Known measurement limitations

The original shot detector disallowed intervals shorter than 1.4 seconds and inserted boundaries after 4.5 seconds of low activity. Its reported shot medians/IQRs are affected by those rules. Revised analysis exports unreviewed candidates and detector configuration; editorial boundaries require human confirmation.

The original typography proxy counted frames with mostly bright, desaturated pixels and little dark content. This also includes sparse logos, blank holds, and transitional frames. Revised scanners label these pixel proxies directly. Do not combine them with whole-video composition estimates as if they were the same measure.

The average normalized changed-pixel curve is not tracked object displacement or velocity. Suggested Remotion springs, blur amounts, and easing curves are implementation presets to calibrate visually, not recovered source parameters. Audio transient proximity similarly does not prove the intended cue or a universal pre-lap.

Some historical documents disagree: for example book/guide adoption is 37 by closing-text keyword classification versus 47 by asset-description keyword classification. These count different descriptions and are not a reason to require a book in every video. Keep historical files for traceability; use dated, reviewed annotations for new decisions.

## Updating the reference library

Run `scripts/build_reference_catalog.py --refresh` to query the live Shorts inventory without replacing the archived 87 IDs/slugs. Without refresh it rebuilds from the last saved snapshot. The catalog records archive membership and analysis availability and preserves explicit reviewed ledgers separately. A downloaded video or automatically scanned frame is not a claim that a person inspected it.
