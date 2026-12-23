"""Regenerate the dataset provenance table straight from the archive.

Every count in the report's data-engineering chapter comes from this script, so
none of them are hand-typed. It also replaces the previous claim that 91 frames
were "omitted due to transmission dropouts" — the real corruption count is
computed here, frame by frame.

Usage
-----
    python3 scripts/audit_dataset.py
"""
from __future__ import annotations

import io
import sys
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nowcast.config import DEFAULT_ARCHIVE, OUTPUT_DIR  # noqa: E402
from nowcast.data import SPLIT_MARKERS, list_frames, parse_timestamp  # noqa: E402


def decode_errors(archive: Path, members: list[str]) -> list[str]:
    """Members that fail a full pixel decode."""
    bad = []
    with zipfile.ZipFile(archive) as z:
        for m in members:
            try:
                Image.open(io.BytesIO(z.read(m))).convert("RGB").load()
            except Exception as exc:
                bad.append(f"{Path(m).name}  ({type(exc).__name__})")
    return bad


def describe(label: str, members: list[str]) -> dict:
    stamps = [parse_timestamp(m) for m in members]
    stamps = [s for s in stamps if s]
    days = Counter(s.date() for s in stamps)
    hours = Counter(s.hour for s in stamps)
    per_day = Counter(days.values())
    return {
        "split": label,
        "frames": len(members),
        "first": min(stamps).isoformat() if stamps else None,
        "last": max(stamps).isoformat() if stamps else None,
        "unique_days": len(days),
        "utc_hours": dict(sorted(hours.items())),
        "frames_per_day": {f"{k}_frames": v for k, v in sorted(per_day.items())},
    }


def main() -> None:
    archive = DEFAULT_ARCHIVE
    if not archive.exists():
        raise SystemExit(f"archive not found: {archive}")

    print(f"archive : {archive}")
    print(f"size    : {archive.stat().st_size / 2**30:.2f} GiB\n")

    with zipfile.ZipFile(archive) as z:
        total = sum(1 for n in z.namelist() if n.endswith(".png"))

    rows = [describe(label, list_frames(archive, label)) for label in SPLIT_MARKERS]
    width = max(len(r["split"]) for r in rows)

    print(f"{'split':<{width}} | {'frames':>7} | {'first frame':<20} | {'last frame':<20} | {'days':>5}")
    print("-" * (width + 66))
    for r in rows:
        print(f"{r['split']:<{width}} | {r['frames']:>7} | {str(r['first']):<20} | "
              f"{str(r['last']):<20} | {r['unique_days']:>5}")
    print(f"{'TOTAL png':<{width}} | {total:>7}")

    print("\nper-day frame distribution")
    for r in rows:
        print(f"  {r['split']:<12} {r['frames_per_day']}   hours: {r['utc_hours']}")

    raw, seg = rows[0], rows[1]["frames"] + rows[2]["frames"]
    print(f"\nsegmented coverage : {seg} of {raw['frames']} raw frames "
          f"({raw['frames'] - seg} not segmented)")

    print("\ndecode check (this is what the old report called 'transmission dropouts')")
    bad = decode_errors(archive, list_frames(archive, "raw"))
    if bad:
        for b in bad:
            print(f"  CORRUPT  {b}")
    else:
        print("  none")
    print(f"  total corrupt: {len(bad)}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    import json
    (OUTPUT_DIR / "dataset_audit.json").write_text(json.dumps(
        {"archive": str(archive), "total_png": total, "splits": rows,
         "segmented_total": seg, "raw_total": raw["frames"],
         "not_segmented": raw["frames"] - seg, "corrupt_files": bad}, indent=2))
    print(f"\nwrote {OUTPUT_DIR / 'dataset_audit.json'}")


if __name__ == "__main__":
    main()
