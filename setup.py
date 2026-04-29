"""
WidgetShell py2app setup script.

This script packages WidgetShell as a macOS .app bundle.

Usage:
    python setup.py py2app
"""

# Author: Inventions4All - github:TWeb79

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
)
