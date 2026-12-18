"""Entry point for GestureOS."""

from __future__ import annotations

import sys

from app.application import run_app


if __name__ == "__main__":
    sys.exit(run_app())
