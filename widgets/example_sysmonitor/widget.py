"""Example system monitor widget for WidgetShell."""

# Author: Inventions4All - github:TWeb79

import logging
import psutil
from typing import Any

from PyQt6.QtWidgets import QVBoxLayout, QLabel, QProgressBar, QWidget, QHBoxLayout
from PyQt6.QtCore import QTimer, Qt, QThread, pyqtSignal, QObject
from PyQt6.QtGui import QFont

from core.base_widget import BaseWidget

logger = logging.getLogger(__name__)


class SystemMonitorWorker(QObject):
    """Worker thread for system monitoring."""
    
    finished = pyqtSignal()
    cpu_updated = pyqtSignal(float)
    memory_updated = pyqtSignal(float, float)  # used, total
    disk_updated = pyqtSignal(float, float)  # used, total


class SystemMonitorWidget(BaseWidget):
    """
    A system monitor widget that displays CPU, RAM, and disk usage.
    
    Features:
    - CPU usage with progress bar
    - RAM usage with progress bar
    - Disk usage with progress bar
    - macOS-style segmented progress bars
    - Updates off the main thread
    """
    
    WIDGET_ID = "example_sysmonitor"
    WIDGET_TITLE = "System Monitor"
    WIDGET_DESCRIPTION = "Display CPU, RAM, and disk usage"
    WIDGET_VERSION = "1.0.0"
    DEFAULT_SIZE = (250, 180)
    MINIMUM_SIZE = (200, 140)
    
    def setup_ui(self) -> None:
        """Set up the widget's UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # CPU section
        cpu_widget = self._create_metric_widget("CPU", "#0a84ff")
        self._cpu_bar = cpu_widget["bar"]
        self._cpu_label = cpu_widget["label"]
        layout.addWidget(cpu_widget["container"])
        
        # Memory section
        mem_widget = self._create_metric_widget("Memory", "#30d158")
        self._mem_bar = mem_widget["bar"]
        self._mem_label = mem_widget["label"]
        layout.addWidget(mem_widget["container"])
        
        # Disk section
        disk_widget = self._create_metric_widget("Disk", "#ff9f0a")
        self._disk_bar = disk_widget["bar"]
        self._disk_label = disk_widget["label"]
        layout.addWidget(disk_widget["container"])
        
        layout.addStretch()
        
        # Apply initial styling
        self._apply_styling()
    
    def _create_metric_widget(self, name: str, accent_color: str) -> dict:
        """Create a metric display widget."""
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(4)
        container_layout.setContentsMargins(0, 0, 0, 0)
        
        # Header with name and value
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        name_label = QLabel(name)
        name_label.setFont(QFont(".AppleSystemUIFont", 11, QFont.Weight.Medium))
        header_layout.addWidget(name_label)
        
        header_layout.addStretch()
        
        value_label = QLabel("0%")
        value_label.setFont(QFont("SF Mono", 11))
        value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        header_layout.addWidget(value_label)
        
        container_layout.addWidget(header)
        
        # Progress bar
        bar = QProgressBar()
        bar.setFixedHeight(6)
        bar.setTextVisible(False)
        bar.setOrientation(Qt.Orientation.Horizontal)
        container_layout.addWidget(bar)
        
        return {
            "container": container,
            "bar": bar,
            "label": value_label,
            "name": name_label,
            "accent_color": accent_color
        }
    
    def on_start(self) -> None:
        """Start the system monitor."""
        # Set up worker thread
        self._worker = SystemMonitorWorker()
        self._thread = QThread()
        self._worker.moveToThread(self._thread)
        
        # Connect signals
        self._thread.started.connect(self._worker_loop)
        self._worker.cpu_updated.connect(self._update_cpu)
        self._worker.memory_updated.connect(self._update_memory)
        self._worker.disk_updated.connect(self._update_disk)
        
        # Start thread
        self._thread.start()
    
    def _worker_loop(self) -> None:
        """Worker loop that runs in a separate thread."""
        while self._thread.isRunning():
            try:
                # CPU
                cpu = psutil.cpu_percent(interval=0.5)
                self._worker.cpu_updated.emit(cpu)
                
                # Memory
                mem = psutil.virtual_memory()
                self._worker.memory_updated.emit(mem.used, mem.total)
                
                # Disk
                disk_path = self.get_config_value("disk_path", "/")
                disk = psutil.disk_usage(disk_path)
                self._worker.disk_updated.emit(disk.used, disk.total)
                
            except Exception as e:
                logger.error("Error in system monitor: %s", e, exc_info=True)
    
    def on_stop(self) -> None:
        """Stop the system monitor."""
        if hasattr(self, "_thread"):
            self._thread.quit()
            self._thread.wait(1000)
    
    def on_theme_changed(self, is_dark: bool) -> None:
        """Handle theme change."""
        self._apply_styling()
    
    def _update_cpu(self, value: float) -> None:
        """Update CPU display."""
        self._cpu_bar.setValue(int(value))
        self._cpu_label.setText(f"{value:.1f}%")
    
    def _update_memory(self, used: float, total: float) -> None:
        """Update memory display."""
        if total > 0:
            percentage = (used / total) * 100
            self._mem_bar.setValue(int(percentage))
            self._mem_label.setText(f"{percentage:.1f}%")
    
    def _update_disk(self, used: float, total: float) -> None:
        """Update disk display."""
        if total > 0:
            percentage = (used / total) * 100
            self._disk_bar.setValue(int(percentage))
            self._disk_label.setText(f"{percentage:.1f}%")
    
    def _apply_styling(self) -> None:
        """Apply styling based on current theme."""
        tokens = self.theme_manager.get_tokens()
        
        text_color = tokens.get("--text-primary", "rgba(255,255,255,0.9)")
        secondary_color = tokens.get("--text-secondary", "rgba(255,255,255,0.5)")
        accent = tokens.get("--accent", "#0a84ff")
        
        # Style progress bars with macOS look
        for metric in [self._cpu_bar, self._mem_bar, self._disk_bar]:
            metric.setStyleSheet(f"""
                QProgressBar {{
                    border: none;
                    border-radius: 3px;
                    background: rgba(255, 255, 255, 0.1);
                    min-height: 6px;
                }}
                QProgressBar::chunk {{
                    border-radius: 3px;
                    background: {accent};
                }}
            """)