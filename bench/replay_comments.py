#!/usr/bin/env python3
"""Replay delivery rules against stored, already judged benchmark comments."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bench.runner.comment_replay import main

if __name__ == "__main__":
    sys.exit(main())
