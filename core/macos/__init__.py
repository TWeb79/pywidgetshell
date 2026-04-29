"""macOS-specific integration modules."""

# Author: Inventions4All - github:TWeb79

from .appearance import MacOSAppearance
from .menubar import MenuBarExtra
from .vibrancy import apply_vibrancy
from .window_chrome import configure_window_chrome

__all__ = [
    "MacOSAppearance",
    "MenuBarExtra",
    "apply_vibrancy",
    "configure_window_chrome",
]