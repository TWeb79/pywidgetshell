"""Example clock widget for WidgetShell."""

# Author: Inventions4All - github:TWeb79

from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Any

from PyQt6.QtWidgets import QVBoxLayout, QLabel
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont

from core.base_widget import BaseWidget


class ClockWidget(BaseWidget):
    """
    A simple clock widget that displays the current time.
    
    Features:
    - Large SF Mono time display
    - Date in secondary text color
    - Configurable timezone
    - Responds to theme changes
    """
    
    WIDGET_ID = "example_clock"
    WIDGET_TITLE = "Clock"
    WIDGET_DESCRIPTION = "A simple clock widget with timezone support"
    WIDGET_VERSION = "1.0.0"
    DEFAULT_SIZE = (200, 100)
    MINIMUM_SIZE = (150, 80)
    
    def setup_ui(self) -> None:
        """Set up the widget's UI."""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(4)
        
        # Time label
        self._time_label = QLabel()
        self._time_label.setFont(QFont("SF Mono", 28, QFont.Weight.Bold))
        self._time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._time_label)
        
        # Date label
        self._date_label = QLabel()
        self._date_label.setFont(QFont(".AppleSystemUIFont", 12))
        self._date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._date_label)
        
        # Apply initial styling
        self._apply_styling()
    
    def on_start(self) -> None:
        """Start the clock timer."""
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_time)
        self._timer.start(1000)  # Update every second
        
        # Initial update
        self._update_time()
    
    def on_stop(self) -> None:
        """Stop the clock timer."""
        if hasattr(self, "_timer"):
            self._timer.stop()
    
    def on_theme_changed(self, is_dark: bool) -> None:
        """Handle theme change."""
        self._apply_styling()
    
    def _update_time(self) -> None:
        """Update the time display."""
        # Get timezone from config
        timezone_str = self.get_config_value("timezone", "Europe/Berlin")
        
        try:
            timezone = ZoneInfo(timezone_str)
        except Exception:
            timezone = ZoneInfo("UTC")
        
        now = datetime.now(timezone)
        
        # Format time
        time_str = now.strftime("%H:%M:%S")
        self._time_label.setText(time_str)
        
        # Format date
        date_str = now.strftime("%A, %B %d")
        self._date_label.setText(date_str)
    
    def _apply_styling(self) -> None:
        """Apply styling based on current theme."""
        tokens = self.theme_manager.get_tokens()
        
        time_color = tokens.get("--text-primary", "rgba(255,255,255,0.9)")
        date_color = tokens.get("--text-secondary", "rgba(255,255,255,0.5)")
        
        self._time_label.setStyleSheet(f"color: {time_color}; background: transparent;")
        self._date_label.setStyleSheet(f"color: {date_color}; background: transparent;")