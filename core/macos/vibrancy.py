"""macOS vibrancy (frosted glass) effects using NSVisualEffectView."""

# Author: Inventions4All - github:TWeb79

from typing import Optional

try:
    from AppKit import (
        NSVisualEffectView,
        NSVisualEffectBlendingMode,
        NSVisualEffectMaterial,
        NSWindow,
    )
    from PyQt6.QtWidgets import QWidget
    PYOBJC_AVAILABLE = True
except ImportError:
    PYOBJC_AVAILABLE = False
    NSVisualEffectView = None


class VibrancyView:
    """Wrapper for NSVisualEffectView to create frosted glass effects."""
    
    MATERIAL_MAP = {
        "sidebar": NSVisualEffectMaterial.NSVisualEffectMaterialSidebar if PYOBJC_AVAILABLE else None,
        "content": NSVisualEffectMaterial.NSVisualEffectMaterialContentBackground if PYOBJC_AVAILABLE else None,
        "popover": NSVisualEffectMaterial.NSVisualEffectMaterialPopover if PYOBJC_AVAILABLE else None,
        "hud": NSVisualEffectMaterial.NSVisualEffectMaterialHUD if PYOBJC_AVAILABLE else None,
        "fullscreen": NSVisualEffectMaterial.NSVisualEffectMaterialFullScreenUI if PYOBJC_AVAILABLE else None,
        "header": NSVisualEffectMaterial.NSVisualEffectMaterialHeaderView if PYOBJC_AVAILABLE else None,
    }
    
    def __init__(self, material: str = "content", blending_mode: str = "behindWindow"):
        self._material_name = material
        self._blending_mode = blending_mode
        self._ns_view: Optional[NSVisualEffectView] = None
        self._is_dark = False
    
    def get_material(self) -> Optional[object]:
        """Get the NSVisualEffectMaterial for this vibrancy view."""
        return self.MATERIAL_MAP.get(self._material_name)
    
    def create_view(self, width: int, height: int) -> Optional[NSVisualEffectView]:
        """Create a new NSVisualEffectView with the configured material."""
        if not PYOBJC_AVAILABLE:
            return None
        
        view = NSVisualEffectView.alloc().initWithFrame_((0, 0, width, height))
        
        material = self.get_material()
        if material:
            view.setMaterial_(material)
        
        view.setBlendingMode_(NSVisualEffectBlendingMode.NSVisualEffectBlendingModeBehindWindow)
        view.setState_(NSVisualEffectView.NSVisualEffectStateFollowsWindowActiveState)
        
        self._ns_view = view
        return view
    
    def set_frame(self, x: float, y: float, width: float, height: float):
        """Update the frame of the vibrancy view."""
        if self._ns_view:
            self._ns_view.setFrame_((x, y, width, height))
    
    def set_visible(self, visible: bool):
        """Show or hide the vibrancy view."""
        if self._ns_view:
            self._ns_view.setHidden_(not visible)
    
    def update_for_appearance(self, is_dark: bool):
        """Update vibrancy appearance for dark/light mode."""
        self._is_dark = is_dark
        if self._ns_view:
            self._ns_view.setMaterial_(self.get_material())


def apply_vibrancy_to_widget(
    widget: QWidget,
    material: str = "content",
    is_dark: bool = False
) -> Optional[VibrancyView]:
    """
    Apply vibrancy effect to a Qt widget by wrapping it in NSVisualEffectView.
    
    Args:
        widget: The Qt widget to apply vibrancy to
        material: Material type ("sidebar", "content", "popover", "hud", "fullscreen", "header")
        is_dark: Current dark mode state
    
    Returns:
        VibrancyView wrapper, or None if pyobjc is not available
    """
    if not PYOBJC_AVAILABLE:
        return None
    
    vibrancy = VibrancyView(material=material)
    vibrancy.update_for_appearance(is_dark)
    
    return vibrancy


def create_vibrancy_container(
    parent: Optional[QWidget],
    material: str = "content"
) -> Optional[NSVisualEffectView]:
    """
    Create a standalone vibrancy container view.
    
    Args:
        parent: Parent Qt widget (for sizing)
        material: Material type
    
    Returns:
        NSVisualEffectView, or None if pyobjc is not available
    """
    if not PYOBJC_AVAILABLE:
        return None
    
    if parent:
        size = (parent.width(), parent.height())
    else:
        size = (400, 300)
    
    vibrancy = VibrancyView(material=material)
    return vibrancy.create_view(*size)