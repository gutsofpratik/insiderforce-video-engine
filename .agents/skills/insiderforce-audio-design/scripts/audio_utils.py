"""Shared audio I/O, measured loudness and timing validation (no inferred stems)."""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np


def ffmpeg_path() -> str:
    try:
        import static_ffmpeg
        static_ffmpeg.add_paths()
    except ImportError:
        pass
    executable = shutil.which("ffmpeg")
    if not executable:
        raise RuntimeError("FFmpeg is required; install static-ffmpeg or add ffmpeg to PATH.")
    return executable


def source_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_audio(path: Path, sr: int = 44100, channels: int = 2) -> np.ndarray:
    result = subprocess.run(
        [ffmpeg_path(), "-v", "error", "-i", str(path), "-vn", "-ar", str(sr),
         "-ac", str(channels), "-f", "f32le", "-"], capture_output=True, check=True,
    )
    return np.frombuffer(result.stdout, dtype="<f4").reshape(-1, channels).copy()


def measure_loudness(path: Path, lufs: float = -14, true_peak: float = -1.5) -> dict:
    result = subprocess.run(
        [ffmpeg_path(), "-hide_banner", "-i", str(path), "-vn", "-af",
         f"loudnorm=I={lufs}:TP={true_peak}:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    start = result.stderr.rfind("{")
    if start < 0:
        raise RuntimeError("FFmpeg returned no loudnorm measurement.")
    data = json.JSONDecoder().raw_decode(result.stderr[start:])[0]
    return data


def phrase_intervals(words: list[dict], gap_ms: float = 180) -> list[tuple[float, float]]:
    if not math.isfinite(gap_ms) or gap_ms < 0:
        raise ValueError("Phrase gap must be finite and nonnegative")
    intervals: list[tuple[float, float]] = []
    previous_start = -1.0
    for word in words:
        start, end = float(word["start_ms"]), float(word["end_ms"])
        if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end) or start < previous_start:
            raise ValueError(f"Invalid word interval: {word}")
        previous_start = start
        if intervals and start <= intervals[-1][1] + gap_ms:
            intervals[-1] = (intervals[-1][0], max(end, intervals[-1][1]))
        else:
            intervals.append((start, end))
    return intervals


def music_envelope(samples: int, sr: int, words: list[dict], speech_gain: float = .15,
                   idle_gain: float = .22, attack_ms: float = 100,
                   release_ms: float = 250, fade_ms: float = 250) -> np.ndarray:
    if not all(math.isfinite(x) for x in (speech_gain, idle_gain, attack_ms, release_ms, fade_ms)) or not 0 <= speech_gain <= idle_gain or min(attack_ms, release_ms, fade_ms) <= 0:
        raise ValueError("Expected 0 <= speech_gain <= idle_gain and positive envelope times.")
    times = np.arange(samples, dtype=float) * 1000 / sr
    activity = np.zeros(samples)
    smooth = lambda x: x * x * (3 - 2 * x)
    for start, end in phrase_intervals(words):
        attack = smooth(np.clip((times - start + attack_ms) / attack_ms, 0, 1))
        release = 1 - smooth(np.clip((times - end) / release_ms, 0, 1))
        activity = np.maximum(activity, np.minimum(attack, release))
    edge = np.minimum(smooth(np.clip(times / fade_ms, 0, 1)),
                      smooth(np.clip((samples * 1000 / sr - times) / fade_ms, 0, 1)))
    return (idle_gain + (speech_gain - idle_gain) * activity) * edge


def validate_alignment(data: dict, duration_ms: float, source: Path | None = None) -> dict:
    errors, warnings = [], []
    words = data.get("words", [])
    if not words:
        errors.append("Alignment contains no words.")
    previous = -1.0
    for index, word in enumerate(words):
        try:
            start, end = float(word["start_ms"]), float(word["end_ms"])
            if not all(math.isfinite(x) for x in (start, end)):
                raise ValueError("non-finite interval")
            if start < 0 or end <= start or end > duration_ms + 34:
                errors.append(f"Word {index}: interval outside media or nonpositive duration.")
            if start < previous:
                errors.append(f"Word {index}: starts before previous word.")
            previous = start
            if word.get("review_required"):
                warnings.append(f"Word {index} ({word.get('text', '')}) needs timing/text review.")
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"Word {index}: invalid timing ({exc}).")
    mismatches = data.get("script_comparison", {}).get("mismatches", [])
    if mismatches:
        warnings.append(f"{len(mismatches)} script/recognition mismatch regions remain.")
    if not data.get("provenance", {}).get("method"):
        warnings.append("Timing method/provenance is missing.")
    if source:
        expected = data.get("source", {}).get("sha256")
        if not expected:
            errors.append("No source audio hash; freshness cannot be established.")
        elif source_hash(source) != expected:
            errors.append("Alignment is stale: source audio hash differs.")
    return {"errors": errors, "warnings": warnings, "word_count": len(words),
            "structurally_valid": not errors,
            "review_clear": not warnings and bool(data.get("human_reviewed"))}
