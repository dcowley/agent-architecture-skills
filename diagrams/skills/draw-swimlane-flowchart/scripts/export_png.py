#!/usr/bin/env python3
"""Export a .drawio diagram to PNG with the draw.io desktop CLI for visual inspection.

Finds the CLI via $DRAWIO_CLI, PATH (drawio, draw.io) or the default install
locations on macOS and Windows. Prints the PNG path on stdout.

Exit codes: 0 = exported, 2 = usage or file error, 3 = draw.io CLI not found,
4 = export failed.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CANDIDATES = [
    "/Applications/draw.io.app/Contents/MacOS/draw.io",
    r"C:\Program Files\draw.io\draw.io.exe",
    "/opt/drawio/drawio",
    "/snap/bin/drawio",
]


def find_cli() -> str | None:
    env = os.environ.get("DRAWIO_CLI")
    if env:
        return env
    for name in ("drawio", "draw.io"):
        found = shutil.which(name)
        if found:
            return found
    return next((c for c in CANDIDATES if Path(c).exists()), None)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export a .drawio diagram to PNG for visual inspection.",
        epilog="Exit codes: 0 exported, 2 usage/file error, 3 draw.io CLI not found, 4 export failed.\n"
        "Example: python3 scripts/export_png.py diagram.drawio --scale 2",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("file", type=Path, help="path to the .drawio file")
    parser.add_argument("-o", "--output", type=Path, help="PNG path (default: <temp dir>/<name>.png, keeping the repo clean)")
    parser.add_argument("-s", "--scale", type=float, default=2.0, help="export scale (default: 2)")
    args = parser.parse_args()

    if not args.file.is_file():
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 2
    cli = find_cli()
    if cli is None:
        print(
            "Error: draw.io CLI not found. Install draw.io desktop or set DRAWIO_CLI to its executable. "
            "Skip the visual check and tell the user it was not performed.",
            file=sys.stderr,
        )
        return 3
    output = args.output or Path(tempfile.gettempdir()) / f"{args.file.stem}.png"
    cmd = [cli, "-x", "-f", "png", "-s", str(args.scale), "-o", str(output), str(args.file)]
    if sys.platform.startswith("linux"):
        cmd.insert(1, "--no-sandbox")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"Error: draw.io export failed: {exc}", file=sys.stderr)
        return 4
    if result.returncode != 0 or not output.is_file():
        print(
            f"Error: draw.io export failed (exit {result.returncode}). On headless Linux run it under xvfb-run.\n"
            f"{result.stderr.strip()}",
            file=sys.stderr,
        )
        return 4
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
