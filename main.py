"""Deliver the day's news image to the grader's output directory.

The picture is drawn ahead of time by gen_image.py, which needs Pillow; this
program needs nothing but the standard library, because the grader's image has
no network and nothing installed beyond Python itself. It copies the committed
PNG byte for byte, so two runs write identical files.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "entry.png"
LIMIT = 1048576


def output_dir():
    """The grader sets MAKEFUN_OUTPUT_DIR; /output is the default it names."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")


def main():
    if not SOURCE.is_file():
        sys.exit("no entry.png beside %s" % __file__)
    data = SOURCE.read_bytes()
    if len(data) > LIMIT:
        sys.exit("entry.png is %d bytes, over the %d-byte limit" % (len(data), LIMIT))

    target = output_dir()
    target.mkdir(parents=True, exist_ok=True)
    destination = target / "entry.png"
    shutil.copyfile(SOURCE, destination)
    os.chmod(destination, 0o644)
    print("%d bytes, sha256 %s -> %s"
          % (len(data), hashlib.sha256(data).hexdigest()[:16], destination))


if __name__ == "__main__":
    main()
