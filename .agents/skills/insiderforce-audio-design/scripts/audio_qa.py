"""Validate final media loudness, alignment bounds, provenance and optional freshness."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from audio_utils import measure_loudness, read_audio, validate_alignment


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--media", type=Path, required=True)
    parser.add_argument("--alignment", type=Path)
    parser.add_argument("--source-audio", type=Path, help="Final narration, for alignment hash freshness")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--max-true-peak", type=float, default=-1)
    parser.add_argument("--target-lufs", type=float)
    parser.add_argument("--lufs-tolerance", type=float, default=1)
    parser.add_argument("--require-reviewed", action="store_true")
    args = parser.parse_args()
    metrics = measure_loudness(args.media)
    duration = len(read_audio(args.media, sr=16000, channels=1)) / 16000
    errors, warnings = [], []
    true_peak, integrated = float(metrics["input_tp"]), float(metrics["input_i"])
    if not math.isfinite(true_peak) or not math.isfinite(integrated):
        errors.append("Media is silent or has invalid loudness measurements")
    elif true_peak > args.max_true_peak:
        errors.append(f"True peak {true_peak:.2f} dBTP exceeds {args.max_true_peak:.2f} dBTP")
    if args.target_lufs is not None and abs(integrated - args.target_lufs) > args.lufs_tolerance:
        errors.append(f"Integrated loudness {integrated:.2f} LUFS differs from target")
    timing = None
    if args.alignment:
        data = json.loads(args.alignment.read_text(encoding="utf-8-sig"))
        timing = validate_alignment(data, duration * 1000, args.source_audio)
        errors.extend(timing["errors"])
        warnings.extend(timing["warnings"])
        if not data.get("human_reviewed"):
            warnings.append("Automatic word boundaries have not been marked manually reviewed")
        if args.require_reviewed and not timing["review_clear"]:
            errors.append("Alignment review remains incomplete")
    report = {"media": str(args.media.resolve()), "duration_sec": round(duration, 5),
              "integrated_lufs": integrated if math.isfinite(integrated) else None,
              "true_peak_dbtp": true_peak if math.isfinite(true_peak) else None,
              "loudness_range_lu": float(metrics["input_lra"]) if math.isfinite(float(metrics["input_lra"])) else None, "alignment": timing,
              "errors": errors, "warnings": warnings, "passed": not errors,
              "limitations": "Automated structural and level QA does not establish listening quality or exact word synchronization."}
    text = json.dumps(report, indent=2, allow_nan=False)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
