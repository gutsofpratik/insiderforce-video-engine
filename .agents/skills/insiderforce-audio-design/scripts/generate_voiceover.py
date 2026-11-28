#!/usr/bin/env python3
"""
Generate optional Edge-TTS narration and provider-estimated word boundaries.
EQ and loudness settings are creative defaults, not recovered channel processing.
"""

import argparse
import asyncio
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import edge_tts


def find_ffmpeg() -> str:
    try:
        import static_ffmpeg

        static_ffmpeg.add_paths()
    except Exception:
        pass
    ff = shutil.which("ffmpeg")
    if not ff:
        raise FileNotFoundError("ffmpeg not found.")
    return ff


async def synth_with_boundaries(
    text: str, voice: str, rate: str, pitch: str, raw_mp3: Path
) -> list[dict]:
    # Retry only this known transient provider failure; recreate the stream and
    # truncate partial audio so retries cannot duplicate speech or boundaries.
    for attempt in range(3):
        comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch, boundary="WordBoundary")
        boundaries = []
        try:
            with open(raw_mp3, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        # 100-nanosecond ticks -> milliseconds.
                        start_ms = chunk["offset"] / 10_000.0
                        dur_ms = chunk["duration"] / 10_000.0
                        boundaries.append({"text": chunk["text"], "start_ms": round(start_ms, 1),
                                           "end_ms": round(start_ms + dur_ms, 1)})
            if not boundaries:
                raise ValueError("Provider returned audio without word boundaries; do not guess timings.")
            return boundaries
        except edge_tts.exceptions.NoAudioReceived:
            if attempt == 2:
                raise
            await asyncio.sleep(.75 * (2 ** attempt))
    raise RuntimeError("Provider did not return audio")


def master_voiceover(raw_mp3: Path, out_wav: Path, fps: int) -> tuple[float, float]:
    """Master voice and trim only confirmed leading silence; return (offset_ms, duration_s)."""
    ffmpeg = find_ffmpeg()
    ffprobe = shutil.which("ffprobe") or ffmpeg.replace("ffmpeg", "ffprobe")

    # Measure leading silence duration first so word_timings stay sample-accurate
    with tempfile.TemporaryDirectory() as td:
        untrimmed = Path(td) / "untrimmed.wav"
        subprocess.run(
            [
                ffmpeg, "-y", "-i", str(raw_mp3),
                "-af", "highpass=f=85,equalizer=f=185:width_type=o:width=1.2:g=2.4,equalizer=f=3600:width_type=o:width=1.4:g=3.2,acompressor=threshold=-18dB:ratio=3.0:attack=6:release=70",
                "-ar", "44100", "-ac", "1",
                str(untrimmed),
            ],
            check=True,
            capture_output=True,
        )
        # Detect start of speech via silencedetect
        det = subprocess.run(
            [ffmpeg, "-i", str(untrimmed), "-af", "silencedetect=noise=-42dB:d=0.04", "-f", "null", "-"],
            capture_output=True,
            text=True,
        )
        trim_s = leading_silence_trim(det.stderr)

        out_wav.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                ffmpeg, "-y",
                "-ss", f"{trim_s:.3f}",
                "-i", str(untrimmed),
                "-af", "loudnorm=I=-14.5:TP=-1.2:LRA=7",
                "-ar", "44100", "-ac", "2",
                str(out_wav),
            ],
            check=True,
            capture_output=True,
        )

    probe = subprocess.check_output(
        [ffprobe, "-v", "quiet", "-print_format", "json", "-show_format", str(out_wav)], text=True
    )
    dur_s = float(json.loads(probe)["format"]["duration"])
    return round(trim_s * 1000.0, 1), round(dur_s, 3)


def leading_silence_trim(log: str) -> float:
    """Do not mistake the first interword pause for leading silence."""
    first_start = re.search(r"silence_start:\s*([0-9.eE+-]+)", log)
    if not first_start or float(first_start.group(1)) > .001:
        return 0.0
    first_end = re.search(r"silence_end:\s*([0-9.eE+-]+)", log[first_start.end():])
    return max(0.0, float(first_end.group(1)) - .03) if first_end else 0.0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate narration with provider-estimated word timings.")
    parser.add_argument("--text", required=True, help="Script narration text (clean spoken sentences)")
    parser.add_argument("--out-wav", required=True, help="Output mastered WAV path")
    parser.add_argument("--out-json", required=True, help="Output word_timings.json path")
    parser.add_argument("--voice", default="en-US-AndrewMultilingualNeural", help="edge-tts neural voice")
    parser.add_argument("--rate", default="+12%", help="Speech rate offset (+10%..+14% matches ~185 WPM)")
    parser.add_argument("--pitch", default="-2Hz", help="Subtle pitch tweak")
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()

    out_wav = Path(args.out_wav)
    out_json = Path(args.out_json)

    with tempfile.TemporaryDirectory() as td:
        raw_mp3 = Path(td) / "raw_tts.mp3"
        boundaries = asyncio.run(synth_with_boundaries(args.text, args.voice, args.rate, args.pitch, raw_mp3))
        trim_ms, dur_s = master_voiceover(raw_mp3, out_wav, args.fps)

    words = []
    for b in boundaries:
        adj_start = max(0.0, b["start_ms"] - trim_ms)
        adj_end = min(dur_s * 1000, max(adj_start + 1.0, b["end_ms"] - trim_ms))
        if adj_start >= adj_end:
            raise ValueError(f"Provider boundary outside mastered audio: {b['text']}")
        words.append({
            "text": b["text"],
            "start_ms": round(adj_start, 1),
            "end_ms": round(adj_end, 1),
            "startFrame": int(round((adj_start / 1000.0) * args.fps)),
            "endFrame": int(round((adj_end / 1000.0) * args.fps)),
            "confidence": None,
            "review_required": False,
        })

    wpm = round((len(words) / max(0.1, dur_s)) * 60.0, 1)
    payload = {
        "schema_version": 1,
        "method": "provider_word_boundaries",
        "source_audio_sha256": hashlib.sha256(out_wav.read_bytes()).hexdigest(),
        "source": {"path": str(out_wav.resolve()), "sha256": hashlib.sha256(out_wav.read_bytes()).hexdigest(), "duration_sec": dur_s},
        "provenance": {"method": "provider_word_boundaries", "provider": "edge-tts", "trim_offset_ms": trim_ms,
                       "limitations": "Provider word boundaries are estimates, not manually verified acoustic onsets. Confidence is unavailable."},
        "human_reviewed": False,
        "voice": args.voice,
        "rate": args.rate,
        "fps": args.fps,
        "duration_sec": dur_s,
        "total_frames": int(round(dur_s * args.fps)),
        "word_count": len(words),
        "actual_wpm": wpm,
        "words": words,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Generated mastered voiceover ({dur_s}s, {len(words)} words @ {wpm} WPM) -> {out_wav}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
