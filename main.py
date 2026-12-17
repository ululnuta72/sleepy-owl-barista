"""Deliver the sleepy-owl-barista picture to the grader.

The entry is the PNG beside this script: a tiny sleepy owl barista
pouring steamed milk into a mug to reveal a crooked latte-art heart.
The script checks the file is a whole 1024x1024 PNG inside the size
limit, then copies it byte for byte into the output folder, so both
grader runs produce the identical image.
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGE = ROOT / "entry.png"
BYTE_LIMIT = 1_048_576
SIDE = 1024
SIGNATURE = b"\x89PNG\r\n\x1a\n"
TRAILER = b"IEND\xaeB`\x82"


def complain(message):
    print("entry.png:", message, file=sys.stderr)
    return 1


def validate(blob):
    if blob[:8] != SIGNATURE:
        return "does not start with the PNG signature"
    if blob[12:16] != b"IHDR":
        return "first chunk is not IHDR"
    wide = int.from_bytes(blob[16:20], "big")
    tall = int.from_bytes(blob[20:24], "big")
    if wide != SIDE or tall != SIDE:
        return f"measures {wide}x{tall}, not {SIDE}x{SIDE}"
    if blob[-8:] != TRAILER:
        return "does not end with the IEND chunk"
    if len(blob) > BYTE_LIMIT:
        return f"weighs {len(blob)} bytes, limit is {BYTE_LIMIT}"
    return None


def main():
    blob = IMAGE.read_bytes()
    error = validate(blob)
    if error:
        return complain(error)
    destination = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination.mkdir(parents=True, exist_ok=True)
    written = destination / "entry.png"
    written.write_bytes(blob)
    if written.read_bytes() != blob:
        return complain("copy on disk does not match the source")
    print(f"crooked heart served: wrote {written} ({len(blob)} bytes, {SIDE}x{SIDE})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
