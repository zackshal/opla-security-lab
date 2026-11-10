#!/usr/bin/env python3
"""Compatibility wrapper for the existing-runtime dashboard tunnel."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    import os, subprocess, sys
    return subprocess.call([sys.executable, str(ROOT / "bin/opla-runtime.py"), "dashboard"], env=os.environ)


if __name__ == "__main__":
    raise SystemExit(main())
