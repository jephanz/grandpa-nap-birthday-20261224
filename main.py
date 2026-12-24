"""Grandpa Napping Through His Own Birthday Surprise.

Entry program for the make.fun one-image competition. It copies the
bundled artwork (entry-image.png, sitting beside this file) to the
output location the grader reads: /output/entry.png.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_IMAGE = os.path.join(HERE, "entry-image.png")
OUTPUT_DIR = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
OUTPUT_IMAGE = os.path.join(OUTPUT_DIR, "entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # the gate allows at most 1 MiB
MAX_SIDE = 1024  # ... and at most 1024 by 1024 pixels


def png_dimensions(path):
    """Read (width, height) from the PNG IHDR chunk, stdlib only."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        return None
    if header[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main() -> int:
    if not os.path.isfile(SOURCE_IMAGE):
        print(f"missing bundled image: {SOURCE_IMAGE}", file=sys.stderr)
        return 1

    dimensions = png_dimensions(SOURCE_IMAGE)
    if dimensions is None:
        print("bundled image is not a PNG", file=sys.stderr)
        return 1
    width, height = dimensions
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"bundled image is {width}x{height}, over the "
              f"{MAX_SIDE}x{MAX_SIDE} gate", file=sys.stderr)
        return 1

    with open(SOURCE_IMAGE, "rb") as handle:
        payload = handle.read()
    if len(payload) > MAX_BYTES:
        print(f"bundled image is {len(payload)} bytes, over the "
              "1 MiB gate", file=sys.stderr)
        return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Write to a sibling temp file, then rename, so the grader never
    # sees a half-written entry.png.
    temp_path = OUTPUT_IMAGE + ".tmp"
    with open(temp_path, "wb") as handle:
        handle.write(payload)
    os.replace(temp_path, OUTPUT_IMAGE)

    if os.path.getsize(OUTPUT_IMAGE) != len(payload):
        print("output size mismatch after write", file=sys.stderr)
        return 1
    print(f"wrote {OUTPUT_IMAGE} ({width}x{height}, "
          f"{len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
