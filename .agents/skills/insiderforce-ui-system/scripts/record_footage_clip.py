#!/usr/bin/env python3
"""Capture a real browser, animate a screenshot, or reconstruct captured terminal output.

Every output gets a provenance sidecar. Browser screencasts retain actual capture cadence;
encoded CFR does not imply every frame is a unique browser sample. Screenshot animations
and terminal reconstructions are illustrative assets, never live-interaction proof.
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "msedge",
    "google-chrome",
]


def find_browser() -> str:
    bundled = Path(__file__).resolve().parents[4] / ".remotion/chrome-headless-shell/win64/chrome-headless-shell-win64/chrome-headless-shell.exe"
    if bundled.exists():
        return str(bundled)
    for c in BROWSER_CANDIDATES:
        if os.path.isabs(c) and os.path.exists(c):
            return c
        r = shutil.which(c)
        if r:
            return r
    raise FileNotFoundError("Chrome/Edge not found.")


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


def write_provenance(out_mp4: Path, **metadata) -> None:
    digest = hashlib.sha256(out_mp4.read_bytes()).hexdigest()
    kind = {"real_browser_capture": "live_capture", "animated_screenshot": "animated_screenshot",
            "terminal_reconstruction": "terminal_reconstruction"}.get(metadata.get("asset_type"), "unverified")
    payload = {"schema_version": "1.0", "created_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
               "output": str(out_mp4.resolve()), "sha256": digest, "output_sha256": digest,
               "asset_kind": kind, **metadata}
    out_mp4.with_suffix(out_mp4.suffix + ".provenance.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")


def record_web_scroll(url: str, out_mp4: Path, duration_s: float = 4.0, fps: int = 30,
                      viewport: str = "1160x720", scroll_px: int = 620, wait_ms: int = 1200,
                      crop_x: int = 0, crop_y_start: int = 0, actions: list | None = None) -> None:
    """Record live browser viewport changes and explicit click actions with actual timestamps."""
    width, height = [int(value) for value in viewport.lower().split("x")]
    if duration_s <= 0 or fps <= 0 or width <= 0 or height <= 0 or not 0 <= crop_x < width:
        raise ValueError("Invalid duration, FPS, viewport, or crop")
    target_url = Path(url).resolve().as_uri() if os.path.exists(url) else url
    script = Path(__file__).with_name("capture_browser.cjs")
    root = Path(__file__).resolve().parents[4]
    module = root / "remotion-test-v2/node_modules/puppeteer-core"
    if not module.exists():
        raise FileNotFoundError("Install the existing remotion-test-v2 npm dependencies (puppeteer-core required)")
    node = shutil.which("node")
    if not node:
        raise FileNotFoundError("Node.js is required for browser capture")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_dir:
        temp = Path(temp_dir)
        frames_dir = temp / "frames"
        frames_dir.mkdir()
        result_file = temp / "capture.json"
        config = {"browser": find_browser(), "puppeteer_module": str(module), "url": target_url,
                  "width": width, "height": height, "duration_ms": duration_s * 1000,
                  "request_fps": fps, "scroll_start": crop_y_start, "scroll_px": scroll_px,
                  "wait_ms": wait_ms, "actions": actions or [], "frames_dir": str(frames_dir), "result_file": str(result_file)}
        config_file = temp / "config.json"
        config_file.write_text(json.dumps(config), encoding="utf-8")
        result = subprocess.run([node, str(script), str(config_file)], capture_output=True, text=True,
                                timeout=duration_s + wait_ms / 1000 + 60)
        if result.returncode:
            raise RuntimeError(f"Browser capture failed: {result.stderr.strip()}")
        captured = json.loads(result_file.read_text(encoding="utf-8"))
        samples = captured["frames"]
        concat_lines = []
        for index, sample in enumerate(samples):
            end_ms = samples[index + 1]["elapsed_ms"] if index + 1 < len(samples) else captured["duration_ms"]
            begin_ms = sample["elapsed_ms"] if index else 0
            concat_lines += [f"file '{sample['file']}'", f"duration {max(0.001, (end_ms - begin_ms) / 1000):.6f}"]
        concat_lines.append(f"file '{samples[-1]['file']}'")
        concat_file = frames_dir / "frames.txt"
        concat_file.write_text("\n".join(concat_lines), encoding="utf-8")
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        filters = f"crop={width - crop_x}:{height}:{crop_x}:0,scale=trunc(iw/2)*2:trunc(ih/2)*2,fps={fps}"
        subprocess.run([find_ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
                        "-vf", filters, "-t", str(duration_s), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "16", str(out_mp4.resolve())], check=True, capture_output=True)
        write_provenance(out_mp4, asset_type="real_browser_capture", source_url=target_url,
                         evidence_scope="Only visible captured state changes; not an independent performance benchmark",
                         capture_method=captured["method"], source_sample_count=len(samples), encoded_fps=fps,
                         capture_duration_ms=captured["duration_ms"], requested_duration_sec=duration_s,
                         viewport=[width, height], crop_x=crop_x, before=captured["before"], after=captured["after"],
                         actions=captured["events"], source_sample_times_ms=[sample["elapsed_ms"] for sample in samples])
    print(f"Captured actual browser states -> {out_mp4}")


def animate_web_screenshot(
    url: str,
    out_mp4: Path,
    duration_s: float = 4.0,
    fps: int = 30,
    viewport: str = "1160x720",
    scroll_px: int = 620,
    wait_ms: int = 3200,
    crop_x: int = 0,
    crop_y_start: int = 0,
) -> None:
    if duration_s <= 0 or fps <= 0:
        raise ValueError("Duration and FPS must be positive")
    browser = find_browser()
    ffmpeg = find_ffmpeg()
    w, h = [int(x) for x in viewport.lower().split("x")]
    tall_h = h + scroll_px + crop_y_start + 120
    target_url = Path(url).resolve().as_uri() if os.path.exists(url) else url

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        td_path = Path(td)
        full_png = td_path / "full.png"
        frames_dir = td_path / "frames"
        frames_dir.mkdir()

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={w},{tall_h}",
            "--force-device-scale-factor=1",
            f"--virtual-time-budget={wait_ms}",
            f"--user-data-dir={td_path / 'prof'}",
            f"--screenshot={full_png}",
            target_url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if res.returncode != 0 or not full_png.exists():
            raise RuntimeError(f"Browser capture failed: {res.stderr}")

        page = Image.open(full_png).convert("RGB")
        max_scroll = max(0, page.height - h - crop_y_start)
        actual_scroll = min(scroll_px, max_scroll)
        crop_w = min(w, page.width - crop_x)

        total_frames = int(round(duration_s * fps))
        for f in range(total_frames):
            # Hold 0.4s at top, smooth ease-in-out scroll, hold 0.4s at destination
            t = max(0.0, min(1.0, (f - 10) / max(1, total_frames - 22)))
            ease = 3 * (t ** 2) - 2 * (t ** 3)
            y0 = crop_y_start + int(round(actual_scroll * ease))
            frame_img = page.crop((crop_x, y0, crop_x + crop_w, y0 + h))

            # Illustrative pointer, not a recorded click or actual browser cursor.
            d = ImageDraw.Draw(frame_img)
            cx = int(crop_w * (0.62 - 0.14 * ease))
            cy = int(h * (0.48 + 0.12 * ease))
            pts = [(cx, cy), (cx + 18, cy + 12), (cx + 9, cy + 14), (cx + 5, cy + 23)]
            d.polygon(pts, fill=(18, 18, 22), outline=(255, 255, 255))

            frame_img.save(frames_dir / f"f_{f:04d}.png")

        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-framerate", str(fps),
                "-i", str(frames_dir / "f_%04d.png"),
                "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-crf", "16",
                str(out_mp4),
            ],
            check=True,
            capture_output=True,
        )
    write_provenance(out_mp4, asset_type="animated_screenshot", source_url=target_url,
                     evidence_scope="Static page appearance only; crop pan and pointer are reconstructed",
                     encoded_fps=fps, duration_sec=duration_s, viewport=[w, h])
    print(f"Animated static webpage screenshot -> {out_mp4}")


def record_terminal_run(
    command: list[str],
    display_prompt: str,
    out_mp4: Path,
    duration_s: float = 4.5,
    fps: int = 30,
    title: str = "zsh — ~/workspace",
    width: int = 1200,
    height: int = 720,
    execute: bool = False,
) -> int:
    """Execute explicit argv and illustrate its captured output; this is not terminal screen recording."""
    if not execute:
        raise ValueError("Command execution requires explicit execute=True / --execute")
    if not isinstance(command, list) or not command or not all(isinstance(arg, str) for arg in command):
        raise ValueError("Supply an explicit nonempty argv list via --command-json")
    exact_prompt = subprocess.list2cmdline(command)
    if display_prompt and display_prompt != exact_prompt:
        raise ValueError("Displayed prompt must match the executed command exactly")
    display_prompt = exact_prompt
    if duration_s <= 0 or fps <= 0 or width <= 0 or height <= 0:
        raise ValueError("Duration, FPS, and dimensions must be positive")
    ffmpeg = find_ffmpeg()
    res = subprocess.run(command, shell=False, capture_output=True, text=True, timeout=20)
    raw_lines = (res.stdout + ("\n" + res.stderr if res.stderr.strip() else "")).strip().splitlines()
    if not raw_lines:
        raw_lines = ["[no stdout or stderr]"]

    out_lines = [l[:82] for l in raw_lines[:16]]
    total_frames = int(round(duration_s * fps))

    try:
        font_mono = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 24)
        font_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 19)
    except OSError:
        font_mono = ImageFont.load_default()
        font_title = ImageFont.load_default()

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        frames_dir = Path(td)
        type_frames = min(int(fps * 1.15), max(14, len(display_prompt)))
        for f in range(total_frames):
            img = Image.new("RGB", (width, height), (14, 16, 22))
            d = ImageDraw.Draw(img)

            # macOS terminal titlebar
            d.rectangle([0, 0, width, 54], fill=(26, 29, 36))
            d.line([(0, 54), (width, 54)], fill=(44, 48, 58), width=1)
            for cx, col in [(28, (255, 95, 86)), (52, (255, 189, 46)), (76, (39, 201, 63))]:
                d.ellipse([cx - 7, 27 - 7, cx + 7, 27 + 7], fill=col)
            tb = d.textbbox((0, 0), title, font=font_title)
            d.text(((width - (tb[2] - tb[0])) / 2, 16), title, font=font_title, fill=(148, 163, 184))

            typed_n = min(len(display_prompt), int((f / max(1, type_frames)) * len(display_prompt)) + 1)
            prompt_text = display_prompt[:typed_n]
            y = 86
            d.text((34, y), "$ ", font=font_mono, fill=(62, 207, 142))
            d.text((64, y), prompt_text, font=font_mono, fill=(241, 245, 249))

            if f < type_frames + 4:
                if (f // 8) % 2 == 0:
                    pb = d.textbbox((64, y), prompt_text, font=font_mono)
                    d.rectangle([pb[2] + 4, y + 2, pb[2] + 17, y + 26], fill=(62, 207, 142))
            else:
                progress_lines = int(((f - (type_frames + 4)) / max(1, total_frames - type_frames - 18)) * len(out_lines)) + 1
                visible = out_lines[: min(len(out_lines), progress_lines)]
                y += 48
                for line in visible:
                    color = (203, 213, 225)
                    if any(k in line.lower() for k in ["added", "ok", "connected", "ready", "success", "done", "synced", "active"]):
                        color = (62, 207, 142)
                    elif line.strip().startswith(("->", "•", ">")) or "mcp" in line.lower():
                        color = (147, 197, 253)
                    d.text((34, y), line, font=font_mono, fill=color)
                    y += 34
                    if y > height - 44:
                        break
                if (f // 9) % 2 == 0 and y < height - 44:
                    d.text((34, y + 8), "$ ", font=font_mono, fill=(62, 207, 142))
                    d.rectangle([64, y + 10, 77, y + 34], fill=(62, 207, 142))

            img.save(frames_dir / f"f_{f:04d}.png")

        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-framerate", str(fps),
                "-i", str(frames_dir / "f_%04d.png"),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-crf", "16",
                str(out_mp4),
            ],
            check=True,
            capture_output=True,
        )
    transcript_path = out_mp4.with_suffix(out_mp4.suffix + ".transcript.json")
    transcript_path.write_text(json.dumps({"argv": command, "returncode": res.returncode,
                                           "stdout": res.stdout, "stderr": res.stderr}, indent=2), encoding="utf-8")
    write_provenance(out_mp4, asset_type="terminal_reconstruction", executed_argv=command,
                     returncode=res.returncode, transcript_path=str(transcript_path.resolve()),
                     output_truncated=len(raw_lines) > 16 or any(len(line) > 82 for line in raw_lines),
                     evidence_scope="Recorded subprocess output, reconstructed visual/timing; inspect return code and full transcript",
                     encoded_fps=fps, duration_sec=duration_s)
    print(f"Reconstructed captured command output (exit {res.returncode}) -> {out_mp4}")
    return res.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)

    for mode, help_text in [("web-scroll", "Capture actual browser scroll/state changes"),
                            ("animated-screenshot", "Animate one screenshot; illustrative only")]:
        p_web = sub.add_parser(mode, help=help_text)
        p_web.add_argument("--url", required=True)
        p_web.add_argument("--out", required=True)
        p_web.add_argument("--duration", type=float, default=4.0)
        p_web.add_argument("--fps", type=int, default=30)
        p_web.add_argument("--viewport", default="1160x720")
        p_web.add_argument("--scroll-px", type=int, default=620)
        p_web.add_argument("--wait-ms", type=int, default=1200)
        p_web.add_argument("--crop-x", type=int, default=0)
        p_web.add_argument("--crop-y-start", type=int, default=0)
        if mode == "web-scroll":
            p_web.add_argument("--actions-json", type=Path, help="JSON array of explicit {type:click, at_sec, selector} actions")

    p_term = sub.add_parser("terminal-run", help="Explicitly execute argv and reconstruct captured output")
    p_term.add_argument("--command-json", required=True, help="JSON array of exact executable and arguments; no shell")
    p_term.add_argument("--execute", action="store_true", help="Explicitly enable the requested local command")
    p_term.add_argument("--prompt", default="", help="Optional; must exactly equal the executed command")
    p_term.add_argument("--out", required=True)
    p_term.add_argument("--duration", type=float, default=4.5)
    p_term.add_argument("--fps", type=int, default=30)
    p_term.add_argument("--title", default="zsh — ~/workspace")

    args = parser.parse_args()
    if args.mode in ("web-scroll", "animated-screenshot"):
        kwargs = {}
        if args.mode == "web-scroll":
            kwargs["actions"] = json.loads(args.actions_json.read_text(encoding="utf-8")) if args.actions_json else []
        (record_web_scroll if args.mode == "web-scroll" else animate_web_screenshot)(
            args.url,
            Path(args.out),
            args.duration,
            args.fps,
            args.viewport,
            args.scroll_px,
            args.wait_ms,
            args.crop_x,
            args.crop_y_start,
            **kwargs,
        )
    elif args.mode == "terminal-run":
        returncode = record_terminal_run(
            json.loads(args.command_json), args.prompt, Path(args.out), args.duration, args.fps, args.title,
            execute=args.execute,
        )
        return 0 if returncode == 0 else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
