"""Console panel for BSAP Simulator Pro."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QComboBox, QLabel
)
from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtGui import QTextCursor, QColor
from datetime import datetime
from pathlib import Path
import logging


class ConsolePanel(QWidget):
    """Console panel for displaying logs and messages."""
    
    MAX_LOG_LINES = 1000  # Limit console to 1000 lines to prevent memory issues
    
    # Signal for thread-safe logging (emitted from any thread, handled in main thread)
    log_message_signal = Signal(str, int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.log_level = logging.DEBUG
        self.current_session_file = None
        self.log_line_count = 0
        self.setup_ui()
        self.setup_logging()
        
        # Connect signal to slot for thread-safe logging
        self.log_message_signal.connect(self._append_log_safe)
        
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
        """Append a log message to the console (thread-safe public method)."""
        # Emit signal to queue the log message to the main thread
        # This is safe to call from any thread
        self.log_message_signal.emit(message, level)
    
    @Slot(str, int)
    def _append_log_safe(self, message: str, level: int):
        """Internal method to append log - ONLY called from main thread via signal."""
        # Write to session file if active
        if self.current_session_file:
            try:
                with open(self.current_session_file, 'a', encoding='utf-8') as f:
                    f.write(message + '\n')
            except Exception as e:
                print(f"Error writing to log file: {e}")
        
        # Check line count and trim if needed
        self.log_line_count += 1
        if self.log_line_count > self.MAX_LOG_LINES:
            self.trim_old_logs()
        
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
    
    def trim_old_logs(self):
        """Remove old log lines to prevent memory issues."""
        # Get current text
        text = self.console.toPlainText()
        lines = text.split('\n')
        
        # Keep only the last MAX_LOG_LINES/2 lines
        keep_lines = self.MAX_LOG_LINES // 2
        if len(lines) > keep_lines:
            trimmed_text = '\n'.join(lines[-keep_lines:])
            self.console.setPlainText(trimmed_text)
            self.log_line_count = keep_lines
            
            # Add notification
            cursor = self.console.textCursor()
            cursor.movePosition(QTextCursor.Start)
            cursor.insertText("--- Older logs trimmed (saved to file) ---\n\n")
    
    def start_log_session(self, session_name: str = None):
        """Start a new log session and create log file."""
        # Create logs directory if it doesn't exist
        logs_dir = Path(__file__).parent.parent.parent / "logs"
        logs_dir.mkdir(exist_ok=True)
        
        # Generate session filename
        if not session_name:
            session_name = datetime.now().strftime("session_%Y%m%d_%H%M%S")
        
        self.current_session_file = logs_dir / f"{session_name}.log"
        
        # Write session header
        try:
            with open(self.current_session_file, 'w', encoding='utf-8') as f:
                f.write(f"=== BSAP Simulator Pro - Log Session ===\n")
                f.write(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"="*50 + "\n\n")
        except Exception as e:
            print(f"Error creating log file: {e}")
            self.current_session_file = None
        
        return self.current_session_file
    
    def end_log_session(self):
        """End current log session."""
        if self.current_session_file:
            try:
                with open(self.current_session_file, 'a', encoding='utf-8') as f:
                    f.write(f"\n{'='*50}\n")
                    f.write(f"Ended: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"=== Session Closed ===\n")
            except Exception as e:
                print(f"Error closing log file: {e}")
            
            self.current_session_file = None
    
    def clear(self):
        """Clear the console."""
        self.console.clear()
        self.log_line_count = 0
    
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
