"""Menu bar integration for WidgetShell."""

# Author: Inventions4All - github:TWeb79

import logging
from typing import Optional, Callable, List
from PyQt6.QtCore import QObject, pyqtSignal

try:
    from AppKit import (
        NSStatusBar, NSStatusItem, NSMenu, NSMenuItem, NSImage,
        NSVariableStatusItemLength, NSWorkspace, NSEvent
    )
    HAS_PYOBJC = True
except ImportError:
    HAS_PYOBJC = False

logger = logging.getLogger(__name__)


class MenuBarExtra(QObject):
    """
    Menu bar extra (status bar icon) for WidgetShell.
    
    Features:
    - Status bar icon with template image
    - Left-click: toggle main window
    - Right-click: context menu with widget list
    """
    
    # Signals
    toggle_window = pyqtSignal()
    quit_requested = pyqtSignal()
    preferences_requested = pyqtSignal()
    widget_toggled = pyqtSignal(str, bool)  # widget_id, visible
    
    def __init__(
        self,
        on_toggle_window: Optional[Callable] = None,
        on_quit: Optional[Callable] = None,
        on_show_preferences: Optional[Callable] = None,
        get_widget_list: Optional[Callable] = None,
        on_toggle_widget: Optional[Callable] = None
    ):
        """
        Initialize the menu bar extra.
        
        Args:
            on_toggle_window: Callback when status bar icon is clicked
            on_quit: Callback when quit is selected
            on_show_preferences: Callback when preferences is selected
            get_widget_list: Callback returning list of (id, title, visible) tuples
            on_toggle_widget: Callback when widget visibility is toggled
        """
        super().__init__()
        
        self._on_toggle_window = on_toggle_window
        self._on_quit = on_quit
        self._on_show_preferences = on_show_preferences
        self._get_widget_list = get_widget_list
        self._on_toggle_widget = on_toggle_widget
        
        self._status_item: Optional[object] = None
        self._menu: Optional[object] = None
        self._widget_menu_items: dict[str, object] = {}
        
        if HAS_PYOBJC:
            self._setup_status_bar()
        else:
            logger.warning("pyobjc not available, menu bar will not be created")
    
    def _setup_status_bar(self) -> None:
        """Set up the status bar item."""
        if not HAS_PYOBJC:
            return
        
        # Get system status bar
        status_bar = NSStatusBar.systemStatusBar()
        
        # Create status item
        self._status_item = status_bar.statusItemWithLength_(
            NSVariableStatusItemLength
        )
        
        # Set up button
        button = self._status_item.button()
        
        # Try to load the menu bar icon
        try:
            icon = NSImage.imageNamed_("menubar_icon")
            if icon is None:
                # Create a simple icon if not found
                icon = self._create_default_icon()
            icon.setTemplate_(True)
            button.setImage_(icon)
        except Exception as e:
            logger.error("Error setting menu bar icon: %s", e, exc_info=True)
            button.setTitle_("⚡")
        
        # Set up click handler
        button.setTarget_(self)
        button.setAction_("statusBarButtonClicked:")
        button.sendActionOn_(NSEvent.leftMouseUpMask | NSEvent.rightMouseUpMask)
        
        # Create menu
        self._menu = NSMenu.alloc().init()
        self._status_item.setMenu_(self._menu)
        
        # Build initial menu
        self._build_menu()
    
    def _create_default_icon(self) -> object:
        """Create a default template icon."""
        if not HAS_PYOBJC:
            return None
        
        # Create a simple 18x18 icon
        size = 18
        image = NSImage.alloc().initWithSize_((size, size))
        
        # Draw a simple bolt icon
        from AppKit import NSBezierPath, NSColor
        
        image.lockFocus()
        
        # Draw a simple circle
        NSColor.separatorColor().setFill()
        path = NSBezierPath.bezierPath()
        path.appendBezierPathWithOvalInRect_(((2, 2), (size - 4, size - 4)))
        path.fill()
        
        image.unlockFocus()
        
        return image
    
    def statusBarButtonClicked_(self, sender) -> None:
        """Handle status bar button click."""
        # This is called from AppKit, we just emit our signal
        if self._on_toggle_window:
            self._on_toggle_window()
    
    def _build_menu(self) -> None:
        """Build the context menu."""
        if not HAS_PYOBJC or self._menu is None:
            return
        
        self._menu.removeAllItems()
        self._widget_menu_items.clear()
        
        # Show WidgetShell
        show_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "Show WidgetShell", "showWindow:", ""
        )
        show_item.setTarget_(self)
        self._menu.addItem_(show_item)
        
        # Separator
        self._menu.addItem_(NSMenuItem.separatorItem())
        
        # Widgets submenu
        widgets_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "Widgets", None, ""
        )
        widgets_submenu = NSMenu.alloc().init()
        
        # Get widget list
        widgets = []
        if self._get_widget_list:
            try:
                widgets = self._get_widget_list()
            except Exception as e:
                logger.error("Error getting widget list: %s", e, exc_info=True)
        
        if widgets:
            for widget_id, widget_title, is_visible in widgets:
                item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                    widget_title, "toggleWidget:", ""
                )
                item.setTarget_(self)
                item.setTag_(hash(widget_id) & 0xFFFFFFFF)
                item.setState_(1 if is_visible else 0)
                widgets_submenu.addItem_(item)
                self._widget_menu_items[widget_id] = item
        else:
            no_widgets = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                "No widgets", None, ""
            )
            no_widgets.setEnabled_(False)
            widgets_submenu.addItem_(no_widgets)
        
        widgets_item.setSubmenu_(widgets_submenu)
        self._menu.addItem_(widgets_item)
        
        # Separator
        self._menu.addItem_(NSMenuItem.separatorItem())
        
        # Preferences
        prefs_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "Preferences...", "showPreferences:", ","
        )
        prefs_item.setTarget_(self)
        self._menu.addItem_(prefs_item)
        
        # Quit
        quit_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "Quit WidgetShell", "quitApp:", "q"
        )
        quit_item.setTarget_(self)
        self._menu.addItem_(quit_item)
    
    def showWindow_(self, sender) -> None:
        """Show the main window."""
        if self._on_toggle_window:
            self._on_toggle_window()
    
    def showPreferences_(self, sender) -> None:
        """Show preferences."""
        if self._on_show_preferences:
            self._on_show_preferences()
    
    def quitApp_(self, sender) -> None:
        """Quit the application."""
        if self._on_quit:
            self._on_quit()
    
    def toggleWidget_(self, sender) -> None:
        """Toggle a widget's visibility."""
        # Find widget by tag (hash of ID)
        tag = sender.tag()
        for widget_id, item in self._widget_menu_items.items():
            if item.tag() == tag:
                if self._on_toggle_widget:
                    self._on_toggle_widget(widget_id)
                break
    
    def update_widget_list(
        self,
        widgets: List[tuple[str, str, bool]]
    ) -> None:
        """
        Update the widget list in the menu.
        
        Args:
            widgets: List of (widget_id, title, visible) tuples
        """
        self._build_menu()
    
    def set_icon(self, icon_name: str) -> None:
        """
        Set the menu bar icon.
        
        Args:
            icon_name: Name of the image in the app bundle
        """
        if not HAS_PYOBJC or self._status_item is None:
            return
        
        try:
            icon = NSImage.imageNamed_(icon_name)
            if icon:
                icon.setTemplate_(True)
                self._status_item.button().setImage_(icon)
        except Exception as e:
            logger.error("Error setting icon: %s", e, exc_info=True)
    
    def set_tooltip(self, tooltip: str) -> None:
        """
        Set the tooltip for the status bar item.
        
        Args:
            tooltip: Tooltip text
        """
        if self._status_item is not None:
            self._status_item.button().setToolTip_(tooltip)
    
    def show(self) -> None:
        """Show the status bar item."""
        if self._status_item is not None:
            self._status_item.setVisible_(True)
    
    def hide(self) -> None:
        """Hide the status bar item."""
        if self._status_item is not None:
            self._status_item.setVisible_(False)
    
    def is_visible(self) -> bool:
        """Check if the status bar item is visible."""
        if self._status_item is not None:
            return self._status_item.isVisible()
        return False


# Global menu bar instance
_global_menubar: Optional[MenuBarExtra] = None


def get_menubar() -> Optional[MenuBarExtra]:
    """Get the global menu bar instance."""
    return _global_menubar


def set_menubar(menubar: MenuBarExtra) -> None:
    """Set the global menu bar instance."""
    global _global_menubar
    _global_menubar = menubar