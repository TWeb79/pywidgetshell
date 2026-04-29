# WidgetShell Widget Development Guide

This guide explains how to create custom widgets for WidgetShell.

## 1. Widget Folder Structure

Each widget needs its own folder under `widgets/`:

```
widgets/
└── my_widget/
    ├── widget.py      # Main widget code
    └── config.toml    # Widget configuration (optional)
```

## 2. Minimum Viable Widget

Here's a minimal widget implementation (~20 lines):

```python
"""My custom widget."""

from PyQt6.QtWidgets import QLabel, QVBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from core.base_widget import BaseWidget


class MyWidget(BaseWidget):
    """My custom widget."""
    
    WIDGET_ID = "my_widget"
    WIDGET_TITLE = "My Widget"
    WIDGET_DESCRIPTION = "A custom widget"
    WIDGET_VERSION = "1.0.0"
    DEFAULT_SIZE = (200, 100)
    MINIMUM_SIZE = (100, 50)
    
    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self._label = QLabel("Hello, World!")
        self._label.setFont(QFont(".AppleSystemUIFont", 14))
        layout.addWidget(self._label)
    
    def on_start(self) -> None:
        """Called when widget is added to the window."""
        pass
    
    def on_stop(self) -> None:
        """Called when widget is removed from the window."""
        pass
```

## 3. Configuration (config.toml)

Widgets can have a `config.toml` file:

```toml
# Widget settings
setting1 = "value1"
setting2 = 42
enabled = true
```

Access config values in your widget:

```python
def on_start(self) -> None:
    value = self.get_config_value("setting1", "default")
    # Or access the full config dict:
    # config = self.config
```

## 4. Event Bus (Pub/Sub)

Widgets can communicate via the event bus:

### Publishing Events

```python
from core.event_bus import Events

# Publish an event
self.event_bus.publish(Events.CUSTOM_EVENT, {"data": "value"})
```

### Subscribing to Events

```python
def setup_ui(self) -> None:
    # Subscribe to an event
    self.event_bus.subscribe(Events.THEME_CHANGED, self._on_theme_changed)

def _on_theme_changed(self, is_dark: bool) -> None:
    """Handle theme change."""
    pass
```

### Available Events

| Event | Payload | Description |
|-------|---------|-------------|
| `THEME_CHANGED` | `bool` | Dark/light mode changed |
| `SYSTEM_WAKE` | `None` | System woke from sleep |
| `SYSTEM_SLEEP` | `None` | System going to sleep |
| `APP_SHOW` | `None` | App window shown |
| `APP_HIDE` | `None` | App window hidden |
| `APP_QUIT` | `None` | App is quitting |

## 5. Background Tasks (QThread Pattern)

For CPU-intensive or blocking operations, use QThread:

```python
from PyQt6.QtCore import QThread, pyqtSignal, QObject

class Worker(QObject):
    result_ready = pyqtSignal(str)
    
    def run(self) -> None:
        # Do work here
        result = self._do_work()
        self.result_ready.emit(result)

class MyWidget(BaseWidget):
    def on_start(self) -> None:
        self._worker = Worker()
        self._thread = QThread()
        self._worker.moveToThread(self._thread)
        
        self._thread.started.connect(self._worker.run)
        self._worker.result_ready.connect(self._on_result)
        
        self._thread.start()
    
    def on_stop(self) -> None:
        if hasattr(self, "_thread"):
            self._thread.quit()
            self._thread.wait(1000)
    
    def _on_result(self, result: str) -> None:
        # Update UI (this runs on main thread)
        self._label.setText(result)
```

## 6. Dark/Light Mode

Handle theme changes in `on_theme_changed`:

```python
def on_theme_changed(self, is_dark: bool) -> None:
    """Called when system appearance changes."""
    tokens = self.theme_manager.get_tokens()
    
    if is_dark:
        self._label.setStyleSheet("color: white;")
    else:
        self._label.setStyleSheet("color: black;")
```

### Available Color Tokens

| Token | Dark Mode | Light Mode |
|-------|-----------|------------|
| `--bg-primary` | `#1c1c1e` | `#f2f2f7` |
| `--bg-secondary` | `#2c2c2e` | `#ffffff` |
| `--bg-card` | `rgba(44,44,46,0.85)` | `rgba(255,255,255,0.8)` |
| `--text-primary` | `rgba(255,255,255,0.9)` | `rgba(0,0,0,0.9)` |
| `--text-secondary` | `rgba(255,255,255,0.5)` | `rgba(0,0,0,0.45)` |
| `--accent` | `#0a84ff` | `#007aff` |
| `--border` | `rgba(255,255,255,0.1)` | `rgba(0,0,0,0.08)` |

## 7. Testing Widgets Standalone

To test a widget independently:

```python
#!/usr/bin/env python3
"""Test widget standalone."""

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

# Add project root to path
sys.path.insert(0, ".")

from core.theme import ThemeManager
from core.event_bus import EventBus
from widgets.my_widget.widget import MyWidget


def main():
    app = QApplication(sys.argv)
    
    # Create theme manager and event bus
    theme = ThemeManager()
    event_bus = EventBus()
    
    # Create and show widget
    widget = MyWidget({}, event_bus, theme)
    widget.show()
    
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
```

## 8. Widget Lifecycle

1. **Created**: Widget instance is created with config, event_bus, and theme_manager
2. **setup_ui()**: UI is set up (called once)
3. **on_start()**: Widget starts (called when added to window)
4. **Running**: Widget is active and receiving events
5. **on_stop()**: Widget stops (called when removed from window)
6. **Deleted**: Widget is destroyed

## 9. Best Practices

- Always clean up in `on_stop()` (stop timers, threads, etc.)
- Use `get_config_value()` with defaults for missing config keys
- Keep UI updates on the main thread
- Use signals/slots for thread-safe communication
- Handle theme changes gracefully
- Test widgets standalone before adding to WidgetShell

## 10. Example Widgets

See the `widgets/` directory for reference implementations:

- `example_clock/`: Simple clock with timezone support
- `example_sysmonitor/`: System monitoring with QThread worker

## 11. Implementation Status

### Completed Features
- [x] BaseWidget abstract class with lifecycle methods
- [x] EventBus pub/sub with thread-safe implementation
- [x] ConfigManager for TOML loading/saving
- [x] ThemeManager with dark/light mode tokens
- [x] WidgetLoader with importlib discovery
- [x] MacOSAppearance with theme change notifications
- [x] MenuBarExtra with NSStatusBar integration
- [x] WindowChrome with hidden titlebar
- [x] Vibrancy with NSVisualEffectView
- [x] MainWindow with sidebar and widget canvas
- [x] Widget card chrome with collapse/expand
- [x] Keyboard shortcuts (Cmd+W, Cmd+Q, Cmd+,)
- [x] Window position persistence
- [x] example_clock widget
- [x] example_sysmonitor widget

### Planned Features
- [ ] Widget settings UI
- [ ] Widget marketplace
- [ ] Multiple window support
- [ ] Widget stacking/z-index control
- [ ] Widget groups
- [ ] Touch Bar support
- [ ] Widget animations
- [ ] Drag-and-drop widget installation
