"""Configuration management using TOML files."""

# Author: Inventions4All - github:TWeb79

import logging
import os
import tomllib
from pathlib import Path
from typing import Any, Optional
import tomli_w

logger = logging.getLogger(__name__)


class ConfigManager:
    """
    Manages TOML configuration files for widgets and the application.
    
    Usage:
        config = ConfigManager()
        
        # Load app config
        app_config = config.load_app_config()
        
        # Load widget config
        widget_config = config.load_widget_config("example_clock")
        
        # Save widget config
        config.save_widget_config("example_clock", {"timezone": "UTC"})
    """
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize the config manager.
        
        Args:
            config_dir: Path to the config directory. Defaults to ./config/
        """
        if config_dir is None:
            # Default to config/ in the project root
            self.config_dir = Path(__file__).parent.parent / "config"
        else:
            self.config_dir = Path(config_dir)
        
        self._app_config: dict[str, Any] = {}
        self._widget_configs: dict[str, dict[str, Any]] = {}
    
    def _ensure_config_dir(self) -> None:
        """Ensure the config directory exists."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def load_app_config(self) -> dict[str, Any]:
        """
        Load the main application configuration.
        
        Returns:
            The app configuration dictionary
        """
        config_path = self.config_dir / "app.toml"
        
        if config_path.exists():
            try:
                with open(config_path, "rb") as f:
                    self._app_config = tomllib.load(f)
            except Exception as e:
                logger.error("Error loading app config: %s", e, exc_info=True)
                self._app_config = self._get_default_app_config()
        else:
            self._app_config = self._get_default_app_config()
            self.save_app_config()
        
        return self._app_config
    
    def save_app_config(self) -> None:
        """Save the application configuration."""
        self._ensure_config_dir()
        config_path = self.config_dir / "app.toml"
        
        try:
            with open(config_path, "wb") as f:
                tomli_w.dump(self._app_config, f)
        except Exception as e:
            logger.error("Error saving app config: %s", e, exc_info=True)
    
    def get_app_value(self, key: str, default: Any = None) -> Any:
        """
        Get a value from the app config.
        
        Args:
            key: The configuration key (supports dot notation, e.g., "window.width")
            default: Default value if key not found
            
        Returns:
            The configuration value or default
        """
        keys = key.split(".")
        value = self._app_config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set_app_value(self, key: str, value: Any) -> None:
        """
        Set a value in the app config.
        
        Args:
            key: The configuration key (supports dot notation)
            value: The value to set
        """
        keys = key.split(".")
        config = self._app_config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        self.save_app_config()
    
    def load_widget_config(self, widget_id: str) -> dict[str, Any]:
        """
        Load configuration for a specific widget.
        
        Args:
            widget_id: The widget identifier
            
        Returns:
            The widget configuration dictionary
        """
        if widget_id in self._widget_configs:
            return self._widget_configs[widget_id]
        
        widget_dir = Path(__file__).parent.parent / "widgets" / widget_id
        config_path = widget_dir / "config.toml"
        
        if config_path.exists():
            try:
                with open(config_path, "rb") as f:
                    config = tomllib.load(f)
                    self._widget_configs[widget_id] = config
                    return config
            except Exception as e:
                logger.error("Error loading widget config for %s: %s", widget_id, e, exc_info=True)
        
        return self._get_default_widget_config(widget_id)
    
    def save_widget_config(self, widget_id: str, config: dict[str, Any]) -> None:
        """
        Save configuration for a specific widget.
        
        Args:
            widget_id: The widget identifier
            config: The configuration dictionary to save
        """
        widget_dir = Path(__file__).parent.parent / "widgets" / widget_id
        widget_dir.mkdir(parents=True, exist_ok=True)
        config_path = widget_dir / "config.toml"
        
        try:
            with open(config_path, "wb") as f:
                tomli_w.dump(config, f)
            self._widget_configs[widget_id] = config
        except Exception as e:
            logger.error("Error saving widget config for %s: %s", widget_id, e, exc_info=True)
    
    def get_widget_value(self, widget_id: str, key: str, default: Any = None) -> Any:
        """
        Get a value from a widget's config.
        
        Args:
            widget_id: The widget identifier
            key: The configuration key
            default: Default value if key not found
            
        Returns:
            The configuration value or default
        """
        config = self.load_widget_config(widget_id)
        keys = key.split(".")
        value = config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set_widget_value(self, widget_id: str, key: str, value: Any) -> None:
        """
        Set a value in a widget's config.
        
        Args:
            widget_id: The widget identifier
            key: The configuration key
            value: The value to set
        """
        config = self.load_widget_config(widget_id)
        keys = key.split(".")
        current = config
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
        self.save_widget_config(widget_id, config)
    
    def _get_default_app_config(self) -> dict[str, Any]:
        """Get the default application configuration."""
        return {
            "window": {
                "width": 900,
                "height": 650,
                "x": None,
                "y": None,
            },
            "sidebar": {
                "width": 200,
                "collapsed": False,
            },
            "widgets": {},
        }
    
    def _get_default_widget_config(self, widget_id: str) -> dict[str, Any]:
        """Get the default configuration for a widget."""
        return {
            "widget": {
                "id": widget_id,
                "enabled": True,
                "visible": True,
            },
            "position": {
                "x": 50,
                "y": 50,
            },
            "size": {
                "width": 300,
                "height": 200,
            },
        }


# Global config manager instance
_global_config_manager: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """Get the global config manager instance."""
    global _global_config_manager
    if _global_config_manager is None:
        _global_config_manager = ConfigManager()
    return _global_config_manager


def set_config_manager(manager: ConfigManager) -> None:
    """Set the global config manager instance (useful for testing)."""
    global _global_config_manager
    _global_config_manager = manager