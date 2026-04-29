"""Main container window for WidgetShell."""

# Author: Inventions4All - github:TWeb79

from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QListWidget, QListWidgetItem, QMenu,
    QPropertyAnimation, QEasingCurve, QSizePolicy
)
from PyQt6.QtCore import Qt, QPoint, QSize, QPropertyAnimation, pyqtSignal
from PyQt6.QtGui import QFont

from core.base_widget import BaseWidget
from core.config_manager import ConfigManager
from core.event_bus import EventBus, Events
from core.theme import ThemeManager, get_theme_manager
from core.widget_card import WidgetCard


class MainWindow(QWidget):
    """
    Main container window for WidgetShell.
    
    Features:
    - Collapsible sidebar with widget list
    - Free-form canvas for widget cards
    - Drag-to-reorder widgets
    - Snap-to-grid positioning
    - macOS-native appearance
    """
    
    # Signals
    widget_added = pyqtSignal(str)  # widget_id
    widget_removed = pyqtSignal(str)  # widget_id
    widget_visibility_changed = pyqtSignal(str, bool)  # widget_id, visible
    
    def __init__(
        self,
        event_bus: EventBus,
        config_manager: ConfigManager,
        theme_manager: ThemeManager,
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)
        self.event_bus = event_bus
        self.config_manager = config_manager
        self.theme_manager = theme_manager
        self._widgets: dict[str, BaseWidget] = {}
        self._widget_cards: dict[str, WidgetCard] = {}
        self._sidebar_collapsed = False
        
        self._setup_ui()
        self._apply_styling()
        self._load_saved_state()
        
        # Subscribe to events
        self.event_bus.subscribe(Events.THEME_CHANGED, self._on_theme_changed)
        self.event_bus.subscribe(Events.SYSTEM_WAKE, self._on_system_wake)
    
    def _setup_ui(self) -> None:
        """Set up the main window UI."""
        # Main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        self._sidebar = QWidget()
        self._sidebar.setFixedWidth(200)
        self._setup_sidebar()
        main_layout.addWidget(self._sidebar)
        
        # Canvas area
        self._canvas = QWidget()
        self._canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self._setup_canvas()
        main_layout.addWidget(self._canvas)
    
    def _setup_sidebar(self) -> None:
        """Set up the sidebar."""
        sidebar_layout = QVBoxLayout(self._sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        
        # Header
        header = QWidget()
        header.setFixedHeight(52)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 0, 8, 0)
        
        logo_label = QLabel("⚡")
        logo_label.setFont(QFont(".AppleSystemUIFont", 20))
        header_layout.addWidget(logo_label)
        
        title_label = QLabel("WidgetShell")
        title_label.setFont(QFont(".AppleSystemUIFont", 14, QFont.Weight.Semibold))
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Collapse button
        self._sidebar_toggle = QPushButton("◀")
        self._sidebar_toggle.setFixedSize(24, 24)
        self._sidebar_toggle.clicked.connect(self._toggle_sidebar)
        header_layout.addWidget(self._sidebar_toggle)
        
        sidebar_layout.addWidget(header)
        
        # Widget list
        self._widget_list = QListWidget()
        self._widget_list.setSpacing(4)
        self._widget_list.itemClicked.connect(self._on_widget_item_clicked)
        sidebar_layout.addWidget(self._widget_list)
        
        # Footer
        footer = QWidget()
        footer.setFixedHeight(44)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(12, 0, 12, 0)
        
        add_btn = QPushButton("+ Add Widget")
        add_btn.setFont(QFont(".AppleSystemUIFont", 12))
        add_btn.clicked.connect(self._show_add_widget_menu)
        footer_layout.addWidget(add_btn)
        
        sidebar_layout.addWidget(footer)
    
    def _setup_canvas(self) -> None:
        """Set up the widget canvas."""
        canvas_layout = QVBoxLayout(self._canvas)
        canvas_layout.setContentsMargins(16, 16, 16, 16)
        
        # Scroll area for widgets
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        self._canvas_container = QWidget()
        self._canvas_layout = QVBoxLayout(self._canvas_container)
        self._canvas_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self._canvas_layout.setSpacing(16)
        
        scroll.setWidget(self._canvas_container)
        canvas_layout.addWidget(scroll)
    
    def _apply_styling(self) -> None:
        """Apply styling to the window."""
        is_dark = self.theme_manager.is_dark_mode()
        tokens = self.theme_manager.get_tokens()
        
        # Sidebar
        sidebar_bg = tokens.get("--bg-sidebar", "rgba(30,30,32,0.95)")
        self._sidebar.setStyleSheet(f"""
            QWidget {{
                background: {sidebar_bg};
            }}
        """)
        
        # Widget list
        self._widget_list.setStyleSheet("""
            QListWidget {
                background: transparent;
                border: none;
                padding: 8px;
            }
            QListWidget::item {
                padding: 8px 12px;
                border-radius: 6px;
                margin: 2px 0;
            }
            QListWidget::item:selected {
                background: rgba(255, 255, 255, 0.1);
            }
            QListWidget::item:hover {
                background: rgba(255, 255, 255, 0.05);
            }
        """)
        
        # Canvas
        canvas_bg = tokens.get("--bg-primary", "#1c1c1e")
        self._canvas.setStyleSheet(f"""
            QWidget {{
                background: {canvas_bg};
            }}
        """)
    
    def _toggle_sidebar(self) -> None:
        """Toggle the sidebar collapsed state."""
        self._sidebar_collapsed = not self._sidebar_collapsed
        
        # Animate width
        target_width = 0 if self._sidebar_collapsed else 200
        
        self._animation = QPropertyAnimation(self._sidebar, b"maximumWidth")
        self._animation.setDuration(200)
        self._animation.setStartValue(self._sidebar.width())
        self._animation.setEndValue(target_width)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self._animation.start()
        
        self._sidebar_toggle.setText("▶" if self._sidebar_collapsed else "◀")
    
    def _on_widget_item_clicked(self, item) -> None:
        """Handle widget list item click."""
        widget_id = item.data(Qt.ItemDataRole.UserRole)
        if widget_id in self._widget_cards:
            card = self._widget_cards[widget_id]
            # Toggle visibility
            visible = not card.isVisible()
            card.setVisible(visible)
            self.widget_visibility_changed.emit(widget_id, visible)
    
    def _show_add_widget_menu(self) -> None:
        """Show the add widget menu."""
        from core.widget_loader import get_widget_loader
        
        loader = get_widget_loader()
        available = loader.discover_widgets()
        
        menu = QMenu(self)
        for widget_info in available:
            if widget_info["id"] not in self._widgets:
                action = menu.addAction(widget_info["title"])
                action.triggered.connect(
                    lambda checked, wid=widget_info["id"]: self.add_widget(wid)
                )
        
        if not menu.actions():
            menu.addAction("No widgets available")
        
        menu.exec(self.sender().mapToGlobal(QPoint(0, 0)))
    
    def add_widget(self, widget_id: str) -> bool:
        """
        Add a widget to the canvas.
        
        Args:
            widget_id: The widget identifier
            
        Returns:
            True if widget was added successfully
        """
        if widget_id in self._widgets:
            return False
        
        from core.widget_loader import get_widget_loader
        
        loader = get_widget_loader()
        widget = loader.load_widget(widget_id, self.event_bus, self.theme_manager)
        
        if widget is None:
            return False
        
        self._widgets[widget_id] = widget
        
        # Create card
        card = WidgetCard(widget, self.theme_manager)
        card.moved.connect(lambda pos: self._save_widget_position(widget_id, pos))
        card.menu_requested.connect(lambda action: self._handle_widget_menu(widget_id, action))
        self._widget_cards[widget_id] = card

        # Add to canvas
        self._canvas_layout.addWidget(card)
        
        # Add to sidebar list
        item = QListWidgetItem(widget.WIDGET_TITLE)
        item.setData(Qt.ItemDataRole.UserRole, widget_id)
        self._widget_list.addItem(item)
        
        # Start widget
        widget.start()
        
        self.widget_added.emit(widget_id)
        return True
    
    def remove_widget(self, widget_id: str) -> None:
        """
        Remove a widget from the canvas.
        
        Args:
            widget_id: The widget identifier
        """
        if widget_id not in self._widgets:
            return
        
        widget = self._widgets[widget_id]
        widget.stop()
        
        # Remove card
        if widget_id in self._widget_cards:
            card = self._widget_cards[widget_id]
            card.deleteLater()
            del self._widget_cards[widget_id]
        
        # Remove from sidebar list
        for i in range(self._widget_list.count()):
            item = self._widget_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == widget_id:
                self._widget_list.takeItem(i)
                break
        
        del self._widgets[widget_id]
        self.widget_removed.emit(widget_id)
    
    def _handle_widget_menu(self, widget_id: str, action: str) -> None:
        """Handle widget card menu actions."""
        if action == "settings":
            self._show_widget_settings(widget_id)
        elif action == "reload":
            self._reload_widget(widget_id)
        elif action == "remove":
            self.remove_widget(widget_id)
    
    def _show_widget_settings(self, widget_id: str) -> None:
        """Show widget settings dialog."""
        # TODO: Implement settings dialog
        pass
    
    def _reload_widget(self, widget_id: str) -> None:
        """Reload a widget."""
        if widget_id not in self._widgets:
            return
        
        # Store position
        card = self._widget_cards[widget_id]
        pos = card.pos()
        size = card.size()
        
        # Remove and re-add
        self.remove_widget(widget_id)
        self.add_widget(widget_id)
        
        # Restore position
        if widget_id in self._widget_cards:
            self._widget_cards[widget_id].move(pos)
            self._widget_cards[widget_id].resize(size)
    
    def _save_widget_position(self, widget_id: str, pos: QPoint) -> None:
        """Save widget position to config."""
        self.config_manager.set_widget_value(widget_id, "position.x", pos.x())
        self.config_manager.set_widget_value(widget_id, "position.y", pos.y())
    
    def _load_saved_state(self) -> None:
        """Load saved widget positions and visibility."""
        # Load enabled widgets from config
        widgets_config = self.config_manager.get_app_value("widgets", {})
        
        for widget_id, widget_state in widgets_config.items():
            if widget_state.get("enabled", True):
                if self.add_widget(widget_id):
                    # Restore position
                    if widget_id in self._widget_cards:
                        card = self._widget_cards[widget_id]
                        x = widget_state.get("position", {}).get("x", 50)
                        y = widget_state.get("position", {}).get("y", 50)
                        card.move(x, y)
                        
                        # Restore visibility
                        visible = widget_state.get("visible", True)
                        card.setVisible(visible)
    
    def _on_theme_changed(self, is_dark: bool) -> None:
        """Handle theme change."""
        self.theme_manager.set_dark_mode(is_dark)
        self._apply_styling()
        
        # Refresh all widget cards
        for card in self._widget_cards.values():
            card.refresh_styling()
    
    def _on_system_wake(self, data=None) -> None:
        """Handle system wake."""
        for widget in self._widgets.values():
            widget.on_system_wake()
    
    def show_all_widgets(self) -> None:
        """Show all widgets."""
        for widget_id, card in self._widget_cards.items():
            card.setVisible(True)
            self.widget_visibility_changed.emit(widget_id, True)
    
    def hide_all_widgets(self) -> None:
        """Hide all widgets."""
        for widget_id, card in self._widget_cards.items():
            card.setVisible(False)
            self.widget_visibility_changed.emit(widget_id, False)
    
    def get_widget_ids(self) -> list[str]:
        """Get list of loaded widget IDs."""
        return list(self._widgets.keys())
    
    def get_widget(self, widget_id: str) -> Optional[BaseWidget]:
        """Get a widget by ID."""
        return self._widgets.get(widget_id)
    
    def save_state(self) -> None:
        """Save current state to config."""
        widgets_state = {}
        
        for widget_id, widget in self._widgets.items():
            card = self._widget_cards.get(widget_id)
            widgets_state[widget_id] = {
                "enabled": True,
                "visible": card.isVisible() if card else True,
                "position": {
                    "x": card.x() if card else 50,
                    "y": card.y() if card else 50,
                },
                "size": {
                    "width": card.width() if card else widget.DEFAULT_SIZE[0],
                    "height": card.height() if card else widget.DEFAULT_SIZE[1],
                },
            }
        
        self.config_manager.set_app_value("widgets", widgets_state)
    
    def closeEvent(self, event) -> None:
        """Handle window close."""
        self.save_state()
        
        # Stop all widgets
        for widget in self._widgets.values():
            widget.stop()
        
        super().closeEvent(event)