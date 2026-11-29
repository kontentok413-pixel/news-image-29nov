#!/usr/bin/env python3
"""Entrypoint: copy entry.png to the output directory.

Validates the image first (PNG magic, IHDR size 1024x1024, 1 MiB cap),
then copies it to $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).
Standard library only; no network; deterministic.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1_048_576


def fail(message):
    print(f"main.py: {message}", file=sys.stderr)
    sys.exit(1)


def validate(path):
    with open(path, "rb") as handle:
        head = handle.read(33)
        handle.seek(-12, os.SEEK_END)
        tail = handle.read(12)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        fail("entry.png is not a PNG file")
    if head[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk")
    if tail[4:8] != b"IEND":
        fail("entry.png is truncated (no IEND trailer)")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (1024, 1024):
        fail(f"entry.png is {width}x{height}, expected 1024x1024")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        fail(f"entry.png is {size} bytes, over the 1 MiB cap")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    validate(SRC)
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dest)
    print(f"wrote {dest} ({os.path.getsize(dest)} bytes)")


if __name__ == "__main__":
    main()
