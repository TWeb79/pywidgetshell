"""Thread-safe event bus for widget communication."""

# Author: Inventions4All - github:TWeb79

import logging
import threading
from typing import Callable, Any
from collections import defaultdict

logger = logging.getLogger(__name__)


class EventBus:
    """
    A thread-safe publish/subscribe event bus for widget communication.
    
    Usage:
        # Subscribe to an event
        def on_click(data):
            print(f"Clicked: {data}")
        
        event_bus.subscribe("button.clicked", on_click)
        
        # Publish an event
        event_bus.publish("button.clicked", {"x": 10, "y": 20})
        
        # Unsubscribe
        event_bus.unsubscribe("button.clicked", on_click)
    """
    
    def __init__(self):
        self._subscribers: dict[str, list[tuple[Callable, str]]] = defaultdict(list)
        self._lock = threading.RLock()
        self._event_queue: list[tuple[str, Any]] = []
        self._processing = False
    
    def subscribe(self, event_name: str, callback: Callable, subscriber_id: str = "") -> None:
        """
        Subscribe to an event.
        
        Args:
            event_name: The name of the event to subscribe to
            callback: The function to call when the event is published
            subscriber_id: Optional identifier for the subscriber (useful for unsubscribing)
        """
        with self._lock:
            self._subscribers[event_name].append((callback, subscriber_id))
    
    def unsubscribe(self, event_name: str, callback: Callable) -> None:
        """
        Unsubscribe from an event.
        
        Args:
            event_name: The name of the event to unsubscribe from
            callback: The callback function to remove
        """
        with self._lock:
            if event_name in self._subscribers:
                self._subscribers[event_name] = [
                    (cb, sid) for cb, sid in self._subscribers[event_name]
                    if cb != callback
                ]
    
    def unsubscribe_all(self, subscriber_id: str) -> None:
        """
        Unsubscribe all callbacks for a given subscriber ID.
        
        Args:
            subscriber_id: The subscriber ID to remove
        """
        with self._lock:
            for event_name in list(self._subscribers.keys()):
                self._subscribers[event_name] = [
                    (cb, sid) for cb, sid in self._subscribers[event_name]
                    if sid != subscriber_id
                ]
    
    def publish(self, event_name: str, data: Any = None) -> None:
        """
        Publish an event to all subscribers.
        
        Args:
            event_name: The name of the event to publish
            data: Optional data to pass to the callbacks
        """
        with self._lock:
            subscribers = list(self._subscribers.get(event_name, []))
        
        # Call callbacks outside the lock to prevent deadlocks
        for callback, _ in subscribers:
            try:
                callback(data)
            except Exception as e:
                # Log error but don't break other subscribers
                logger.error("Error in event handler for '%s': %s", event_name, e, exc_info=True)
    
    def publish_async(self, event_name: str, data: Any = None) -> None:
        """
        Queue an event for asynchronous processing.
        
        Events are processed in the order they were queued.
        
        Args:
            event_name: The name of the event to publish
            data: Optional data to pass to the callbacks
        """
        with self._lock:
            self._event_queue.append((event_name, data))
    
    def process_queue(self) -> int:
        """
        Process all queued events.
        
        Returns:
            The number of events processed
        """
        with self._lock:
            if self._processing:
                return 0
            self._processing = True
            events = list(self._event_queue)
            self._event_queue.clear()
        
        count = 0
        try:
            for event_name, data in events:
                self.publish(event_name, data)
                count += 1
        finally:
            with self._lock:
                self._processing = False
        
        return count
    
    def clear(self) -> None:
        """Clear all subscriptions and queued events."""
        with self._lock:
            self._subscribers.clear()
            self._event_queue.clear()
    
    def get_subscribers(self, event_name: str) -> list[str]:
        """
        Get the subscriber IDs for an event.
        
        Args:
            event_name: The event name to query
            
        Returns:
            List of subscriber IDs
        """
        with self._lock:
            return [sid for _, sid in self._subscribers.get(event_name, [])]


# Global event bus instance
_global_event_bus: EventBus | None = None


def get_event_bus() -> EventBus:
    """Get the global event bus instance."""
    global _global_event_bus
    if _global_event_bus is None:
        _global_event_bus = EventBus()
    return _global_event_bus


def set_event_bus(bus: EventBus) -> None:
    """Set the global event bus instance (useful for testing)."""
    global _global_event_bus
    _global_event_bus = bus


# Standard event names
class Events:
    """Standard event names used by WidgetShell."""
    
    # Theme events
    THEME_CHANGED = "theme.changed"
    
    # Widget events
    WIDGET_ADDED = "widget.added"
    WIDGET_REMOVED = "widget.removed"
    WIDGET_VISIBILITY_CHANGED = "widget.visibility_changed"
    WIDGET_CONFIG_CHANGED = "widget.config_changed"
    
    # System events
    SYSTEM_WAKE = "system.wake"
    SYSTEM_SLEEP = "system.sleep"
    
    # App events
    APP_QUIT = "app.quit"
    APP_SHOW = "app.show"
    APP_HIDE = "app.hide"
    APP_PREFERENCES = "app.preferences"