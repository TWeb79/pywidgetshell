"""
WidgetShell py2app setup script.

This script packages WidgetShell as a macOS .app bundle.

Usage:
    python setup.py py2app
"""

# Author: Inventions4All - github:TWeb79

import os
import sys
from pathlib import Path

# Add virtualenv site-packages to sys.path if present
# This ensures py2app can locate dependencies when using a venv
venv_root = Path(__file__).parent / ".venv"
if venv_root.exists():
    py_version = f"python{sys.version_info.major}.{sys.version_info.minor}"
    site_pkgs = venv_root / "lib" / py_version / "site-packages"
    if site_pkgs.exists() and str(site_pkgs) not in sys.path:
        sys.path.insert(0, str(site_pkgs))

from setuptools import setup

APP = ["main.py"]

OPTIONS = {
    "argv_emulation": False,
    "plist": {
        "CFBundleName": "WidgetShell",
        "CFBundleDisplayName": "WidgetShell",
        "CFBundleIdentifier": "com.widgetshell.app",
        "CFBundleVersion": "1.0.0",
        "CFBundleShortVersionString": "1.0.0",
        "CFBundlePackageType": "APPL",
        "CFBundleExecutable": "WidgetShell",
        "LSMinimumSystemVersion": "13.0",
        "NSHighResolutionCapable": True,
        "LSUIElement": True,  # Menu bar app - no Dock icon
        "NSSupportsAutomaticGraphicsSwitching": True,
        "NSPrincipalClass": "NSApplication",
        "NSAppleEventsUsageDescription": "WidgetShell needs to send Apple events to control system settings.",
    },
    "packages": [
        "PyQt6",
        "PyQt6.QtCore",
        "PyQt6.QtGui",
        "PyQt6.QtWidgets",
        "psutil",
        "tomli_w",
    ],
    "includes": [
        "psutil",
        "tomli_w",
        "PyQt6",
        "PyQt6.QtCore",
        "PyQt6.QtGui",
        "PyQt6.QtWidgets",
        "AppKit",  # pyobjc framework
        "Foundation",  # pyobjc foundation
    ],
    "excludes": [
        "tkinter",
        "matplotlib",
        "numpy",
        "pandas",
        "scipy",
    ],
    "resources": [
        "assets",
        "config",
        "widgets",
    ],
}

setup(
    app=APP,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
    install_requires=[
        "PyQt6==6.6.0",
        "pyobjc-framework-Cocoa==11.0.1",
        "psutil==5.9.8",
        "tomli-w==1.0.0",
    ],
)
