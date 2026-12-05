#!/usr/bin/env python3
"""Download pinned official OStore/appscmd assets; never execute or install."""

import hashlib
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen


def main() -> None:
    root = Path(__file__).resolve().parent
    manifest = json.loads((root / "files-manifest.json").read_text())
    destination = root / "downloads"
    destination.mkdir(exist_ok=True)
    for item in manifest["assets"]:
        name = item["name"]
        if Path(name).name != name or name not in {"appscmd", "ostore.zip"}:
            raise ValueError("Unexpected asset filename")
        url = item["url"]
        prefix = "https://github.com/gogogoghost/"
        if not url.startswith(prefix) or "/releases/download/" not in url:
            raise ValueError("Unexpected download origin")
        path = destination / name
        if path.exists() or path.is_symlink():
            raise FileExistsError(f"Refusing to overwrite {name}")
        request = Request(url, headers={"User-Agent": "TCL-Flip-Pro-documentation"})
        with urlopen(request, timeout=60) as response:
            data = response.read(item["bytes"] + 1)
        if len(data) != item["bytes"]:
            raise ValueError(f"Size mismatch: {name}")
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {name}")
        with path.open("xb") as output:
            output.write(data)
        print(f"Verified {name} ({item['version']})")
    print("Downloads only. No device was connected, modified, or installed to.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Error: {error}")
