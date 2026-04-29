# Architecture Documentation

## WidgetShell

WidgetShell is a macOS-native desktop widget container built with PyQt6. It provides a reusable host framework for independent Python-based widgets.

---

## System Overview

```
User Interaction
       ↓
MenuBarExtra (macOS status bar)
       ↓
MainWindow (canvas + sidebar)
       ↓
WidgetCard containers
       ↓
BaseWidget instances (individual widgets)
       ↓
EventBus (pub/sub communication)
       ↓
ConfigManager (persistent settings)
       ↓
ThemeManager (appearance & styling)
```

---

## Module Responsibilities

### Core Application (`core/`)

| Module | Responsibility |
|--------|---------------|
| `app.py` | `WidgetShellApp` class - QApplication setup, macOS integration, event coordination, app lifecycle |
| `main_window.py` | `MainWindow` class - main container with sidebar, canvas, widget management |
| `base_widget.py` | `BaseWidget` abstract class - defines widget contract (setup_ui, on_start, on_stop, lifecycle) |
| `config_manager.py` | `ConfigManager` class - TOML-based configuration for app and widgets |
| `event_bus.py` | `EventBus` class - thread-safe pub/sub for inter-widget communication |
| `theme.py` | `ThemeManager` class - macOS design tokens, QSS stylesheet generation |
| `widget_loader.py` | `WidgetLoader` class - dynamic discovery and loading of widget modules |

### UI Components

| Module | Responsibility |
|--------|---------------|
| `widget_card.py` | `WidgetCard` class - frameless draggable container with title bar, collapse, menu |
| `theme_styles.py` | `BASE_QSS` constant - complete Qt stylesheet for macOS appearance |

### macOS Integration (`core/macos/`)

| Module | Responsibility |
|--------|---------------|
| `appearance.py` | `MacOSAppearance` / `AppearanceObserver` - system theme & wake/sleep detection |
| `menubar.py` | `MenuBarExtra` - status bar icon, menu, window toggle |
| `vibrancy.py` | `VibrancyView` - NSVisualEffectView frosted-glass effects |
| `window_chrome.py` | `WindowChrome` - NSWindow customization (titlebar hiding, traffic lights) |
| `__init__.py` | Public API for macOS integration |

### Widgets (`widgets/`)

Each widget is self-contained in its own subdirectory:
- `example_clock/` -- Clock widget with timezone support
- `example_sysmonitor/` -- System monitor (CPU, RAM, disk) with background thread

Widgets inherit from `BaseWidget` and implement required abstract methods.

---

## Data Flow

### Configuration

1. App starts → `ConfigManager` loads `config/app.toml`
2. Each widget has its own `config.toml` loaded on demand
3. Changes saved immediately to disk
4. Widget positions, sizes, visibility persisted

### Widget Lifecycle

1. Discovery: `WidgetLoader.discover_widgets()` scans `widgets/` directories
2. Loading: `WidgetLoader.load_widget()` instantiates widget class with config, event bus, theme
3. Registration: `MainWindow.add_widget()` creates `WidgetCard`, connects signals, starts widget
4. Runtime: Widget runs until stopped
5. Cleanup: `MainWindow.remove_widget()` calls `widget.stop()`, deletes card

### Events

Standard events (`core/event_bus.Events`):
- `THEME_CHANGED` -- system appearance switched
- `SYSTEM_WAKE` / `SYSTEM_SLEEP` -- power events
- `APP_SHOW` / `APP_HIDE` -- window visibility
- `WIDGET_ADDED` / `WIDGET_REMOVED` -- widget roster changes
- `WIDGET_CONFIG_CHANGED` -- widget config updated

Widgets subscribe to events via `self.subscribe()` or direct `event_bus.subscribe()`.

### Theming

- `ThemeManager` holds current design tokens (light/dark)
- Tokens mirror macOS system colors (SF System palette)
- Stylesheet is CSS-like QSS with CSS custom properties (`--bg-primary`, etc.)
- Theme changes propagate via `EventBus` and direct card `refresh_styling()` calls

---

## External Dependencies

### PyQt6
- GUI framework
- Subset: QtWidgets, QtCore, QtGui, QtMacExtras

### pyobjc (optional)
- macOS native APIs via AppKit
- Used by `core/macos/` modules
- App gracefully degrades if unavailable

### psutil
- System monitoring (used by example_sysmonitor)

### tomli_w + tomllib (stdlib)
- TOML configuration files

---

## File Structure

```
37-pywidgetshell/
├── main.py                    # Entry point
├── setup.py                   # py2app packaging
├── config/
│   └── app.toml               # App configuration
├── core/
│   ├── __init__.py
│   ├── app.py                 # Application orchestrator
│   ├── main_window.py         # Main window + WidgetCard extracted
│   ├── base_widget.py         # Widget base class
│   ├── config_manager.py      # TOML config
│   ├── event_bus.py           # Pub/sub
│   ├── theme.py               # Theme manager (tokens)
│   ├── theme_styles.py        # QSS stylesheet constant
│   ├── widget_loader.py       # Widget discovery/loading
│   ├── widget_card.py         # Card UI component
│   └── macos/
│       ├── __init__.py
│       ├── appearance.py      # System appearance watching
│       ├── menubar.py         # Status bar item
│       ├── vibrancy.py        # NSVisualEffectView wrapper
│       └── window_chrome.py   # NSWindow customization
├── widgets/
│   ├── example_clock/
│   │   ├── widget.py
│   │   └── config.toml
│   └── example_sysmonitor/
│       ├── widget.py
│       └── config.toml
├── assets/                    # Icon assets
├── README.md
├── RULES_coding.md
├── RULES_ports.md
└── WIDGET_GUIDE.md
```

---

## Extension Points

### Creating a New Widget

1. Create `widgets/my_widget/` directory
2. Add `widget.py` with class inheriting from `BaseWidget`
3. Set `WIDGET_ID`, `WIDGET_TITLE`, `WIDGET_DESCRIPTION`, `DEFAULT_SIZE`
4. Implement `setup_ui()`, `on_start()`, `on_stop()`
5. Optional: implement `on_theme_changed()`, `on_system_wake()`, etc.
6. Add `config.toml` with default config
7. Widget auto-discovered on next launch

### Adding macOS Integration

Use `core/macos/` modules for native features:
- `MacOSAppearance` for theme & sleep detection
- `MenuBarExtra` for status bar presence
- `VibrancyView` for translucent materials
- `WindowChrome` for titlebar customization

---

## Performance Considerations

- Widgets run in main thread by default; offload work to `QThread` (see `example_sysmonitor`)
- `EventBus.publish()` is synchronous; heavy handlers should queue via `publish_async()` + `process_queue()`
- `ConfigManager` caches loaded configs; writes are immediate
- `ThemeManager` generates QSS once per theme change, caches result

---

## Testing Strategy

Currently no automated test suite. Recommended additions:
- Unit tests for `ConfigManager`, `EventBus`, `ThemeManager`
- Widget loader tests with mock filesystem
- Integration tests for widget lifecycle

---

## Known Limitations

- Only macOS supported (uses AppKit)
- Widgets cannot be resized independently of their `MINIMUM_SIZE` / `DEFAULT_SIZE` constraints (resizable flag only affects window chrome)
- No widget settings dialog implemented yet (placeholder in `MainWindow._show_widget_settings`)

---

*Last updated: 2026-04-29*
