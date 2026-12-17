#!/usr/bin/env python3
"""Write the bundled entry image to the output location.

The image ships beside this script as entry.png. Running the program
copies those exact bytes to /output/entry.png (or to OUTPUT_PATH when
that environment variable is set, which is handy for local testing).
Only the Python standard library is used, and the copy is verified
against the PNG header before anything is written.
"""

import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024


def png_dimensions(data):
    """Return (width, height) read from the IHDR chunk of a PNG."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with a PNG signature")
    # Bytes 8-11 are the IHDR length, 12-15 the chunk type, then the
    # width and height follow as big-endian 32-bit integers.
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        raise SystemExit(f"missing bundled image: {source}")
    data = source.read_bytes()
    if not data.rstrip().endswith(b"IEND\xaeB`\x82"):
        raise SystemExit("entry.png looks truncated: no IEND trailer")

    width, height = png_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.png is {len(data)} bytes, over the 1 MiB cap")

    destination = Path(os.environ.get("OUTPUT_PATH", "/output/entry.png"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    print(f"wrote {destination} ({width}x{height}, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
