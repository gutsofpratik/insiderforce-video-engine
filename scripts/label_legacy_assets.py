"""Mark legacy footage without provenance as unverified; never infer authenticity from .mp4."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEGACY_DIRS = ("remotion-test-v2/public/footage", "remotion-test-v2/public/skills_v4/footage", "remotion-test-v2/public/krafto")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write missing sidecars; existing provenance is preserved")
    args = parser.parse_args()
    count = 0
    for folder in LEGACY_DIRS:
        for media in sorted((ROOT / folder).glob("*.mp4")):
            sidecar = media.with_suffix(media.suffix + ".provenance.json")
            if sidecar.exists():
                continue
            payload = {
                "schema_version": "1.0", "asset_kind": "unverified", "asset_type": "legacy_unverified",
                "output": str(media.relative_to(ROOT)).replace("\\", "/"),
                "output_sha256": hashlib.sha256(media.read_bytes()).hexdigest(),
                "reviewed_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "evidence_scope": "Illustration/context only until original capture and workflow are reviewed",
                "reason": "Legacy asset has no capture-time provenance. A filename, real webpage, or MP4 container does not prove live interaction.",
                "possible_generator": ".agents/skills/insiderforce-ui-system/scripts/record_footage_clip.py (historical version used screenshot pans and terminal reconstructions; linkage to this asset not established)",
                "source_url": None,
            }
            count += 1
            if args.write:
                sidecar.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            print(f"{'Labeled' if args.write else 'Missing provenance'}: {media.relative_to(ROOT)}")
    print(f"{count} legacy assets {'labeled' if args.write else 'need review'}")


if __name__ == "__main__":
    main()
