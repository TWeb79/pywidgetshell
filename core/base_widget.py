"""Abstract base widget class for all WidgetShell widgets."""

# Author: Inventions4All - github:TWeb79

from abc import ABC, abstractmethod
from typing import Any, Optional, TYPE_CHECKING

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import pyqtSignal, QSize

if TYPE_CHECKING:
    from core.event_bus import EventBus
    from core.config_manager import ConfigManager
    from core.theme import ThemeManager


class BaseWidget(ABC, QWidget):
    """
    Abstract base class for all WidgetShell widgets.
    
    Widgets must inherit from this class and implement the required methods.
    
    Class Attributes:
        WIDGET_ID: Unique identifier for the widget
        WIDGET_TITLE: Display name for the widget
        WIDGET_DESCRIPTION: Brief description of the widget
        WIDGET_VERSION: Version string
        DEFAULT_SIZE: Default widget size (width, height)
        RESIZABLE: Whether the widget can be resized
        MINIMUM_SIZE: Minimum allowed size (width, height)
    
    Usage:
        class MyWidget(BaseWidget):
            WIDGET_ID = "my_widget"
            WIDGET_TITLE = "My Widget"
            WIDGET_DESCRIPTION = "A sample widget"
            DEFAULT_SIZE = (300, 200)
            
            def setup_ui(self):
                layout = QVBoxLayout(self)
                self.label = QLabel("Hello")
                layout.addWidget(self.label)
            
            def on_start(self):
                self.timer = QTimer()
                self.timer.timeout.connect(self.update)
                self.timer.start(1000)
            
            def on_stop(self):
                self.timer.stop()
    """
    
    # Widget metadata - override in subclasses
    WIDGET_ID: str = "unnamed"
    WIDGET_TITLE: str = "Unnamed Widget"
    WIDGET_DESCRIPTION: str = ""
    WIDGET_VERSION: str = "1.0.0"
    DEFAULT_SIZE: tuple[int, int] = (300, 200)
    RESIZABLE: bool = True
    MINIMUM_SIZE: tuple[int, int] = (200, 120)
    
    # Signals
    config_changed = pyqtSignal(dict)
    visibility_changed = pyqtSignal(bool)
    
    def __init__(
        self,
        config: dict[str, Any],
        event_bus: "EventBus",
        theme_manager: "ThemeManager",
        parent: Optional[QWidget] = None
    ):
        """
        Initialize the widget.
        
        Args:
            config: Widget configuration dictionary
            event_bus: Event bus for pub/sub communication
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.config = config
        self.event_bus = event_bus
        self.theme_manager = theme_manager
        self._is_visible = True
        self._is_running = False
        
        # Set widget ID as object name for styling
        self.setObjectName(f"widget_{self.WIDGET_ID}")
        
        # Apply default size
        width, height = self.DEFAULT_SIZE
        self.resize(width, height)
        
        # Set minimum size
        min_w, min_h = self.MINIMUM_SIZE
        self.setMinimumSize(min_w, min_h)
        
        # Setup UI
        self.setup_ui()
    
    @abstractmethod
    def setup_ui(self) -> None:
        """
        Set up the widget's UI.
        
        This method is called once during initialization.
        Implement to create and layout your widget's UI components.
        """
        ...
    
    @abstractmethod
    def on_start(self) -> None:
        """
        Called when the widget should start its operations.
        
        This is called when the widget becomes active.
        Start timers, threads, or other background operations here.
        """
        ...
    
    @abstractmethod
    def on_stop(self) -> None:
        """
        Called when the widget should stop its operations.
        
        This is called when the widget is being removed or the app is closing.
        Stop timers, threads, or cleanup here.
        """
        ...
    
    def on_config_changed(self, new_config: dict[str, Any]) -> None:
        """
        Called when the widget's configuration changes.
        
        Args:
            new_config: The new configuration dictionary
        """
        self.config = new_config
        self.config_changed.emit(new_config)
    
    def on_theme_changed(self, is_dark: bool) -> None:
        """
        Called when the system theme changes.
        
        Args:
            is_dark: True if dark mode is now active
        """
        pass
    
    def on_system_wake(self) -> None:
        """
        Called when the system wakes from sleep.
        
        Override to refresh data or restart operations after sleep.
        """
        pass
    
    def on_show(self) -> None:
        """
        Called when the widget becomes visible.
        
        Override to resume operations when shown.
        """
        pass
    
    def on_hide(self) -> None:
        """
        Called when the widget becomes hidden.
        
        Override to pause operations when hidden.
        """
        pass
    
    def is_visible(self) -> bool:
        """Check if the widget is currently visible."""
        return self._is_visible
    
    def set_visible(self, visible: bool) -> None:
        """
        Set the widget's visibility.
        
        Args:
            visible: Whether the widget should be visible
        """
        if self._is_visible != visible:
            self._is_visible = visible
            self.visibility_changed.emit(visible)
            if visible:
                self.on_show()
            else:
                self.on_hide()
    
    def is_running(self) -> bool:
        """Check if the widget is currently running."""
        return self._is_running
    
    def start(self) -> None:
        """Start the widget's operations."""
        if not self._is_running:
            self._is_running = True
            self.on_start()
    
    def stop(self) -> None:
        """Stop the widget's operations."""
        if self._is_running:
            self._is_running = False
            self.on_stop()
    
    def get_config_value(self, key: str, default: Any = None) -> Any:
        """
        Get a value from the widget's configuration.
        
        Args:
            key: Configuration key (supports dot notation)
            default: Default value if key not found
            
        Returns:
            The configuration value or default
        """
        keys = key.split(".")
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set_config_value(self, key: str, value: Any) -> None:
        """
        Set a value in the widget's configuration.
        
        Args:
            key: Configuration key (supports dot notation)
            value: The value to set
        """
        keys = key.split(".")
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def subscribe(self, event_name: str, callback, subscriber_id: str = "") -> None:
        """
        Subscribe to an event on the event bus.
        
        Args:
            event_name: The event to subscribe to
            callback: Function to call when event is published
            subscriber_id: Optional ID for this subscriber
        """
        self.event_bus.subscribe(event_name, callback, subscriber_id or self.WIDGET_ID)
    
    def unsubscribe(self, event_name: str, callback) -> None:
        """
        Unsubscribe from an event.
        
        Args:
            event_name: The event to unsubscribe from
            callback: The callback to remove
        """
        self.event_bus.unsubscribe(event_name, callback)
    
    def publish(self, event_name: str, data: Any = None) -> None:
        """
        Publish an event on the event bus.
        
        Args:
            event_name: The event to publish
            data: Optional data to send with the event
        """
        self.event_bus.publish(event_name, data)
    
    def get_preferred_size(self) -> QSize:
        """
        Get the widget's preferred size.
        
        Returns:
            The preferred QSize for this widget
        """
        return QSize(*self.DEFAULT_SIZE)
    
    def get_metadata(self) -> dict[str, Any]:
        """
        Get the widget's metadata.
        
        Returns:
            Dictionary containing widget metadata
        """
        return {
            "id": self.WIDGET_ID,
            "title": self.WIDGET_TITLE,
            "description": self.WIDGET_DESCRIPTION,
            "version": self.WIDGET_VERSION,
            "default_size": self.DEFAULT_SIZE,
            "resizable": self.RESIZABLE,
            "minimum_size": self.MINIMUM_SIZE,
        }
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.WIDGET_ID!r} title={self.WIDGET_TITLE!r}>"