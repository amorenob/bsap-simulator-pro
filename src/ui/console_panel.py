"""Console panel for BSAP Simulator Pro."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QComboBox, QLabel
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor, QColor
from datetime import datetime
import logging


class ConsolePanel(QWidget):
    """Console panel for displaying logs and messages."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.log_level = logging.DEBUG
        self.setup_ui()
        self.setup_logging()
        
    def setup_ui(self):
        """Set up the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar
        toolbar = QHBoxLayout()
        
        toolbar.addWidget(QLabel("Log Level:"))
        
        self.level_combo = QComboBox()
        self.level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        self.level_combo.setCurrentText("DEBUG")
        self.level_combo.currentTextChanged.connect(self.on_level_changed)
        toolbar.addWidget(self.level_combo)
        
        toolbar.addStretch()
        
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.clear)
        toolbar.addWidget(clear_btn)
        
        export_btn = QPushButton("Export")
        export_btn.clicked.connect(self.export_logs)
        toolbar.addWidget(export_btn)
        
        layout.addLayout(toolbar)
        
        # Console text area
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setLineWrapMode(QTextEdit.NoWrap)
        layout.addWidget(self.console)
    
    def setup_logging(self):
        """Set up logging to this console."""
        self.handler = ConsoleHandler(self)
        self.handler.setLevel(self.log_level)
        
        formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            datefmt='%H:%M:%S'
        )
        self.handler.setFormatter(formatter)
        
        # Add to root logger
        logging.getLogger().addHandler(self.handler)
    
    def on_level_changed(self, level_text: str):
        """Handle log level change."""
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR
        }
        self.log_level = level_map.get(level_text, logging.DEBUG)
        if self.handler:
            self.handler.setLevel(self.log_level)
    
    def append_log(self, message: str, level: int):
        """Append a log message to the console."""
        # Color code by level
        color = QColor(204, 204, 204)  # Default light gray
        if level >= logging.ERROR:
            color = QColor(244, 71, 71)  # Red
        elif level >= logging.WARNING:
            color = QColor(255, 193, 7)  # Yellow
        elif level >= logging.INFO:
            color = QColor(100, 181, 246)  # Light blue
        
        # Append with color
        cursor = self.console.textCursor()
        cursor.movePosition(QTextCursor.End)
        
        format = cursor.charFormat()
        format.setForeground(color)
        cursor.setCharFormat(format)
        
        cursor.insertText(message + '\n')
        
        # Auto-scroll to bottom
        self.console.setTextCursor(cursor)
        self.console.ensureCursorVisible()
    
    def clear(self):
        """Clear the console."""
        self.console.clear()
    
    def export_logs(self):
        """Export logs to file."""
        from PySide6.QtWidgets import QFileDialog
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Logs",
            f"logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            "Text Files (*.txt);;All Files (*)"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.console.toPlainText())
                self.append_log(f"Logs exported to {filename}", logging.INFO)
            except Exception as e:
                self.append_log(f"Error exporting logs: {str(e)}", logging.ERROR)


class ConsoleHandler(logging.Handler):
    """Custom logging handler that writes to ConsolePanel."""
    
    def __init__(self, console_panel: ConsolePanel):
        super().__init__()
        self.console_panel = console_panel
    
    def emit(self, record: logging.LogRecord):
        """Emit a log record."""
        try:
            msg = self.format(record)
            self.console_panel.append_log(msg, record.levelno)
        except Exception:
            self.handleError(record)
