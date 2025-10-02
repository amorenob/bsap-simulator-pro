"""Data viewer widget for displaying live datastore state."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QLabel, QPushButton, QHeaderView,
    QFrame
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont
import logging

logger = logging.getLogger(__name__)


class DataViewer(QWidget):
    """Widget for viewing live data list values."""
    
    edit_requested = Signal(int, int)  # slave_id, struct_num
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.slave_id = None
        self.struct_num = None
        self.context = None
        self.is_live = False
        self.update_timer = None
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Header with info and buttons
        header_layout = QHBoxLayout()
        
        # Info labels
        self.info_label = QLabel("No data list selected")
        self.info_label.setProperty("heading", True)
        header_layout.addWidget(self.info_label)
        
        header_layout.addStretch()
        
        # Live indicator
        self.live_indicator = QLabel("● DISCONNECTED")
        self.live_indicator.setStyleSheet("color: #888888; font-weight: bold;")
        header_layout.addWidget(self.live_indicator)
        
        # Edit button
        self.edit_btn = QPushButton("Edit Initial Values")
        self.edit_btn.clicked.connect(self.on_edit_clicked)
        self.edit_btn.setEnabled(False)
        header_layout.addWidget(self.edit_btn)
        
        layout.addLayout(header_layout)
        
        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)
        
        # Table for data values
        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Index", "Value"])
        
        # Configure table
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        # Apply dark theme styling with subtle alternating rows
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #2b2b2b;
                alternate-background-color: #323232;
                color: #cccccc;
                gridline-color: #3d3d3d;
                border: 1px solid #3d3d3d;
            }
            QTableWidget::item {
                padding: 5px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #094771;
                color: #ffffff;
            }
            QTableWidget::item:hover {
                background-color: #3d3d3d;
            }
            QHeaderView::section {
                background-color: #252526;
                color: #cccccc;
                padding: 5px;
                border: 1px solid #3d3d3d;
                font-weight: bold;
            }
        """)
        
        layout.addWidget(self.table)
        
        # Status info
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #888888; font-style: italic;")
        layout.addWidget(self.status_label)
    
    def show_data_list(self, slave_id: int, struct_num: int, initial_values: list, 
                       context=None, is_connected: bool = False):
        """Show a data list with optional live updates.
        
        Args:
            slave_id: Slave ID
            struct_num: Data list struct number
            initial_values: Initial/configured values for the list
            context: BsapServerContext for live data (optional)
            is_connected: Whether we're connected to serial
        """
        self.slave_id = slave_id
        self.struct_num = struct_num
        self.context = context
        self.is_live = is_connected and context is not None
        
        # Update header
        self.info_label.setText(f"Slave {slave_id} - Data List {struct_num}")
        self.edit_btn.setEnabled(True)
        
        # Update live indicator
        if self.is_live:
            self.live_indicator.setText("● LIVE")
            self.live_indicator.setStyleSheet("color: #4CAF50; font-weight: bold;")
            self.status_label.setText("Displaying live data from datastore. Updates every 500ms.")
        else:
            self.live_indicator.setText("● DISCONNECTED")
            self.live_indicator.setStyleSheet("color: #888888; font-weight: bold;")
            self.status_label.setText("Displaying configured initial values. Connect to see live data.")
        
        # Initial display
        self.refresh_data(initial_values)
        
        # Set up live updates if connected
        if self.is_live:
            if self.update_timer is None:
                self.update_timer = QTimer()
                self.update_timer.timeout.connect(self.update_live_data)
            self.update_timer.start(500)  # Update every 500ms
        else:
            if self.update_timer:
                self.update_timer.stop()
    
    def refresh_data(self, values: list):
        """Refresh the table with new values."""
        from PySide6.QtGui import QColor, QBrush
        
        self.table.setRowCount(len(values))
        
        for i, value in enumerate(values):
            # Index - lighter gray for better readability
            index_item = QTableWidgetItem(str(i))
            index_item.setTextAlignment(Qt.AlignCenter)
            index_item.setForeground(QBrush(QColor("#9cdcfe")))  # Light blue
            self.table.setItem(i, 0, index_item)
            
            # Value - bright color for good contrast
            value_item = QTableWidgetItem(str(value))
            value_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            # Use a brighter color for values
            if self.is_live:
                # Live values: bright cyan/green
                value_item.setForeground(QBrush(QColor("#4ec9b0")))  # Teal/cyan
                font = QFont()
                font.setBold(True)
                value_item.setFont(font)
            else:
                # Static values: lighter gray
                value_item.setForeground(QBrush(QColor("#d4d4d4")))  # Light gray
            
            self.table.setItem(i, 1, value_item)
    
    def update_live_data(self):
        """Update data from live context."""
        if not self.is_live or not self.context or self.slave_id is None:
            return
        
        try:
            # Get slave context
            slaves = self.context.slaves()
            if self.slave_id not in slaves:
                logger.warning(f"Slave {self.slave_id} not found in context")
                return
            
            slave_context = self.context[self.slave_id]
            
            # Access the store attribute, then get the lists dictionary
            data_structs = slave_context.store["lists"]
            if self.struct_num not in data_structs:
                logger.warning(f"List {self.struct_num} not found in slave {self.slave_id}")
                return
            
            data_list = data_structs[self.struct_num]
            current_values = data_list.values
            
            # Update table with current values
            self.refresh_data(current_values)
            
        except Exception as e:
            logger.error(f"Error updating live data: {str(e)}", exc_info=True)
    
    def clear(self):
        """Clear the viewer."""
        self.slave_id = None
        self.struct_num = None
        self.context = None
        self.is_live = False
        
        if self.update_timer:
            self.update_timer.stop()
        
        self.info_label.setText("No data list selected")
        self.live_indicator.setText("● DISCONNECTED")
        self.live_indicator.setStyleSheet("color: #888888; font-weight: bold;")
        self.status_label.setText("")
        self.edit_btn.setEnabled(False)
        self.table.setRowCount(0)
    
    def stop_live_updates(self):
        """Stop live updates (called on disconnect)."""
        self.is_live = False
        if self.update_timer:
            self.update_timer.stop()
        
        self.live_indicator.setText("● DISCONNECTED")
        self.live_indicator.setStyleSheet("color: #888888; font-weight: bold;")
        self.status_label.setText("Connection closed. Showing last known state.")
    
    def on_edit_clicked(self):
        """Handle edit button click."""
        if self.slave_id is not None and self.struct_num is not None:
            self.edit_requested.emit(self.slave_id, self.struct_num)
