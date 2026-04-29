# WidgetShell

A professional macOS desktop widget container application written in Python that provides a reusable host framework for independent Python-logic widgets.

## Features

- **macOS Native**: Proper window chrome, menu bar integration, dark/light mode following system appearance
- **Widget Container**: Host framework for independent Python widgets
- **Auto-Discovery**: Widgets are automatically discovered from the `widgets/` directory
- **Event Bus**: Thread-safe pub/sub for widget communication
- **TOML Configuration**: Per-widget and app-wide configuration
- **PyQt6 + pyobjc**: Native macOS rendering via Qt and Cocoa
- **Frosted Glass UI**: NSVisualEffectView vibrancy for modern macOS aesthetics
- **System Integration**: Wake/sleep notifications, accessibility support

## Requirements

- Python 3.11+
- PyQt6 >= 6.6
- pyobjc-framework-Cocoa >= 10.0
- pyobjc-framework-AppKit >= 10.0
- psutil >= 5.9
- tomli-w >= 1.0

## Installation

```bash
# Clone the repository
git clone https://github.com/yourname/widgetshell.git
cd widgetshell

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## Project Structure

```
widgetshell/
├── main.py                    # Entry point
├── pyproject.toml             # Project configuration
├── setup.py                   # py2app bundle config
├── requirements.txt           # Pip dependencies
├── .gitignore                 # Git ignore rules
├── core/
│   ├── __init__.py
│   ├── app.py                 # QApplication + macOS integration
│   ├── main_window.py         # Main container window
│   ├── widget_loader.py       # Auto-discovery + dynamic import
│   ├── base_widget.py         # Abstract BaseWidget class
│   ├── event_bus.py           # Thread-safe pub/sub
│   ├── config_manager.py      # TOML config per widget
│   ├── theme.py               # QSS stylesheet + design tokens
│   └── macos/
│       ├── __init__.py
│       ├── appearance.py      # System dark/light mode detection
│       ├── vibrancy.py        # NSVisualEffectView for glass panels
│       ├── menubar.py         # Status bar icon + dropdown menu
│       └── window_chrome.py   # NSWindow customization
├── widgets/
│   ├── example_clock/         # Example: Clock widget
│   │   ├── widget.py
│   │   └── config.toml
│   └── example_sysmonitor/    # Example: System monitor widget
│       ├── widget.py
│       └── config.toml
├── config/
│   └── app.toml              # App configuration
├── assets/
│   └── README.md             # Asset creation guide
├── WIDGET_GUIDE.md           # Widget development guide
└── README.md
```

## Architecture

### Core Components

| Component | Description |
|-----------|-------------|
| `app.py` | QApplication wrapper with macOS NSApp integration |
| `main_window.py` | Main container with sidebar and widget canvas |
| `widget_loader.py` | importlib-based widget discovery |
| `base_widget.py` | Abstract base class for all widgets |
| `event_bus.py` | Thread-safe publish/subscribe system |
| `config_manager.py` | TOML configuration management |
| `theme.py` | Design tokens and QSS stylesheet generation |

### macOS Integration

| Component | Description |
|-----------|-------------|
| `appearance.py` | NSDistributedNotificationCenter for theme watching |
| `vibrancy.py` | NSVisualEffectView bridge for frosted glass |
| `menubar.py` | NSStatusBar icon with context menu |
| `window_chrome.py` | NSWindow style mask customization |

## Usage

### Running the App

```bash
python main.py
```

The app will appear as a status bar icon (no Dock icon). Click to show/hide the main window.

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| **Cmd+W** | Hide window (doesn't quit) |
| **Cmd+,** | Open preferences |
| **Cmd+Q** | Quit entirely |

### Menu Bar

Right-click the menu bar icon to:
- Show/hide WidgetShell
- Toggle widget visibility
- Access preferences
- Quit

## Creating Widgets

See [WIDGET_GUIDE.md](WIDGET_GUIDE.md) for detailed instructions on creating custom widgets.

### Quick Start

1. Create a folder in `widgets/` (e.g., `widgets/my_widget/`)
2. Create `widget.py` with your widget class
3. Optionally create `config.toml` for configuration
4. Restart WidgetShell - your widget will be auto-discovered

## Packaging

### py2app

```bash
# Install py2app
pip install py2app

# Build the app
python setup.py py2app

# The .app will be in dist/
open dist/WidgetShell.app
```

## Implementation Roadmap

### Phase 1: Core Framework (Complete)
- [x] Project structure and configuration
- [x] BaseWidget abstract class
- [x] WidgetLoader with importlib discovery
- [x] EventBus pub/sub system
- [x] ConfigManager for TOML
- [x] ThemeManager with design tokens

### Phase 2: macOS Integration (Complete)
- [x] MacOSAppearance detection
- [x] MenuBarExtra with NSStatusBar
- [x] WindowChrome customization
- [x] Vibrancy with NSVisualEffectView
- [x] Theme change notifications

### Phase 3: Main Window (Complete)
- [x] MainWindow with sidebar
- [x] Widget canvas with drag/resize
- [x] Widget card chrome
- [x] Keyboard shortcuts
- [x] Window position persistence

### Phase 4: Example Widgets (Complete)
- [x] example_clock - Time display
- [x] example_sysmonitor - System metrics

### Phase 5: Packaging (Complete)
- [x] pyproject.toml configuration
- [x] setup.py for py2app
- [x] requirements.txt
- [x] .gitignore

### Future Enhancements
- [ ] Widget marketplace / download
- [ ] Widget settings UI
- [ ] Multiple window support
- [ ] Widget stacking/z-index control
- [ ] Widget groups
- [ ] Touch Bar support
- [ ] Widget animations

## License

MIT License