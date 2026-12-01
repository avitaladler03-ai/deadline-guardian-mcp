"""Only reviewed (clean or redacted) screenshots may be in the repository (NFR-1, D-30).

Every PNG in screenshots/ must be listed in screenshots/REVIEWED.sha256 with the same SHA-256.
A new screenshot, or an unredacted original copied back, fails until it is reviewed and listed.
"""

import hashlib
from pathlib import Path

SHOTS = Path(__file__).resolve().parents[1] / "screenshots"


def reviewed() -> dict[str, tuple[str, str]]:
    rows = {}
    for line in (SHOTS / "REVIEWED.sha256").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            digest, name, review = line.split()
            rows[name] = (digest, review)
    return rows


def test_every_screenshot_is_reviewed_and_unchanged():
    listed = reviewed()
    for png in sorted(SHOTS.glob("*.png")):
        assert png.name in listed, f"{png.name} is not reviewed - redact and list it first"
        digest = hashlib.sha256(png.read_bytes()).hexdigest()
        assert digest == listed[png.name][0], f"{png.name} differs from its reviewed version"


def test_redacted_screenshots_carry_no_text_metadata():
    for name, (_, review) in reviewed().items():
        data = (SHOTS / name).read_bytes()
        if review == "redacted":
            assert not any(tag in data for tag in (b"tEXt", b"iTXt", b"zTXt", b"eXIf"))
