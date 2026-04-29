"""Theme management with macOS-native design tokens and QSS stylesheet."""

# Author: Inventions4All - github:TWeb79

from typing import Optional

from .theme_styles import BASE_QSS


# Design tokens for dark mode
DARK_TOKENS = {
    "--bg-primary": "#1c1c1e",
    "--bg-secondary": "#2c2c2e",
    "--bg-card": "rgba(44, 44, 46, 0.85)",
    "--bg-sidebar": "rgba(30, 30, 32, 0.95)",
    "--border": "rgba(255, 255, 255, 0.1)",
    "--border-strong": "rgba(255, 255, 255, 0.2)",
    "--accent": "#0a84ff",
    "--accent-green": "#30d158",
    "--accent-red": "#ff453a",
    "--accent-yellow": "#ffd60a",
    "--accent-orange": "#ff9f0a",
    "--accent-purple": "#bf5af2",
    "--text-primary": "rgba(255, 255, 255, 0.9)",
    "--text-secondary": "rgba(255, 255, 255, 0.5)",
    "--text-tertiary": "rgba(255, 255, 255, 0.3)",
    "--text-inverse": "rgba(0, 0, 0, 0.9)",
    "--shadow": "rgba(0, 0, 0, 0.3)",
    "--scrollbar-track": "rgba(255, 255, 255, 0.05)",
    "--scrollbar-thumb": "rgba(255, 255, 255, 0.2)",
    "--scrollbar-thumb-hover": "rgba(255, 255, 255, 0.3)",
    "--selection-bg": "rgba(10, 132, 255, 0.3)",
    "--selection-border": "#0a84ff",
}

# Design tokens for light mode
LIGHT_TOKENS = {
    "--bg-primary": "#f2f2f7",
    "--bg-secondary": "#ffffff",
    "--bg-card": "rgba(255, 255, 255, 0.8)",
    "--bg-sidebar": "rgba(245, 245, 245, 0.95)",
    "--border": "rgba(0, 0, 0, 0.08)",
    "--border-strong": "rgba(0, 0, 0, 0.15)",
    "--accent": "#007aff",
    "--accent-green": "#34c759",
    "--accent-red": "#ff3b30",
    "--accent-yellow": "#ffcc00",
    "--accent-orange": "#ff9500",
    "--accent-purple": "#af52de",
    "--text-primary": "rgba(0, 0, 0, 0.9)",
    "--text-secondary": "rgba(0, 0, 0, 0.45)",
    "--text-tertiary": "rgba(0, 0, 0, 0.3)",
    "--text-inverse": "rgba(255, 255, 255, 0.95)",
    "--shadow": "rgba(0, 0, 0, 0.1)",
    "--scrollbar-track": "rgba(0, 0, 0, 0.05)",
    "--scrollbar-thumb": "rgba(0, 0, 0, 0.2)",
    "--scrollbar-thumb-hover": "rgba(0, 0, 0, 0.3)",
    "--selection-bg": "rgba(0, 122, 255, 0.2)",
    "--selection-border": "#007aff",
}


def get_tokens(is_dark: bool) -> dict[str, str]:
    """Get design tokens for the current appearance mode."""
    return DARK_TOKENS if is_dark else LIGHT_TOKENS


def format_tokens(tokens: dict[str, str]) -> str:
    """Format tokens as CSS custom properties."""
    lines = [":root {"]
    for key, value in tokens.items():
        lines.append(f"    {key}: {value};")
    lines.append("}")
    return "\n".join(lines)


class ThemeManager:
    """Manages application theming with macOS design tokens."""
    
    def __init__(self):
        self._is_dark = True
        self._tokens = DARK_TOKENS.copy()
        self._stylesheet = ""
        self._update_stylesheet()
    
    def set_dark_mode(self, is_dark: bool) -> None:
        """Set the appearance mode."""
        if self._is_dark != is_dark:
            self._is_dark = is_dark
            self._tokens = get_tokens(is_dark)
            self._update_stylesheet()
    
    def is_dark_mode(self) -> bool:
        """Check if dark mode is active."""
        return self._is_dark
    
    def get_tokens(self) -> dict[str, str]:
        """Get the current design tokens."""
        return self._tokens.copy()
    
    def get_token(self, name: str, default: str = "") -> str:
        """Get a specific token value."""
        return self._tokens.get(name, default)
    
    def get_stylesheet(self) -> str:
        """Get the complete stylesheet."""
        return self._stylesheet
    
    def _update_stylesheet(self) -> None:
        """Regenerate the complete stylesheet."""
        tokens_css = format_tokens(self._tokens)
        self._stylesheet = f"{tokens_css}\n{BASE_QSS}"
    
    def get_color(self, name: str) -> str:
        """Get a color value by name."""
        return self._tokens.get(f"--{name}", "#000000")
    
    def get_font_family(self, style: str = "text") -> str:
        """Get the appropriate font family."""
        if style == "mono":
            return '"SF Mono", "Menlo", "Monaco", monospace'
        return '".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif'
    
    def get_font_size(self, style: str = "text") -> int:
        """Get the appropriate font size."""
        sizes = {
            "small": 11,
            "text": 13,
            "body": 14,
            "title": 16,
            "heading": 18,
            "large": 20,
            "display": 24,
        }
        return sizes.get(style, 13)


# Global theme manager instance
_global_theme_manager: Optional[ThemeManager] = None


def get_theme_manager() -> ThemeManager:
    """Get the global theme manager instance."""
    global _global_theme_manager
    if _global_theme_manager is None:
        _global_theme_manager = ThemeManager()
    return _global_theme_manager


def set_theme_manager(manager: ThemeManager) -> None:
    """Set the global theme manager instance."""
    global _global_theme_manager
    _global_theme_manager = manager