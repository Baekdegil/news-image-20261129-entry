"""Entrypoint for the 29 November 2026 world-news front page.

Renders the poster with make_image.py and writes it as entry.png into
the output directory. The grader (and the kit's convention) names that
directory with MAKEFUN_OUTPUT_DIR; without it we use /output when it
exists, and fall back to a local out/ folder for a manual run.

Deterministic: the poster depends only on the files in this repository,
so two runs write identical bytes.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import make_image  # noqa: E402


def output_dir():
    """Where entry.png goes, following the harness convention."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return Path(env_dir)
    if Path("/output").is_dir():
        return Path("/output")
    return HERE / "out"


def main():
    target = output_dir() / "entry.png"
    make_image.render(target)
    print("wrote %s (%d bytes)" % (target, target.stat().st_size))


if __name__ == "__main__":
    main()
