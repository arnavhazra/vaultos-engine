"""Measure the legibility-gate fixture rejection rate."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from app.ingestion.normalizer import check_legibility

FIXTURE_DIR = Path(__file__).parents[1] / "tests" / "fixtures" / "legibility"


def main() -> None:
    rows = []
    for path in sorted(FIXTURE_DIR.glob("*.png")):
        accepted, reason = check_legibility(path.read_bytes())
        rows.append((path.name, accepted, reason))
    rejected = sum(not accepted for _, accepted, _ in rows)
    total = len(rows)
    for name, accepted, reason in rows:
        print(f"{name}: {'accept' if accepted else 'reject'} {reason or ''}".rstrip())
    print(f"rejection_rate={rejected / total:.0%} ({rejected}/{total})")


if __name__ == "__main__":
    main()
