"""Slave configuration dialog."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QSpinBox, QLineEdit, QTextEdit, QPushButton, QLabel, QMessageBox
)
from PySide6.QtCore import Signal
from src.models import SlaveConfig
from src.utils import validate_slave_id


class SlaveDialog(QDialog):
    """Dialog for adding/editing slave configuration."""
    
    slave_saved = Signal(SlaveConfig)
    
    def __init__(self, slave: SlaveConfig = None, existing_ids: list = None, parent=None):
        super().__init__(parent)
        self.slave = slave
        self.existing_ids = existing_ids or []
        self.is_edit_mode = slave is not None
        self.setup_ui()
        if self.slave:
            self.load_slave()
        
    def setup_ui(self):
        """Set up the user interface."""
        title = "Edit Slave" if self.is_edit_mode else "Add New Slave"
        self.setWindowTitle(title)
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        # Form layout
        form_layout = QFormLayout()
        
        # Slave ID
        self.id_spin = QSpinBox()
        self.id_spin.setRange(0, 255)
        self.id_spin.setToolTip("Slave ID (0-255)")
        form_layout.addRow("Slave ID:", self.id_spin)
        
        # If editing, disable ID change
        if self.is_edit_mode:
            self.id_spin.setEnabled(False)
        
        # Name
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter slave name")
        form_layout.addRow("Name:", self.name_edit)
        
        # Description
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Enter description (optional)")
        self.desc_edit.setMaximumHeight(100)
        form_layout.addRow("Description:", self.desc_edit)
        
        layout.addLayout(form_layout)
        
        # Info label
        info_label = QLabel("Note: Servers and data lists can be added after creating the slave.")
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #888888; font-style: italic;")
        layout.addWidget(info_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_btn = QPushButton("Save")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self.save)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
    
    def load_slave(self):
        """Load slave data into UI."""
        if self.slave:
            self.id_spin.setValue(self.slave.slave_id)
            self.name_edit.setText(self.slave.name)
            self.desc_edit.setPlainText(self.slave.description)
    
    def save(self):
        """Validate and save the slave configuration."""
        slave_id = self.id_spin.value()
        name = self.name_edit.text().strip()
        description = self.desc_edit.toPlainText().strip()
        
        # Validate slave ID (skip if editing)
        if not self.is_edit_mode:
            is_valid, error_msg = validate_slave_id(slave_id, self.existing_ids)
            if not is_valid:
                QMessageBox.warning(self, "Validation Error", error_msg)
                return
        
        # Create or update slave
        if self.slave:
            self.slave.name = name
            self.slave.description = description
        else:
            self.slave = SlaveConfig(
                slave_id=slave_id,
                name=name,
                description=description
            )
        
        self.slave_saved.emit(self.slave)
        self.accept()
