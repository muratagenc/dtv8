#!/usr/bin/env python3
"""dtv8 entry point:  python3 dtv8.py [project] [--ask @brief.md ...]   or   dtv8 metrics
Symlink-safe: works when linked as ~/.local/bin/dtv8."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

from dtv8.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
