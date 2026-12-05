#!/usr/bin/env python3
"""Create an offline AT-tag copy of a backed-up TCL 4056L video config.

Does not connect to a device or write through DIAG. Restore using your own
untouched original file, not an image from another handset.
"""

import argparse
import hashlib
from pathlib import Path


def patch(data: bytes) -> bytes:
    if len(data) != 1024 or data[0] != 1:
        raise ValueError("Expected a 1024-byte version-1 IMSVideoDynamicConfig")
    expected = b"video".ljust(128, b"\0")
    if data[1:129] != expected:
        raise ValueError("Expected the original NUL-padded video field at offset 1")
    result = bytearray(data)
    result[1:129] = b'description="AT"'.ljust(128, b"\0")
    if result[:1] != data[:1] or result[129:] != data[129:]:
        raise ValueError("Unexpected change outside the tag field")
    return bytes(result)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = patch(args.original.read_bytes())
        # Exclusive creation also prevents overwriting the input or a symlink.
        with args.output.open("xb") as destination:
            destination.write(result)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")
    print("Created offline AT-tag copy; device has not been changed.")
    print("SHA-256:", hashlib.sha256(result).hexdigest())


if __name__ == "__main__":
    main()
