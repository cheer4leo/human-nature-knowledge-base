#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str]) -> None:
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def main() -> None:
    run([sys.executable, "scripts/generate_drafts.py"])
    run([sys.executable, "scripts/generate_discovery.py"])
    print("OK: bootstrapped English-primary dual-audience drafts and discovery files")


if __name__ == "__main__":
    main()
