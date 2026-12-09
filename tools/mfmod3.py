#!/usr/bin/env python3
"""Compatibility entry point. New mod packages use the canonical tools.mfmod module."""
try:
    from tools.mfmod import *  # noqa: F401,F403
except ModuleNotFoundError:
    # Supports direct execution as: python tools/mfmod3.py ...
    from mfmod import *  # noqa: F401,F403


if __name__ == "__main__":
    raise SystemExit(main())
