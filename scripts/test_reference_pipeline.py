"""Regression checks for evidence boundaries, inventory preservation, and shot candidates."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class EvidencePipelineTests(unittest.TestCase):
    def test_inventory_keeps_archive_ids_and_absent_references(self):
        catalog = load("reference_catalog", "scripts/build_reference_catalog.py")
        archive = [{"id": "old", "slug": "001_old", "index": 1},
                   {"id": "absent", "slug": "002_absent", "index": 2}]
        live = {"entries": [{"id": "new", "title": "New"}, {"id": "old"}, {"id": "new"}]}
        result = catalog.build_catalog(archive, live, "2026-11-21T00:00:00+00:00")
        self.assertEqual(result["archived_count"], 2)
        self.assertEqual(result["live_snapshot_count"], 2)
        self.assertEqual(result["live_new_ids"], ["new"])
        self.assertEqual(result["entries"][1]["archive_slug"], "001_old")
        self.assertEqual(result["archived_not_in_live_snapshot"][0]["id"], "absent")
        self.assertEqual(archive[0]["slug"], "001_old")

    def test_terminal_does_not_execute_without_explicit_flag_or_with_false_prompt(self):
        capture = load("capture_helper", ".agents/skills/insiderforce-ui-system/scripts/record_footage_clip.py")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "should_not_exist.mp4"
            argv = [sys.executable, "-c", "raise RuntimeError('must never execute')"]
            with self.assertRaisesRegex(ValueError, "explicit"):
                capture.record_terminal_run(argv, "", output)
            with self.assertRaisesRegex(ValueError, "match"):
                capture.record_terminal_run(argv, "successful-install", output, execute=True)
            self.assertFalse(output.exists())

    def test_short_cut_is_detected_and_long_hold_is_not_artificially_split(self):
        analyzer = load("video_analyzer", "scripts/analyze_videos.py")
        analyzer.ensure_ffmpeg()
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            slug = "synthetic_cut_fixture"
            media_dir = temp / "videos" / slug
            media_dir.mkdir(parents=True)
            raw = media_dir / "raw.mp4"
            writer = cv2.VideoWriter(str(raw), cv2.VideoWriter_fourcc(*"mp4v"), 30, (160, 284))
            self.assertTrue(writer.isOpened())
            for frame in range(240):
                color = (20, 20, 20) if frame < 15 else ((240, 240, 240) if frame < 75 else (30, 100, 200))
                writer.write(np.full((284, 160, 3), color, np.uint8))
            writer.release()
            subprocess.run(["ffmpeg", "-y", "-i", str(raw), "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                            "-t", "8", "-c:v", "copy", "-c:a", "aac", str(media_dir / f"{slug}.mp4")],
                           check=True, capture_output=True)
            original = analyzer.VIDEOS_DIR
            try:
                analyzer.VIDEOS_DIR = temp / "videos"
                analyzer.analyze_video({"slug": slug, "id": "fixture", "url": "file-fixture", "title": "Synthetic fixture",
                    "_analysis_config": {"output_root": str(temp / "output"), "min_candidate_gap_sec": 0.1,
                                         "force_boundary_after_sec": None}})
            finally:
                analyzer.VIDEOS_DIR = original
            telemetry = json.loads((temp / "output" / slug / "telemetry.json").read_text(encoding="utf-8"))
            boundaries = [candidate["frame"] for candidate in telemetry["boundary_candidate_reasons"]]
            self.assertEqual(boundaries, [0, 15, 75])
            self.assertEqual(telemetry["evidence_status"]["shot_boundaries"], "unreviewed_heuristic_candidates")


if __name__ == "__main__":
    unittest.main()
