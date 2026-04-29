"""macOS window chrome customization using NSWindow."""

# Author: Inventions4All - github:TWeb79

from typing import Optional

try:
    from AppKit import (
        NSWindow,
        NSWindowStyleMask,
        NSWindowTitleVisibility,
        NSWindowTitleHidden,
        NSFullSizeContentViewWindowMask,
    )
    from PyQt6.QtWidgets import QWidget
    from PyQt6.QtMacExtras import QtMac
    PYOBJC_AVAILABLE = True
except ImportError:
    PYOBJC_AVAILABLE = False
    NSWindow = None


class WindowChrome:
    """Manages macOS window chrome customization."""
    
    def __init__(self):
        self._ns_window: Optional[NSWindow] = None
        self._is_hidden_titlebar = False
    
    def attach_to_widget(self, widget: QWidget) -> bool:
        """
        Attach NSWindow customization to a Qt widget.
        
        Args:
            widget: The Qt widget (typically QMainWindow) to customize
            
        Returns:
            True if successful, False otherwise
        """
        if not PYOBJC_AVAILABLE:
            return False
        
        try:
            # Get the native window handle
            window_ptr = widget.windowHandle()
            if window_ptr:
                # Try to get the NSWindow
                ns_window = QtMac.getWindow(window_ptr)
                if ns_window:
                    self._ns_window = ns_window
                    return True
        except Exception:
            pass
        
        return False
    
    def attach_to_nswindow(self, ns_window: NSWindow):
        """Attach directly to an NSWindow instance."""
        self._ns_window = ns_window
    
    def hide_titlebar(self) -> bool:
        """
        Hide the window titlebar while keeping traffic light buttons visible.
        
        Returns:
            True if successful, False otherwise
        """
        if not PYOBJC_AVAILABLE or not self._ns_window:
            return False
        
        try:
            # Get current style mask
            style_mask = self._ns_window.styleMask()
            
            # Add full size content view mask
            style_mask |= NSFullSizeContentViewWindowMask
            style_mask |= NSWindowStyleMask.NSWindowStyleMaskTitled
            style_mask |= NSWindowStyleMask.NSWindowStyleMaskClosable
            style_mask |= NSWindowStyleMask.NSWindowStyleMaskMiniaturizable
            style_mask |= NSWindowStyleMask.NSWindowStyleMaskResizable
            
            self._ns_window.setStyleMask_(style_mask)
            
            # Hide title but keep traffic lights
            self._ns_window.setTitleVisibility_(NSWindowTitleVisibility.NSWindowTitleHidden)
            self._ns_window.setTitlebarAppearsTransparent_(True)
            
            # Make toolbar transparent too
            self._ns_window.setToolbarStyle_(NSWindow.NSToolbarStyle.NSToolbarStyleUnified)
            
            self._is_hidden_titlebar = True
            return True
        except Exception:
            return False
    
    def show_titlebar(self) -> bool:
        """Show the window titlebar again."""
        if not PYOBJC_AVAILABLE or not self._ns_window:
            return False
        
        try:
            style_mask = self._ns_window.styleMask()
            style_mask &= ~NSFullSizeContentViewWindowMask
            
            self._ns_window.setStyleMask_(style_mask)
            self._ns_window.setTitleVisibility_(NSWindowTitleVisibility.NSWindowTitleVisible)
            self._ns_window.setTitlebarAppearsTransparent_(False)
            
            self._is_hidden_titlebar = False
            return True
        except Exception:
            return False
    
    def set_traffic_light_position(self, x: float, y: float):
        """Set the position of traffic light buttons."""
        if self._ns_window and self._is_hidden_titlebar:
            self._ns_window.setTrafficLightPosition_((x, y))
    
    def enable_full_size_content_view(self) -> bool:
        """Enable full size content view for the window."""
        if not PYOBJC_AVAILABLE or not self._ns_window:
            return False
        
        try:
            style_mask = self._ns_window.styleMask()
            style_mask |= NSFullSizeContentViewWindowMask
            self._ns_window.setStyleMask_(style_mask)
            return True
        except Exception:
            return False
    
    def set_window_background_material(self, material: str = "content") -> bool:
        """
        Set the window background to use vibrancy material.
        
        Args:
            material: Material type ("sidebar", "content", "popover", etc.)
            
        Returns:
            True if successful, False otherwise
        """
        if not PYOBJC_AVAILABLE or not self._ns_window:
            return False
        
        try:
            # This requires vibrancy.py integration
            from core.macos.vibrancy import VibrancyView
            
            vibrancy = VibrancyView(material=material)
            vibrancy_view = vibrancy.create_view(100, 100)
            
            if vibrancy_view:
                self._ns_window.setContentView_(vibrancy_view)
                return True
        except Exception:
            pass
        
        return False
    
    def get_ns_window(self) -> Optional[NSWindow]:
        """Get the attached NSWindow."""
        return self._ns_window


def configure_window_for_widget_shell(widget: QWidget) -> bool:
    """
    Apply standard WidgetShell window configuration to a Qt widget.
    
    Args:
        widget: The main window widget to configure
        
    Returns:
        True if successful, False otherwise
    """
    chrome = WindowChrome()
    
    if chrome.attach_to_widget(widget):
        return chrome.hide_titlebar()
    
    return False


def create_widget_shell_window(
    title: str = "WidgetShell",
    width: int = 800,
    height: int = 600
) -> Optional[NSWindow]:
    """
    Create a new NSWindow configured for WidgetShell.
    
    Args:
        title: Window title
        width: Initial width
        height: Initial height
        
    Returns:
        Configured NSWindow, or None if pyobjc is not available
    """
    if not PYOBJC_AVAILABLE:
        return None
    
    style_mask = (
        NSWindowStyleMask.NSWindowStyleMaskTitled
        | NSWindowStyleMask.NSWindowStyleMaskClosable
        | NSWindowStyleMask.NSWindowStyleMaskMiniaturizable
        | NSWindowStyleMask.NSWindowStyleMaskResizable
        | NSFullSizeContentViewWindowMask
    )
    
    window = NSWindow.alloc().initWithContentRect_styleMask_behavior_(
        (100, 100, width, height),
        style_mask,
        NSWindow.NSWindowStyleMaskContentMargins
    )
    
    window.setTitle_(title)
    window.setTitleVisibility_(NSWindowTitleVisibility.NSWindowTitleHidden)
    window.setTitlebarAppearsTransparent_(True)
    window.setToolbarStyle_(NSWindow.NSToolbarStyle.NSToolbarStyleUnified)
    
    return window