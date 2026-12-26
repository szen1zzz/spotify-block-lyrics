#!/usr/bin/python
"""Launch the private, Python version independent application directory."""

import os
import sys
from importlib import import_module

ROOT = "/usr/lib/spotify-block-lyrics"
sys.path.insert(0, ROOT)
os.environ["PYTHONPATH"] = ROOT + (
    os.pathsep + os.environ["PYTHONPATH"] if os.environ.get("PYTHONPATH") else ""
)
raise SystemExit(import_module("spotify_block_lyrics.cli").main())
