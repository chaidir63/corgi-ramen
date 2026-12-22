#!/usr/bin/env python3
"""Validate and publish the shipped Orbit Slurp entry image."""

import hashlib
import os
import struct
import sys
from pathlib import Path

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
BYTE_CEILING = 1_048_576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PINNED_SHA256 = "40a645b1d8eb99a470dbf2024326b6cde6146e7da6e5bd2c72d447e39dcdc389"
SCRIPT_DIR = Path(__file__).resolve().parent
SHIPPED_IMAGE = SCRIPT_DIR / "entry.png"


class EntryProblem(Exception):
    """The entry image or its published copy failed a contract check."""


def read_checked_png(path: Path) -> bytes:
    try:
        with path.open("rb") as stream:
            raw = stream.read(BYTE_CEILING + 1)
    except OSError as exc:
        raise EntryProblem(f"cannot open {path}: {exc}") from exc

    if len(raw) > BYTE_CEILING:
        try:
            actual_size = path.stat().st_size
        except OSError:
            actual_size = len(raw)
        raise EntryProblem(
            f"{path} is {actual_size} bytes; the limit is {BYTE_CEILING} bytes"
        )
    if not raw.startswith(PNG_SIGNATURE):
        raise EntryProblem(f"{path} does not start with the PNG signature")
    if len(raw) < 24:
        raise EntryProblem(f"{path} is too short to hold a PNG IHDR chunk")

    ihdr_length = struct.unpack(">I", raw[8:12])[0]
    if raw[12:16] != b"IHDR" or ihdr_length != 13:
        raise EntryProblem(f"{path} does not start with a valid 13-byte IHDR chunk")

    width, height = struct.unpack(">II", raw[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        raise EntryProblem(
            f"{path} is {width}x{height}; expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )

    digest = hashlib.sha256(raw).hexdigest()
    if digest != PINNED_SHA256:
        raise EntryProblem(
            f"{path} has SHA-256 {digest}; expected {PINNED_SHA256}"
        )
    return raw


def publish_copy(payload: bytes, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as stream:
        stream.write(payload)


def primary_destination() -> Path:
    base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(base) / "entry.png"


def main() -> int:
    try:
        source_bytes = read_checked_png(SHIPPED_IMAGE)

        primary = primary_destination()
        fallback = Path.cwd() / "output" / "entry.png"
        chosen = primary

        try:
            publish_copy(source_bytes, primary)
        except OSError as exc:
            chosen = fallback
            print(
                f"notice: cannot write {primary} ({exc}); trying {fallback}",
                file=sys.stderr,
            )
            try:
                publish_copy(source_bytes, fallback)
            except OSError as fallback_exc:
                raise EntryProblem(
                    f"cannot write {primary} ({exc}) or fallback "
                    f"{fallback} ({fallback_exc})"
                ) from fallback_exc

        published_bytes = read_checked_png(chosen)
        if published_bytes != source_bytes:
            raise EntryProblem(f"{chosen} differs from the verified source bytes")

        digest = hashlib.sha256(published_bytes).hexdigest()
        print(
            f"Orbit Slurp OK: wrote {chosen} "
            f"({len(published_bytes)} bytes, "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}, sha256 {digest})"
        )
        return 0
    except EntryProblem as exc:
        print(f"entry verification failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
