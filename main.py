"""Orbit Slurp: Noodle Ring Around the Helmet.

One square picture for the make.fun bounty "Corgi Astronaut Slurping
Ramen in Zero Gravity". The picture ships in this repository as
entry.png (1024x1024): a cheerful corgi in a tiny astronaut spacesuit
with a clear helmet bubble, floating beside a round window over
Earth, holding an instant ramen cup and chopsticks while one escaped
noodle curls in a ring around its helmet like Saturn's ring.

This program copies that fixed picture to /output/entry.png.
Standard library only, no network, no randomness.
"""
import hashlib
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")
FALLBACK_DIR = os.path.join(os.getcwd(), "output")
FALLBACK_OUTPUT = os.path.join(FALLBACK_DIR, "entry.png")
MAX_BYTES = 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_SHA256 = "40a645b1d8eb99a470dbf2024326b6cde6146e7da6e5bd2c72d447e39dcdc389"


def check_png(path: str) -> tuple[int, int, int]:
    """Return (width, height, byte size); raise if the gate would fail.

    The digest pin means any drift from the audited picture fails
    loudly instead of silently submitting a different image, and the
    plain copy makes every run byte-identical.
    """
    with open(path, "rb") as handle:
        head = handle.read(24)
    if len(head) < 24 or head[:8] != PNG_MAGIC:
        raise SystemExit("entry.png is not a whole PNG")
    width, height = struct.unpack(">II", head[16:24])
    size = os.path.getsize(path)
    if (width, height) != (1024, 1024):
        raise SystemExit(f"entry.png is {width}x{height}, gate wants 1024x1024")
    if size > MAX_BYTES:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB gate cap")
    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("entry.png digest drifted from the audited picture")
    return width, height, size


def main():
    width, height, size = check_png(SOURCE)
    target = OUTPUT
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        shutil.copyfile(SOURCE, OUTPUT)
    except OSError as exc:
        print(f"cannot write {OUTPUT!r} ({exc}); falling back to {FALLBACK_OUTPUT!r}")
        os.makedirs(FALLBACK_DIR, exist_ok=True)
        shutil.copyfile(SOURCE, FALLBACK_OUTPUT)
        target = FALLBACK_OUTPUT
    assert check_png(target) == (width, height, size)
    print(f"entry.png: {width}x{height}, {size} bytes, within the 1 MiB cap")


if __name__ == "__main__":
    main()
