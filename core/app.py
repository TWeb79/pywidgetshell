"""QApplication integration with macOS."""

# Author: Inventions4All - github:TWeb79

import sys
from typing import Optional
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QTimer

from core.event_bus import EventBus, Events
from core.config_manager import ConfigManager
from core.theme import ThemeManager, get_theme_manager
from core.main_window import MainWindow
from core.macos.appearance import MacOSAppearance
from core.macos.menubar import MenuBarExtra
from core.macos.window_chrome import configure_window_chrome


class WidgetShellApp:
    """
    Main application class for WidgetShell.
    
    Handles:
    - QApplication setup with macOS integration
    - Theme management
    - Menu bar integration
    - Window management
    - Event bus coordination
    """
    
    def __init__(self):
        self._app: Optional[QApplication] = None
        self._event_bus = EventBus()
        self._config_manager = ConfigManager()
        self._theme_manager = get_theme_manager()
        self._appearance: Optional[MacOSAppearance] = None
        self._menubar: Optional[MenuBarExtra] = None
        self._main_window: Optional[MainWindow] = None
        self._is_visible = False
    
    def setup(self) -> None:
        """Set up the application."""
        # Create QApplication
        self._app = QApplication(sys.argv)
        self._app.setApplicationName("WidgetShell")
        self._app.setApplicationVersion("1.0.0")
        self._app.setOrganizationName("WidgetShell")
        
        # Set app attributes for macOS
        self._app.setAttribute(Qt.ApplicationAttribute.AA_MacPluginApplication, True)
        
        # Set up appearance detection
        self._appearance = MacOSAppearance()
        self._appearance.watch_changes(self._on_theme_changed)
        
        # Set initial theme
        is_dark = self._appearance.is_dark_mode()
        self._theme_manager.set_dark_mode(is_dark)
        
        # Apply initial stylesheet
        self._app.setStyleSheet(self._theme_manager.get_stylesheet())
        
        # Create main window
        self._main_window = MainWindow(
            self._event_bus,
            self._config_manager,
            self._theme_manager
        )
        
        # Configure window chrome for macOS
        configure_window_chrome(self._main_window)
        
        # Set up menu bar
        self._menubar = MenuBarExtra(
            on_toggle_window=self._toggle_window,
            on_quit=self._quit
        )
        
        # Set up keyboard shortcuts
        self._setup_shortcuts()
        
        # Set up system event handlers
        self._setup_system_events()
    
    def _setup_shortcuts(self) -> None:
        """Set up keyboard shortcuts."""
        if self._app is None:
            return
        
        # Cmd+W - Hide window
        from PyQt6.QtGui import QKeySequence, QShortcut
        hide_shortcut = QShortcut(QKeySequence("Cmd+W"), self._main_window)
        hide_shortcut.activated.connect(self._hide_window)
        
        # Cmd+, - Preferences
        prefs_shortcut = QShortcut(QKeySequence("Cmd+,"), self._main_window)
        prefs_shortcut.activated.connect(self._show_preferences)
    
    def _setup_system_events(self) -> None:
        """Set up system event handlers."""
        if self._app is None:
            return
        
        # Watch for system wake
        self._appearance.watch_system_events(
            on_wake=self._on_system_wake,
            on_sleep=self._on_system_sleep
        )
    
    def _on_theme_changed(self, is_dark: bool) -> None:
        """Handle theme change."""
        self._theme_manager.set_dark_mode(is_dark)
        
        if self._app is not None:
            self._app.setStyleSheet(self._theme_manager.get_stylesheet())
        
        self._event_bus.publish(Events.THEME_CHANGED, is_dark)
    
    def _on_system_wake(self) -> None:
        """Handle system wake from sleep."""
        self._event_bus.publish(Events.SYSTEM_WAKE, None)
    
    def _on_system_sleep(self) -> None:
        """Handle system going to sleep."""
        self._event_bus.publish(Events.SYSTEM_SLEEP, None)
    
    def _toggle_window(self) -> None:
        """Toggle window visibility."""
        if self._is_visible:
            self._hide_window()
        else:
            self._show_window()
    
    def _show_window(self) -> None:
        """Show the main window."""
        if self._main_window is not None:
            self._main_window.show()
            self._main_window.activateWindow()
            self._main_window.raise_()
        self._is_visible = True
        self._event_bus.publish(Events.APP_SHOW, None)
    
    def _hide_window(self) -> None:
        """Hide the main window."""
        if self._main_window is not None:
            self._main_window.hide()
        self._is_visible = False
        self._event_bus.publish(Events.APP_HIDE, None)
    
    def _show_preferences(self) -> None:
        """Show preferences window."""
        self._event_bus.publish(Events.APP_PREFERENCES, None)
    
    def _quit(self) -> None:
        """Quit the application."""
        if self._main_window is not None:
            self._main_window.save_state()
        
        self._event_bus.publish(Events.APP_QUIT, None)
        
        if self._app is not None:
            self._app.quit()
    
    def run(self) -> int:
        """Run the application."""
        if self._app is None:
            self.setup()
        
        # Show window initially
        self._show_window()
        
        # Run event loop
        return self._app.exec()
    
    def get_event_bus(self) -> EventBus:
        """Get the event bus."""
        return self._event_bus
    
    def get_config_manager(self) -> ConfigManager:
        """Get the config manager."""
        return self._config_manager
    
    def get_theme_manager(self) -> ThemeManager:
        """Get the theme manager."""
        return self._theme_manager
    
    def get_main_window(self) -> Optional[MainWindow]:
        """Get the main window."""
        return self._main_window


# Global app instance
_global_app: Optional[WidgetShellApp] = None


def get_app() -> WidgetShellApp:
    """Get the global app instance."""
    global _global_app
    if _global_app is None:
        _global_app = WidgetShellApp()
    return _global_app


def run_app() -> int:
    """Run the application."""
    app = get_app()
    return app.run()