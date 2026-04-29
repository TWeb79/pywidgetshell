"""macOS system appearance detection and monitoring."""

# Author: Inventions4All - github:TWeb79

from typing import Optional
from PyQt6.QtCore import QObject, pyqtSignal

try:
    from AppKit import (
        NSApp,
        NSDistributedNotificationCenter,
        NSWorkspace,
    )
    PYOBJC_AVAILABLE = True
except ImportError:
    PYOBJC_AVAILABLE = False
    NSApp = None


class AppearanceObserver(QObject):
    """Qt wrapper for appearance change notifications."""
    
    theme_changed = pyqtSignal(bool)  # is_dark
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._observer: Optional[object] = None
        self._is_dark = False
        
    def start_watching(self) -> None:
        """
        Start observing system appearance changes.

        Sets up observers for macOS system appearance notifications
        (theme changes) and workspace events (wake from sleep).
        """
        if not PYOBJC_AVAILABLE:
            return

        self._is_dark = self._get_current_is_dark()
        
        # Watch for theme changes
        center = NSDistributedNotificationCenter.defaultCenter()
        self._observer = self
        center.addObserver_selector_name_object_(
            self,
            "handle_theme_change:",
            "AppleInterfaceThemeChangedNotification",
            None
        )
        
        # Also watch for workspace changes (for wake from sleep)
        workspace = NSWorkspace.sharedWorkspace()
        workspace.notificationCenter().addObserver_selector_name_object_(
            self,
            "handle_wake_notification:",
            "NSWorkspaceDidWakeNotification",
            None
        )
    
    def stop_watching(self) -> None:
        """
        Stop observing system appearance changes.

        Removes all registered observers from notification centers.
        Safe to call even if not watching.
        """
        if not PYOBJC_AVAILABLE:
            return

        center = NSDistributedNotificationCenter.defaultCenter()
        if self._observer:
            center.removeObserver_(self._observer)
            self._observer = None

        workspace = NSWorkspace.sharedWorkspace()
        workspace.notificationCenter().removeObserver_(self)
    
    def handle_theme_change(self, notification) -> None:
        """
        Handle AppleInterfaceThemeChangedNotification.

        Called by macOS when the system appearance changes.
        Uses a short delay (100ms) to ensure the system has fully
        transitioned before checking the new appearance state.

        Args:
            notification: The notification object from macOS
        """
        # Delay slightly to ensure the system has updated
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(100, self._check_and_emit_theme)
    
    def handle_wake_notification(self, notification) -> None:
        """
        Handle NSWorkspaceDidWakeNotification.

        Called by macOS when the system wakes from sleep.
        Publishes a SYSTEM_WAKE event to the event bus.

        Args:
            notification: The notification object from macOS
        """
        from core.event_bus import get_event_bus, Events
        get_event_bus().publish(Events.SYSTEM_WAKE, {})
    
    def _check_and_emit_theme(self):
        """Check current theme and emit signal if changed."""
        new_is_dark = self._get_current_is_dark()
        if new_is_dark != self._is_dark:
            self._is_dark = new_is_dark
            self.theme_changed.emit(new_is_dark)
    
    def _get_current_is_dark(self) -> bool:
        """Get current dark mode state."""
        if not PYOBJC_AVAILABLE or NSApp is None:
            return False
            
        try:
            appearance = NSApp.effectiveAppearance()
            name = appearance.bestMatchFromAppearancesWithNames_([
                "NSAppearanceNameAqua",
                "NSAppearanceNameDarkAqua"
            ])
            return name == "NSAppearanceNameDarkAqua"
        except Exception:
            return False
    
    def is_dark_mode(self) -> bool:
        """Check if dark mode is currently active."""
        return self._get_current_is_dark()
    
    def should_reduce_motion(self) -> bool:
        """Check if Reduce Motion is enabled."""
        if not PYOBJC_AVAILABLE:
            return False
        try:
            return NSWorkspace.sharedWorkspace().accessibilityDisplayShouldReduceMotion()
        except Exception:
            return False


# Singleton instance
_appearance_observer: Optional[AppearanceObserver] = None


def get_appearance_observer() -> AppearanceObserver:
    """Get the singleton AppearanceObserver instance."""
    global _appearance_observer
    if _appearance_observer is None:
        _appearance_observer = AppearanceObserver()
    return _appearance_observer


def is_dark_mode() -> bool:
    """Quick check if dark mode is active."""
    return get_appearance_observer().is_dark_mode()


def should_reduce_motion() -> bool:
    """Quick check if Reduce Motion is enabled."""
    return get_appearance_observer().should_reduce_motion()