from pathlib import Path

import pytest

from app.ingestion.normalizer import check_legibility

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "legibility"
EXPECTATIONS = {
    "accept_sharp": (True, None),
    "reject_blurry": (False, "too_blurry"),
    "reject_lowres": (False, "low_resolution"),
    "reject_blank": (False, "too_blurry"),
}


def fixture_cases():
    cases = []
    for path in sorted(FIXTURE_DIR.glob("*.png")):
        for prefix, expected in EXPECTATIONS.items():
            if path.name.startswith(prefix):
                cases.append((path, expected))
                break
    return cases


@pytest.mark.parametrize(("path", "expected"), fixture_cases(), ids=lambda x: x.name if isinstance(x, Path) else str(x))
def test_legibility_gate_fixture_classification(path, expected):
    assert check_legibility(path.read_bytes()) == expected


def test_fixture_set_is_complete():
    paths = list(FIXTURE_DIR.glob("*.png"))
    assert len(paths) == 12
    assert len(fixture_cases()) == 12
