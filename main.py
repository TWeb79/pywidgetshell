#!/usr/bin/env python3
"""
WidgetShell - macOS Native Widget Container

A professional macOS desktop widget container application that provides
a reusable host framework for independent Python-logic widgets.

Usage:
    python main.py

For py2app packaging:
    python setup.py py2app
"""

# Author: Inventions4All - github:TWeb79

import logging
import sys
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.app import run_app


def main():
    """Main entry point for WidgetShell."""
    return run_app()


if __name__ == "__main__":
    sys.exit(main())