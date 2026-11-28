"""Mix narration, phrase-ducked music and anchored effects, then master the sum."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.io import wavfile

from audio_utils import (ffmpeg_path, measure_loudness, music_envelope, read_audio,
                         source_hash, validate_alignment)


def peak_anchor_ms(audio: np.ndarray, sr: int) -> float:
    """Strongest 10 ms RMS window start; not a universal perceptual-impact detector."""
    hop = max(1, round(sr * .01))
    windows = len(audio) // hop
    if not windows:
        return 0.0
    envelope = np.mean(audio[:windows * hop].reshape(windows, hop, -1) ** 2, axis=(1, 2))
    return float(np.argmax(envelope) * hop * 1000 / sr)


def place_cue(target: np.ndarray, effect: np.ndarray, start_sample: int, gain: float) -> dict:
    """Trim negative starts, preserving the requested effect anchor at frame zero."""
    if not math.isfinite(gain) or gain < 0:
        raise ValueError("Cue gain must be finite and nonnegative")
    target_start = max(0, start_sample)
    source_start = max(0, -start_sample)
    count = min(len(effect) - source_start, len(target) - target_start)
    if count > 0:
        target[target_start:target_start + count] += effect[source_start:source_start + count] * gain
    return {"trimmed_start_samples": source_start,
            "trimmed_tail_samples": max(0, len(effect) - source_start - max(0, count)),
            "audible_samples": max(0, count)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voice", type=Path, required=True)
    parser.add_argument("--music", type=Path)
    parser.add_argument("--alignment", type=Path, required=True)
    parser.add_argument("--cues", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--duration", type=float, help="Composition seconds; defaults to narration duration")
    parser.add_argument("--speech-gain", type=float, default=.15)
    parser.add_argument("--idle-gain", type=float, default=.22)
    parser.add_argument("--voice-gain", type=float, default=1)
    parser.add_argument("--lufs", type=float, default=-14)
    parser.add_argument("--true-peak", type=float, default=-1.5)
    args = parser.parse_args()
    if args.out.resolve() in {p.resolve() for p in (args.voice, args.music) if p is not None}:
        parser.error("Write the master to a new path; do not overwrite a source stem")
    if not -70 <= args.lufs <= -5 or not -9 <= args.true_peak <= 0:
        parser.error("Expected LUFS -70..-5 and true peak -9..0 dBTP")
    if not math.isfinite(args.voice_gain) or args.voice_gain < 0:
        parser.error("voice gain must be finite and nonnegative")
    sr = 44100
    voice = read_audio(args.voice, sr)
    duration = args.duration if args.duration is not None else len(voice) / sr
    if not math.isfinite(duration) or duration <= 0:
        parser.error("duration must be finite and positive")
    samples = round(duration * sr)
    if samples < len(voice) - round(.034 * sr):
        parser.error("Composition truncates narration; trim intentionally and regenerate alignment first")
    alignment = json.loads(args.alignment.read_text(encoding="utf-8-sig"))
    validation = validate_alignment(alignment, len(voice) * 1000 / sr, args.voice)
    if validation["errors"]:
        raise ValueError("Invalid narration alignment: " + "; ".join(validation["errors"]))
    mix = np.zeros((samples, 2), dtype=np.float32)
    mix[:min(samples, len(voice))] += voice[:samples] * args.voice_gain
    if args.music:
        music = read_audio(args.music, sr)
        if len(music) < samples:
            raise ValueError("Music is shorter than composition; prepare an intentional loop first.")
        envelope = music_envelope(samples, sr, alignment["words"], args.speech_gain, args.idle_gain)
        mix += music[:samples] * envelope[:, None]
    placements = []
    if args.cues:
        sheet = json.loads(args.cues.read_text(encoding="utf-8-sig"))
        fps = float(sheet.get("fps", alignment.get("fps", 30)))
        if not math.isfinite(fps) or fps <= 0:
            raise ValueError("Cue sheet fps must be positive")
        for cue in sheet.get("cues", []):
            asset = (args.cues.parent / cue["asset"]).resolve()
            effect = read_audio(asset, sr)
            anchor = cue.get("anchor", "onset")
            if anchor not in ("onset", "peak") and "anchor_ms" not in cue:
                raise ValueError(f"Unknown cue anchor: {anchor}")
            anchor_ms = float(cue.get("anchor_ms", peak_anchor_ms(effect, sr) if anchor == "peak" else 0))
            event = float(cue["event_frame"])
            if not math.isfinite(event) or event < 0 or not math.isfinite(anchor_ms) or anchor_ms < 0:
                raise ValueError("Event frame and cue anchor must be finite and nonnegative")
            start = round((event / fps - anchor_ms / 1000) * sr)
            placement = place_cue(mix, effect, start, float(cue.get("gain", 1)))
            placements.append({"asset": str(asset), "event_frame": event, "anchor_ms": anchor_ms,
                               "start_sample": start, **placement})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="insiderforce-mix-") as directory:
        premaster = Path(directory) / "premaster.wav"
        wavfile.write(premaster, sr, mix)
        measured = measure_loudness(premaster, args.lufs, args.true_peak)
        if not all(math.isfinite(float(measured[key])) for key in
                   ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")):
            raise ValueError("Cannot normalize a silent or invalid mix")
        filt = (f"loudnorm=I={args.lufs}:TP={args.true_peak}:LRA=11:"
                f"measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
                f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
                f"offset={measured['target_offset']}:linear=true:print_format=json")
        subprocess.run([ffmpeg_path(), "-v", "error", "-y", "-i", str(premaster), "-af", filt,
                        "-ar", str(sr), "-c:a", "pcm_s24le", str(args.out)], check=True)
    final = measure_loudness(args.out, args.lufs, args.true_peak)
    report = {"source_voice_sha256": source_hash(args.voice), "output_sha256": source_hash(args.out),
              "alignment_sha256": source_hash(args.alignment), "duration_sec": duration,
              "target_lufs": args.lufs, "target_true_peak_dbtp": args.true_peak,
              "final_loudness": {k: v for k, v in final.items() if k.startswith("input_")},
              "alignment_validation": validation, "cue_placements": placements,
              "music_envelope": {"method": "acoustic_phrase_smoothstep", "speech_gain": args.speech_gain,
                                 "idle_gain": args.idle_gain},
              "listening_review_complete": False}
    report_path = args.out.with_suffix(".mix.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(args.out), "report": str(report_path),
                      "lufs": final["input_i"], "true_peak_dbtp": final["input_tp"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
