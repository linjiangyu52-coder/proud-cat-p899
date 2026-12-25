#!/usr/bin/env python3
"""Entry for Proud Cat, Obvious Crime Scene: Wordless Picture Contest.

The artwork is a single wordless illustration: a smug orange tabby sits
bolt upright in a sunbeam, one paw resting possessively on the terracotta
flowerpot it has just overturned, a leaf on its head like a crown, and a
trail of soil paw prints leading straight back to its dirty paw.

This program validates artwork.jpg against the contest gate (a whole
JPEG, exactly 1024x1024, at most 1 MiB) using only the standard library,
then writes it to /output/entry.png for the judge.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "artwork.jpg")
# The judge reads /output/entry.png; ENTRY_OUTPUT only exists so the
# entry can be smoke-tested on a machine without a writable /output.
DESTINATION = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_dimensions(data):
    """Return (width, height) parsed from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("artwork.jpg does not start with a JPEG signature")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"expected a JPEG marker at byte {pos}")
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame segment found; the JPEG is truncated")


def validate(path):
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork is {len(data)} bytes, over the 1 MiB cap")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("artwork.jpg does not end with a JPEG end marker")
    size = jpeg_dimensions(data)
    if size != EXPECTED:
        raise ValueError(f"artwork is {size[0]}x{size[1]}, expected 1024x1024")
    return len(data), size


def digest(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def main():
    byte_count, (width, height) = validate(SOURCE)
    parent = os.path.dirname(os.path.abspath(DESTINATION))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(SOURCE, DESTINATION)
    if digest(SOURCE) != digest(DESTINATION):
        raise IOError("the copied entry does not match artwork.jpg byte for byte")
    print(f"wrote {DESTINATION}: {width}x{height} JPEG, {byte_count} bytes, "
          f"sha256 {digest(DESTINATION)[:16]}...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
