#!/usr/bin/env python3
"""Report the known bugs kept when each stored review is cut to its first comments."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bench.runner.top_comments import main

if __name__ == "__main__":
    sys.exit(main())
