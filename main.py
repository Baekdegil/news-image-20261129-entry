#!/usr/bin/env python3
"""Run the 29 November 2026 front-page entry (v2).

The poster is already drawn: make_image.py built entry.png at build
time from the scene art in art/. This program only moves those bytes
to the output folder, so it needs nothing but the standard library
and always writes the same file.

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Without MAKEFUN_OUTPUT_DIR it writes to /output, which is where the
grader looks. Before finishing it checks the copy against the
competition's limits (PNG, at most 1024x1024, at most 1 MiB) and
fails loudly if any of them is broken.
"""

import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("entry failed: " + message, file=sys.stderr)
    sys.exit(1)


def check_png(path):
    """Read the PNG header and return (width, height), or fail."""
    try:
        with open(path, "rb") as handle:
            head = handle.read(33)
    except OSError as exc:
        fail("cannot read %s (%s)" % (path, exc))
    if len(head) < 33 or head[:8] != PNG_MAGIC or head[12:16] != b"IHDR":
        fail("%s is not a PNG file" % path)
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    return width, height


def copy_poster():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        fail("entry.png is missing beside main.py")
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    shutil.copyfile(source, target)
    size = target.stat().st_size
    if size > MAX_BYTES:
        fail("entry.png is %d bytes, over the %d-byte cap" % (size, MAX_BYTES))
    width, height = check_png(target)
    if width > MAX_SIDE or height > MAX_SIDE:
        fail("entry.png is %dx%d, over the %d-pixel cap"
             % (width, height, MAX_SIDE))
    print("entry.png copied: %d bytes, %dx%d -> %s"
          % (size, width, height, target))


if __name__ == "__main__":
    copy_poster()
