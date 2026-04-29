"""QSS stylesheet constants for WidgetShell theme."""

# Author: Inventions4All - github:TWeb79

BASE_QSS = """
/* Reset and base styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

QMainWindow,
QWidget {
    background: transparent;
    border: none;
}

/* Scrollbar styling */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: var(--scrollbar-thumb);
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: var(--scrollbar-thumb-hover);
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background: transparent;
    height: 8px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background: var(--scrollbar-thumb);
    border-radius: 4px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background: var(--scrollbar-thumb-hover);
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0;
}

QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: none;
}

/* PushButton styling */
QPushButton {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 14px;
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
}

QPushButton:hover {
    background: var(--bg-card);
    border-color: var(--border-strong);
}

QPushButton:pressed {
    background: var(--bg-primary);
}

QPushButton:disabled {
    opacity: 0.5;
}

/* Primary button variant */
QPushButton.primary {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--text-inverse);
}

QPushButton.primary:hover {
    opacity: 0.9;
}

/* Icon-only button */
QPushButton.icon-only {
    padding: 6px;
    min-width: 28px;
    min-height: 28px;
}

/* LineEdit styling */
QLineEdit {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
    selection-background-color: var(--selection-bg);
}

QLineEdit:focus {
    border-color: var(--accent);
}

QLineEdit:disabled {
    opacity: 0.5;
}

/* ComboBox styling */
QComboBox {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
}

QComboBox:hover {
    border-color: var(--border-strong);
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid var(--text-secondary);
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 6px;
    color: var(--text-primary);
    selection-background-color: var(--selection-bg);
    padding: 4px;
}

/* Slider styling */
QSlider::groove:horizontal {
    border: none;
    height: 4px;
    background: var(--border);
    border-radius: 2px;
}

QSlider::handle:horizontal {
    background: var(--accent);
    border: none;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
}

QSlider::handle:horizontal:hover {
    background: var(--accent);
    opacity: 0.8;
}

QSlider::sub-page:horizontal {
    background: var(--accent);
    border-radius: 2px;
}

/* ProgressBar styling */
QProgressBar {
    background: var(--border);
    border: none;
    border-radius: 2px;
    height: 4px;
    text-align: center;
}

QProgressBar::chunk {
    background: var(--accent);
    border-radius: 2px;
}

/* Thin progress bar variant */
QProgressBar.thin {
    height: 2px;
    border-radius: 1px;
}

QProgressBar.thin::chunk {
    border-radius: 1px;
}

/* Label styling */
QLabel {
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    background: transparent;
}

QLabel.secondary {
    color: var(--text-secondary);
}

QLabel.accent {
    color: var(--accent);
}

/* Monospace label */
QLabel.mono {
    font-family: "SF Mono", "Menlo", "Monaco", monospace;
}

/* Menu styling */
QMenu {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 4px;
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
}

QMenu::item {
    padding: 6px 24px 6px 12px;
    border-radius: 4px;
}

QMenu::item:selected {
    background: var(--selection-bg);
}

QMenu::separator {
    height: 1px;
    background: var(--border);
    margin: 4px 8px;
}

QMenu::indicator {
    width: 16px;
    height: 16px;
    margin-left: 4px;
}

/* ToolTip styling */
QToolTip {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 12px;
}

/* CheckBox styling */
QCheckBox {
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid var(--border-strong);
    background: var(--bg-secondary);
}

QCheckBox::indicator:checked {
    background: var(--accent);
    border-color: var(--accent);
}

QCheckBox::indicator:hover {
    border-color: var(--accent);
}

/* SpinBox styling */
QSpinBox,
QDoubleSpinBox {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
}

QSpinBox:focus,
QDoubleSpinBox:focus {
    border-color: var(--accent);
}

QSpinBox::up-button,
QDoubleSpinBox::up-button {
    border: none;
    width: 20px;
}

QSpinBox::down-button,
QDoubleSpinBox::down-button {
    border: none;
    width: 20px;
}

/* TextEdit styling */
QTextEdit,
QPlainTextEdit {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 8px;
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
    selection-background-color: var(--selection-bg);
}

QTextEdit:focus,
QPlainTextEdit:focus {
    border-color: var(--accent);
}

/* ListWidget styling */
QListWidget {
    background: transparent;
    border: none;
    color: var(--text-primary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
}

QListWidget::item {
    padding: 8px 12px;
    border-radius: 6px;
}

QListWidget::item:selected {
    background: var(--selection-bg);
}

QListWidget::item:hover {
    background: var(--bg-card);
}

/* GroupBox styling */
QGroupBox {
    color: var(--text-secondary);
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 11px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    border: none;
    margin-top: 12px;
    padding-top: 4px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 4px;
}

/* TabWidget styling */
QTabWidget::pane {
    border: 1px solid var(--border);
    border-radius: 8px;
    background: var(--bg-secondary);
}

QTabBar::tab {
    background: transparent;
    color: var(--text-secondary);
    padding: 8px 16px;
    font-family: ".AppleSystemUIFont", "SF Pro Text", -apple-system, sans-serif;
    font-size: 13px;
    border-bottom: 2px solid transparent;
}

QTabBar::tab:selected {
    color: var(--text-primary);
    border-bottom-color: var(--accent);
}

QTabBar::tab:hover {
    color: var(--text-primary);
}

/* Dialog styling */
QDialog {
    background: var(--bg-primary);
}

QDialogButtonBox {
    button-layout: 0;  /* Mac: Ok on left, Cancel on right */
}
"""
