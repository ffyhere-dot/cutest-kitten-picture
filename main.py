"""Publish the kitten picture entry.

Reads the bundled ``entry.png`` that ships in this repository, checks that
it is a complete PNG file, and places a byte-identical copy at
``<output>/entry.png`` where the judges look for it.

Only the Python 3 standard library is used. No network access, no image
libraries, no third-party packages.
"""

import hashlib
import os
import shutil
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
# The last eight bytes of every well-formed PNG: the ASCII letters IEND
# followed by the chunk's fixed CRC.
IEND_TAIL = b"IEND" + bytes([0xAE, 0x42, 0x60, 0x82])
SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"


def source_path():
    """Path of the picture shipped alongside this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def output_dir():
    """Where the judges expect the entry (env override wins)."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def check_png(path):
    """Raise unless *path* holds a structurally complete PNG image."""
    with open(path, "rb") as handle:
        blob = handle.read()
    if len(blob) < 16:
        raise ValueError("entry.png is too short to be a PNG file")
    if blob[:8] != PNG_MAGIC:
        raise ValueError("entry.png does not start with the PNG signature")
    if blob.rstrip(b"\x00")[-8:] != IEND_TAIL:
        raise ValueError("entry.png is missing its terminating IEND chunk")
    return blob


def main():
    src = source_path()
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    dest = os.path.join(out, DEST_NAME)

    original = check_png(src)
    shutil.copyfile(src, dest)
    os.chmod(dest, 0o644)

    with open(dest, "rb") as handle:
        written = handle.read()
    if written != original:
        raise ValueError("copied file differs from the bundled picture")
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(original).hexdigest():
        raise ValueError("checksum mismatch after copying")

    print("entry.png verified: %d bytes, PNG complete" % len(original))
    print("wrote %s" % dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
