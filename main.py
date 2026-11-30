#!/usr/bin/env python3
"""Entry program for the 29 November 2026 front page.

Copies the finished poster beside this file to the output directory:
``/output/entry.png`` in the grader, or whatever ``MAKEFUN_OUTPUT_DIR``
names on a manual run:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

The poster itself is drawn at build time by make_image.py from the
saved scene art in art/; this program only copies bytes, so it needs
nothing but the standard library and writes the same bytes on every run.
The picture is a PNG of at most 1 MiB and 1024 by 1024 pixels.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    problems = gate_problems(dst)
    if problems:
        for line in problems:
            print(line, file=sys.stderr)
        sys.exit(1)
    print("copied entry.png (%d bytes) to %s"
          % (os.path.getsize(dst), dst))


def gate_problems(path):
    """Each gate limit the picture at path is past, or [] when it is fine."""
    found = []
    size = os.path.getsize(path)
    if size > 1048576:
        found.append("picture cap: entry.png is %d bytes (max 1048576)"
                     % size)
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        found.append("picture: entry.png is not a PNG")
    else:
        w = int.from_bytes(head[16:20], "big")
        h = int.from_bytes(head[20:24], "big")
        if w > 1024 or h > 1024:
            found.append("picture cap: entry.png is %dx%d pixels "
                         "(max 1024x1024)" % (w, h))
    return found


if __name__ == "__main__":
    main()
