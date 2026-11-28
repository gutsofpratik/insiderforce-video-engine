"""Acoustic ASR word estimates with explicit provenance and script reconciliation.

Install optional dependency: python -m pip install faster-whisper==1.2.1
The model executes locally; first use downloads its public weights.
"""
from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import importlib.metadata
import json
from pathlib import Path
import re

from audio_utils import read_audio, source_hash, validate_alignment


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", text.lower().replace("’", "'"))


def compare_script(script: str, words: list[dict]) -> dict:
    expected = tokens(script)
    recognized, owners = [], []
    for index, word in enumerate(words):
        for token in tokens(word["text"]):
            recognized.append(token)
            owners.append(index)
    matcher = SequenceMatcher(None, expected, recognized, autojunk=False)
    mismatches = []
    for operation, i, j, a, b in matcher.get_opcodes():
        if operation == "equal":
            continue
        mismatches.append({"operation": operation, "expected": expected[i:j],
                           "recognized": recognized[a:b], "script_token_start": i,
                           "recognized_token_start": a})
        for owner in set(owners[a:b]):
            words[owner]["review_required"] = True
            words[owner]["review_reasons"].append("script_mismatch")
    return {"match_ratio": round(matcher.ratio(), 5), "mismatches": mismatches,
            "expected_token_count": len(expected), "recognized_token_count": len(recognized)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio", type=Path, required=True)
    script_group = parser.add_mutually_exclusive_group()
    script_group.add_argument("--script", type=Path, help="UTF-8 narration text")
    script_group.add_argument("--script-json", type=Path, help="Existing words JSON; text only, timings ignored")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default="base.en", help="faster-whisper model name or local directory")
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--confidence", type=float, default=.8)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--language", default="en")
    args = parser.parse_args()
    if args.fps <= 0 or not 0 <= args.confidence <= 1:
        parser.error("fps must be positive and confidence between 0 and 1")
    script = None
    if args.script:
        script = args.script.read_text(encoding="utf-8-sig")
    elif args.script_json:
        original = json.loads(args.script_json.read_text(encoding="utf-8-sig"))
        original_words = original["words"] if isinstance(original, dict) else original
        script = " ".join(w.get("text", w.get("word", "")) for w in original_words)
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise SystemExit("Install optional local ASR: python -m pip install faster-whisper==1.2.1") from exc
    print(f"Loading {args.model} on CPU; first use may download model weights.", flush=True)
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=args.threads)
    segments, info = model.transcribe(str(args.audio), language=args.language, beam_size=5,
                                      word_timestamps=True, vad_filter=True,
                                      condition_on_previous_text=False,
                                      initial_prompt=script[:1500] if script else None)
    words = []
    for segment in segments:
        for word in segment.words or []:
            start, end = word.start * 1000, word.end * 1000
            reasons = []
            if word.probability < args.confidence:
                reasons.append("low_recognition_probability")
            if end - start < 20 or end - start > 1500:
                reasons.append("implausible_word_duration")
            words.append({"text": word.word.strip(), "start_ms": round(start, 2),
                          "end_ms": round(end, 2), "startFrame": round(start * args.fps / 1000),
                          "endFrame": round(end * args.fps / 1000),
                          "confidence": round(word.probability, 5), "review_required": bool(reasons),
                          "review_reasons": reasons})
        print(f"Aligned through {segment.end:.2f}s", flush=True)
    duration = len(read_audio(args.audio, sr=16000, channels=1)) / 16000
    comparison = compare_script(script, words) if script else {"status": "no_reference_script"}
    result = {"schema_version": 1, "source": {"path": str(args.audio.resolve()),
               "sha256": source_hash(args.audio), "duration_sec": round(duration, 5)},
              "provenance": {"method": "faster_whisper_acoustic_asr_word_estimates",
               "model": args.model, "version": importlib.metadata.version("faster-whisper"),
               "language": info.language, "script_used_as_prompt": bool(script),
               "limitations": "ASR boundaries are estimates, not manually verified forced alignment; confidence is recognition probability."},
              "fps": args.fps, "human_reviewed": False, "words": words,
              "script_comparison": comparison,
              "actual_wpm": round(len(words) * 60 / duration, 2)}
    result["validation"] = validate_alignment(result, duration * 1000, args.audio)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"output": str(args.out), "words": len(words),
                      "review_words": sum(w["review_required"] for w in words),
                      "script_match": comparison.get("match_ratio"),
                      "errors": result["validation"]["errors"]}))
    return 0 if result["validation"]["structurally_valid"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
