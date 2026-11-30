#!/usr/bin/env python3
"""Entry program for news-image-20261129 (Python 3.13, standard library
only). Copies the poster beside this file to the output directory:
``/output/entry.png`` in the grader container, or whatever
``MAKEFUN_OUTPUT_DIR`` names when run locally:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

The poster is a PNG of at most 1 MiB and 1024 by 1024 pixels. This
program only copies bytes; the poster itself is drawn by make_image.py
from the saved scene art in art/. It refuses to finish silently when
the picture is past the gate limits, so a local run shows it first.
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
    with open(dst, "rb") as fh:
        dims = picture_size(fh.read(65536))
    print("copied entry.png (%d bytes, %dx%d) to %s"
          % (os.path.getsize(dst), dims[0], dims[1], dst))


def gate_problems(path):
    """Each gate limit the picture at path is past, or [] when it is
    within them: a PNG or JPEG of at most 1 MiB and 1024 by 1024."""
    found = []
    with open(path, "rb") as fh:
        head = fh.read(65536)
        size = os.path.getsize(path)
    if size > 1048576:
        found.append("picture cap: entry.png is %d bytes (max 1048576)"
                     % size)
    dims = picture_size(head)
    if dims is None:
        found.append("picture: entry.png is neither a PNG nor a JPEG")
    elif dims[0] > 1024 or dims[1] > 1024:
        found.append("picture cap: entry.png is %dx%d pixels (max "
                     "1024x1024)" % dims)
    return found


def picture_size(head):
    """Width and height from a PNG IHDR or a JPEG frame header."""
    png_magic = b"\x89PNG\r\n\x1a\n"
    if head[:8] == png_magic and head[12:16] == b"IHDR":
        w = int.from_bytes(head[16:20], "big")
        h = int.from_bytes(head[20:24], "big")
        return (w, h)
    if len(head) >= 3 and head[0] == 0xFF and head[1] == 0xD8:
        # JPEG: walk the segments to the first frame header (SOF).
        at = 2
        while at + 9 <= len(head) and head[at] == 0xFF:
            marker = head[at + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                at += 2
                continue
            seg_len = int.from_bytes(head[at + 2:at + 4], "big")
            if marker not in (0xC4, 0xC8, 0xCC) and 0xC0 <= marker <= 0xCF:
                h = int.from_bytes(head[at + 5:at + 7], "big")
                w = int.from_bytes(head[at + 7:at + 9], "big")
                return (w, h)
            at += 2 + seg_len
        return None
    return None


if __name__ == "__main__":
    main()
