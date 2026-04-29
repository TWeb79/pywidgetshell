"""Widget card component for displaying widgets in the canvas."""

# Author: Inventions4All - github:TWeb79

from typing import Optional
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMenu
from PyQt6.QtCore import Qt, QPoint, QSize, QRect, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt6.QtGui import QFont, QPainter, QBrush, QPen, QColor

from core.base_widget import BaseWidget
from core.theme import ThemeManager


class WidgetCard(QWidget):
    """
    A card container for a widget with title bar and controls.

    Features:
    - Translucent title bar with widget name
    - Three-dot menu button
    - Collapse/expand toggle
    - Drag handle for repositioning
    - Resize handles from corners/edges
    """

    # Signals
    moved = pyqtSignal(QPoint)
    resized = pyqtSignal(QSize)
    menu_requested = pyqtSignal(str)  # "settings", "reload", "remove"
    collapse_toggled = pyqtSignal(bool)

    def __init__(
        self,
        widget: BaseWidget,
        theme_manager: ThemeManager,
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)
        self.widget = widget
        self.theme_manager = theme_manager
        self._is_collapsed = False
        self._is_dragging = False
        self._drag_offset = QPoint()

        self._setup_ui()
        self._apply_styling()

    def _setup_ui(self) -> None:
        """Set up the card UI."""
        self.setFixedSize(*self.widget.DEFAULT_SIZE)
        self.setMinimumSize(*self.widget.MINIMUM_SIZE)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Title bar
        self._title_bar = QWidget()
        self._title_bar.setFixedHeight(32)
        self._title_bar.setCursor(Qt.CursorShape.SizeAllCursor)
        title_layout = QHBoxLayout(self._title_bar)
        title_layout.setContentsMargins(12, 0, 8, 0)
        title_layout.setSpacing(8)

        # Widget title
        self._title_label = QLabel(self.widget.WIDGET_TITLE)
        self._title_label.setFont(QFont(".AppleSystemUIFont", 12, QFont.Weight.Medium))
        title_layout.addWidget(self._title_label)

        title_layout.addStretch()

        # Collapse button
        self._collapse_btn = QPushButton("−")
        self._collapse_btn.setFixedSize(20, 20)
        self._collapse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._collapse_btn.clicked.connect(self._toggle_collapse)
        title_layout.addWidget(self._collapse_btn)

        # Menu button (three dots)
        self._menu_btn = QPushButton("⋯")
        self._menu_btn.setFixedSize(20, 20)
        self._menu_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._menu_btn.clicked.connect(self._show_menu)
        title_layout.addWidget(self._menu_btn)

        layout.addWidget(self._title_bar)

        # Widget container
        self._widget_container = QWidget()
        self._widget_container.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        layout.addWidget(self._widget_container)

        # Place widget in container
        widget_layout = QVBoxLayout(self._widget_container)
        widget_layout.setContentsMargins(8, 4, 8, 8)
        widget_layout.setSpacing(0)
        widget_layout.addWidget(self.widget)

    def _apply_styling(self) -> None:
        """Apply styling to the card."""
        is_dark = self.theme_manager.is_dark_mode()
        tokens = self.theme_manager.get_tokens()

        # Card background
        bg_color = tokens.get("--bg-card", "rgba(44,44,46,0.85)")
        border_color = tokens.get("--border", "rgba(255,255,255,0.1)")

        self._title_bar.setStyleSheet(f"""
            QWidget {{
                background: {bg_color};
                border-bottom: 1px solid {border_color};
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }}
        """)

        self._widget_container.setStyleSheet(f"""
            QWidget {{
                background: {bg_color};
                border-bottom-left-radius: 12px;
                border-bottom-right-radius: 12px;
            }}
        """)

        # Title label
        text_color = tokens.get("--text-primary", "rgba(255,255,255,0.9)")
        self._title_label.setStyleSheet(f"color: {text_color}; background: transparent;")

        # Buttons
        btn_color = tokens.get("--text-secondary", "rgba(255,255,255,0.5)")
        self._collapse_btn.setStyleSheet(f"""
            QPushButton {{
                color: {btn_color};
                background: transparent;
                border: none;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                color: {text_color};
            }}
        """)
        self._menu_btn.setStyleSheet(f"""
            QPushButton {{
                color: {btn_color};
                background: transparent;
                border: none;
                font-size: 16px;
            }}
            QPushButton:hover {{
                color: {text_color};
            }}
        """)

    def _toggle_collapse(self) -> None:
        """Toggle the collapsed state."""
        self._is_collapsed = not self._is_collapsed

        # Animate height change
        target_height = 32 if self._is_collapsed else self.widget.DEFAULT_SIZE[1]

        self._animation = QPropertyAnimation(self, b"maximumHeight")
        self._animation.setDuration(200)
        self._animation.setStartValue(self.height())
        self._animation.setEndValue(target_height)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self._animation.start()

        self._collapse_btn.setText("+" if self._is_collapsed else "−")
        self.collapse_toggled.emit(self._is_collapsed)

    def _show_menu(self) -> None:
        """Show the context menu."""
        menu = QMenu(self)
        menu.addAction("Settings...", lambda: self.menu_requested.emit("settings"))
        menu.addAction("Reload", lambda: self.menu_requested.emit("reload"))
        menu.addSeparator()
        menu.addAction("Remove", lambda: self.menu_requested.emit("remove"))
        menu.exec(self._menu_btn.mapToGlobal(QPoint(0, self._menu_btn.height())))

    def mousePressEvent(self, event) -> None:
        """Handle mouse press for dragging."""
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position()

            # Check if clicking on title bar
            if pos.y() <= self._title_bar.height():
                self._is_dragging = True
                self._drag_offset = pos.toPoint()
                self.raise_()

    def mouseMoveEvent(self, event) -> None:
        """Handle mouse move for dragging."""
        if self._is_dragging:
            new_pos = self.mapToParent(event.position().toPoint() - self._drag_offset)
            self.move(new_pos)
            self.moved.emit(new_pos)

    def mouseReleaseEvent(self, event) -> None:
        """Handle mouse release."""
        self._is_dragging = False

    def paintEvent(self, event) -> None:
        """Custom paint for rounded corners and border."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        tokens = self.theme_manager.get_tokens()
        bg_color = QColor(tokens.get("--bg-card", "rgba(44,44,46,0.85)"))
        border_color = QColor(tokens.get("--border", "rgba(255,255,255,0.1)"))

        # Draw rounded rectangle
        rect = self.rect().adjusted(1, 1, -1, -1)
        painter.setBrush(QBrush(bg_color))
        painter.setPen(QPen(border_color, 1))
        painter.drawRoundedRect(rect, 12, 12)

    def refresh_styling(self) -> None:
        """Refresh the card styling (called on theme change)."""
        self._apply_styling()
