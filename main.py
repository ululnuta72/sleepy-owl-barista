"""Hand the entry picture to the grader's output folder.

The PNG beside this script is the entry. Before copying, the script
checks the file really is a complete PNG inside the contest limits,
then writes the same bytes to the output directory, so both grader
runs produce an identical file.
"""

from os import environ
from pathlib import Path
from sys import stderr

HERE = Path(__file__).absolute().parent
PICTURE = HERE / "entry.png"
LIMIT_BYTES = 1_048_576
LIMIT_EDGE = 1024


def reject(message):
    print(message, file=stderr)
    return 1


def main():
    data = PICTURE.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return reject("entry.png: not a PNG")
    if data[12:16] != b"IHDR":
        return reject("entry.png: header chunk missing")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width == 0 or height == 0:
        return reject("entry.png: empty picture")
    if not data.endswith(b"IEND\xaeB`\x82"):
        return reject("entry.png: file is cut short")
    if len(data) > LIMIT_BYTES or width > LIMIT_EDGE or height > LIMIT_EDGE:
        return reject(f"entry.png: {len(data)} bytes at {width}x{height} is over the limit")
    out_dir = Path(environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    if target.read_bytes() != data:
        return reject("entry.png: the copy does not match")
    print(f"wrote {target} ({len(data)} bytes, {width}x{height})")
    return 0


raise SystemExit(main())
