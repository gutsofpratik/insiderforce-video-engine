"""Maintain dated live Shorts inventory without changing archived IDs, slugs, or media."""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
CHANNEL_URL = "https://www.youtube.com/@InsiderForce/shorts"


def build_catalog(archive: list[dict], live: dict, checked_at: str) -> dict:
    by_id = {item["id"]: item for item in archive}
    live_entries = [entry for entry in live.get("entries", []) if entry and entry.get("id")]
    seen = set()
    entries = []
    for position, entry in enumerate(live_entries, 1):
        video_id = entry["id"]
        if video_id in seen:
            continue
        seen.add(video_id)
        old = by_id.get(video_id)
        slug = old["slug"] if old else None
        local_dir = ROOT / "data" / "videos" / slug if slug else None
        info_path = next(local_dir.glob("*.info.json"), None) if local_dir and local_dir.exists() else None
        info = json.loads(info_path.read_text(encoding="utf-8")) if info_path else {}
        archive_index = old.get("index") if old else None
        cohort = ("software_ai_candidate" if archive_index <= 66 else "business_psychology_metaphor_candidate") if archive_index else "unclassified"
        entries.append({
            "id": video_id,
            "url": f"https://www.youtube.com/shorts/{video_id}",
            "title": entry.get("title") or (old.get("title") if old else None),
            "live_position": position,
            "archive_slug": slug,
            "archive_index": archive_index,
            "upload_date": info.get("upload_date") or entry.get("upload_date"),
            "snapshot_view_count": entry.get("view_count"),
            "local_media_path": str(next(local_dir.glob("*.mp4")).relative_to(ROOT)).replace("\\", "/") if local_dir and list(local_dir.glob("*.mp4")) else None,
            "historical_analysis_path": f"analysis/videos/{slug}" if slug and (ROOT / "analysis" / "videos" / slug).exists() else None,
            "cohort_candidate": cohort,
            "cohort_evidence": "provisional overview classification; inspect selected passage before use" if old else "not yet classified",
            "reviewed_ledger": ".agents/skills/insiderforce-shorts-director/references/reference-062-ledger.json" if video_id == "0JZtdAtJiyk" else None,
        })
    absent = [item for item in archive if item["id"] not in seen]
    return {
        "schema_version": "1.0",
        "channel_url": CHANNEL_URL,
        "live_snapshot_checked_at_utc": checked_at,
        "archived_count": len(archive),
        "live_snapshot_count": len(entries),
        "live_new_ids": [entry["id"] for entry in entries if not entry["archive_slug"]],
        "archived_not_in_live_snapshot": absent,
        "evidence_policy": {
            "inventory": "yt-dlp flat playlist snapshot; counts can change after the recorded time",
            "archive": "preserved original index and slugs; absent live IDs are retained",
            "cohorts": "provisional visual families, not frame-level annotation",
            "analysis": "historical heuristic/model analyses; presence does not establish full human inspection",
            "reviewed_ledger": "only listed source moments are directly observed; no universal quotas implied",
        },
        "entries": entries,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--snapshot", type=Path, default=ROOT / "data/channel/live_shorts_snapshot.json")
    parser.add_argument("--out", type=Path, default=ROOT / "analysis/reference_catalog.json")
    args = parser.parse_args()
    if args.refresh:
        result = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "--dump-single-json", "--no-warnings", CHANNEL_URL],
                                capture_output=True, text=True, encoding="utf-8", check=True, timeout=120)
        payload = {"checked_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "playlist": json.loads(result.stdout)}
        args.snapshot.parent.mkdir(parents=True, exist_ok=True)
        args.snapshot.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    if not args.snapshot.exists():
        parser.error("No dated live snapshot. Run with --refresh to fetch one.")
    payload = json.loads(args.snapshot.read_text(encoding="utf-8"))
    if "checked_at_utc" not in payload or "playlist" not in payload:
        parser.error("Snapshot must contain checked_at_utc and playlist; do not invent a retrieval date")
    archive = json.loads((ROOT / "data/channel/index.json").read_text(encoding="utf-8"))
    catalog = build_catalog(archive, payload["playlist"], payload["checked_at_utc"])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Catalog: {catalog['live_snapshot_count']} live snapshot entries; {catalog['archived_count']} archived; {len(catalog['live_new_ids'])} new IDs")


if __name__ == "__main__":
    main()
