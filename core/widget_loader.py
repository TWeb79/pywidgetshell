"""Widget discovery and dynamic loading."""

# Author: Inventions4All - github:TWeb79

import importlib
import importlib.util
import logging
import sys
from pathlib import Path
from typing import Any, Optional

from core.base_widget import BaseWidget
from core.config_manager import ConfigManager
from core.event_bus import EventBus
from core.theme import ThemeManager

logger = logging.getLogger(__name__)


class WidgetLoader:
    """
    Discovers and loads widgets from the widgets/ directory.
    
    Usage:
        loader = WidgetLoader()
        
        # Discover all available widgets
        widgets = loader.discover_widgets()
        
        # Load a specific widget
        widget = loader.load_widget("example_clock", config, event_bus, theme)
        
        # Get widget metadata without loading
        metadata = loader.get_widget_metadata("example_clock")
    """
    
    def __init__(
        self,
        widgets_dir: Optional[Path] = None,
        config_manager: Optional[ConfigManager] = None
    ):
        """
        Initialize the widget loader.
        
        Args:
            widgets_dir: Path to the widgets directory
            config_manager: Config manager instance
        """
        if widgets_dir is None:
            self.widgets_dir = Path(__file__).parent.parent / "widgets"
        else:
            self.widgets_dir = Path(widgets_dir)
        
        self.config_manager = config_manager or ConfigManager()
        self._widget_classes: dict[str, type[BaseWidget]] = {}
        self._widget_metadata: dict[str, dict[str, Any]] = {}
    
    def discover_widgets(self) -> list[dict[str, Any]]:
        """
        Discover all available widgets in the widgets directory.
        
        Returns:
            List of widget metadata dictionaries
        """
        discovered = []
        
        if not self.widgets_dir.exists():
            return discovered
        
        for item in self.widgets_dir.iterdir():
            if not item.is_dir():
                continue
            
            # Skip directories starting with underscore
            if item.name.startswith("_"):
                continue
            
            # Check for widget.py
            widget_file = item / "widget.py"
            if not widget_file.exists():
                continue
            
            try:
                metadata = self.get_widget_metadata(item.name)
                if metadata:
                    discovered.append(metadata)
            except Exception as e:
                logger.error("Error discovering widget %s: %s", item.name, e, exc_info=True)
        
        return discovered
    
    def get_widget_metadata(self, widget_id: str) -> Optional[dict[str, Any]]:
        """
        Get metadata for a widget without loading it.
        
        Args:
            widget_id: The widget identifier
            
        Returns:
            Widget metadata dictionary or None if not found
        """
        if widget_id in self._widget_metadata:
            return self._widget_metadata[widget_id]
        
        widget_dir = self.widgets_dir / widget_id
        widget_file = widget_dir / "widget.py"
        
        if not widget_file.exists():
            return None
        
        try:
            # Load the module temporarily to get metadata
            spec = importlib.util.spec_from_file_location(
                f"widgets.{widget_id}.widget", widget_file
            )
            if spec is None or spec.loader is None:
                return None
            
            module = importlib.util.module_from_spec(spec)
            sys.modules[f"widgets.{widget_id}.widget"] = module
            spec.loader.exec_module(module)
            
            # Find the widget class
            widget_class = None
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (
                    isinstance(attr, type)
                    and issubclass(attr, BaseWidget)
                    and attr is not BaseWidget
                ):
                    widget_class = attr
                    break
            
            if widget_class is None:
                return None
            
            # Extract metadata
            metadata = {
                "id": widget_class.WIDGET_ID,
                "title": widget_class.WIDGET_TITLE,
                "description": widget_class.WIDGET_DESCRIPTION,
                "version": widget_class.WIDGET_VERSION,
                "default_size": widget_class.DEFAULT_SIZE,
                "resizable": widget_class.RESIZABLE,
                "minimum_size": widget_class.MINIMUM_SIZE,
                "path": str(widget_dir),
            }
            
            self._widget_metadata[widget_id] = metadata
            return metadata
            
        except Exception as e:
            logger.error("Error getting metadata for %s: %s", widget_id, e, exc_info=True)
            return None
    
    def load_widget(
        self,
        widget_id: str,
        event_bus: EventBus,
        theme_manager: ThemeManager,
        config: Optional[dict[str, Any]] = None
    ) -> Optional[BaseWidget]:
        """
        Load a widget by ID.
        
        Args:
            widget_id: The widget identifier
            event_bus: Event bus instance
            theme_manager: Theme manager instance
            config: Optional configuration dictionary
            
        Returns:
            The loaded widget instance or None if loading failed
        """
        if widget_id in self._widget_classes:
            widget_class = self._widget_classes[widget_id]
        else:
            widget_class = self._load_widget_class(widget_id)
            if widget_class is None:
                return None
            self._widget_classes[widget_id] = widget_class
        
        # Load config if not provided
        if config is None:
            config = self.config_manager.load_widget_config(widget_id)
        
        try:
            widget = widget_class(config, event_bus, theme_manager)
            return widget
        except Exception as e:
            logger.error("Error creating widget %s: %s", widget_id, e, exc_info=True)
            return None
    
    def _load_widget_class(self, widget_id: str) -> Optional[type[BaseWidget]]:
        """
        Load a widget class by ID.
        
        Args:
            widget_id: The widget identifier
            
        Returns:
            The widget class or None if not found
        """
        widget_dir = self.widgets_dir / widget_id
        widget_file = widget_dir / "widget.py"
        
        if not widget_file.exists():
            return None
        
        module_name = f"widgets.{widget_id}.widget"
        
        try:
            # Try importing first
            try:
                module = importlib.import_module(module_name)
            except ImportError:
                # Fall back to file-based loading
                spec = importlib.util.spec_from_file_location(module_name, widget_file)
                if spec is None or spec.loader is None:
                    return None
                module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = module
                spec.loader.exec_module(module)
            
            # Find the widget class
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (
                    isinstance(attr, type)
                    and issubclass(attr, BaseWidget)
                    and attr is not BaseWidget
                ):
                    return attr
            
            return None
            
        except Exception as e:
            logger.error("Error loading widget class %s: %s", widget_id, e, exc_info=True)
            return None
    
    def reload_widget(self, widget_id: str) -> Optional[type[BaseWidget]]:
        """
        Reload a widget class (useful for development).
        
        Args:
            widget_id: The widget identifier
            
        Returns:
            The reloaded widget class or None if failed
        """
        # Remove from cache
        if widget_id in self._widget_classes:
            del self._widget_classes[widget_id]
        if widget_id in self._widget_metadata:
            del self._widget_metadata[widget_id]
        
        # Remove from sys.modules to force reload
        module_name = f"widgets.{widget_id}.widget"
        if module_name in sys.modules:
            del sys.modules[module_name]
        
        # Reload
        return self._load_widget_class(widget_id)
    
    def get_loaded_widgets(self) -> list[str]:
        """
        Get list of currently loaded widget classes.
        
        Returns:
            List of widget IDs
        """
        return list(self._widget_classes.keys())
    
    def get_available_widgets(self) -> list[str]:
        """
        Get list of all available widgets (discovered).
        
        Returns:
            List of widget IDs
        """
        return [w["id"] for w in self.discover_widgets()]


# Global widget loader instance
_global_widget_loader: Optional[WidgetLoader] = None


def get_widget_loader() -> WidgetLoader:
    """Get the global widget loader instance."""
    global _global_widget_loader
    if _global_widget_loader is None:
        _global_widget_loader = WidgetLoader()
    return _global_widget_loader


def set_widget_loader(loader: WidgetLoader) -> None:
    """Set the global widget loader instance."""
    global _global_widget_loader
    _global_widget_loader = loader