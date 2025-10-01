"""Server configuration dialog."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QSpinBox, QLineEdit, QTextEdit, QPushButton, QComboBox, QMessageBox
)
from PySide6.QtCore import Signal
from src.models import ServerConfig
from src.utils import validate_server_id, validate_struct_num


class ServerDialog(QDialog):
    """Dialog for adding/editing server configuration."""
    
    server_saved = Signal(ServerConfig)
    
    def __init__(self, server: ServerConfig = None, parent=None):
        super().__init__(parent)
        self.server = server
        self.is_edit_mode = server is not None
        self.setup_ui()
        if self.server:
            self.load_server()
        
    def setup_ui(self):
        """Set up the user interface."""
        title = "Edit Server" if self.is_edit_mode else "Add New Server"
        self.setWindowTitle(title)
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        # Form layout
        form_layout = QFormLayout()
        
        # Server ID
        self.id_spin = QSpinBox()
        self.id_spin.setRange(0, 255)
        self.id_spin.setToolTip("Server ID (0-255)")
        form_layout.addRow("Server ID:", self.id_spin)
        
        # Name
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter server name")
        form_layout.addRow("Name:", self.name_edit)
        
        # Struct Type
        self.type_combo = QComboBox()
        self.type_combo.addItems(["lists", "signals", "events"])
        form_layout.addRow("Struct Type:", self.type_combo)
        
        # Server Struct Number
        self.server_struct_spin = QSpinBox()
        self.server_struct_spin.setRange(0, 255)
        self.server_struct_spin.setToolTip("Server struct number (0-255)")
        form_layout.addRow("Server Struct #:", self.server_struct_spin)
        
        # Client Struct Number
        self.client_struct_spin = QSpinBox()
        self.client_struct_spin.setRange(0, 255)
        self.client_struct_spin.setToolTip("Client struct number (0-255)")
        form_layout.addRow("Client Struct #:", self.client_struct_spin)
        
        # Description
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Enter description (optional)")
        self.desc_edit.setMaximumHeight(100)
        form_layout.addRow("Description:", self.desc_edit)
        
        layout.addLayout(form_layout)
        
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
    
    def load_server(self):
        """Load server data into UI."""
        if self.server:
            self.id_spin.setValue(self.server.server_id)
            self.name_edit.setText(self.server.name)
            self.type_combo.setCurrentText(self.server.struct_type)
            self.server_struct_spin.setValue(self.server.server_struct_num)
            self.client_struct_spin.setValue(self.server.client_struct_num)
            self.desc_edit.setPlainText(self.server.description)
    
    def save(self):
        """Validate and save the server configuration."""
        server_id = self.id_spin.value()
        name = self.name_edit.text().strip()
        struct_type = self.type_combo.currentText()
        server_struct_num = self.server_struct_spin.value()
        client_struct_num = self.client_struct_spin.value()
        description = self.desc_edit.toPlainText().strip()
        
        # Validate server ID
        is_valid, error_msg = validate_server_id(server_id)
        if not is_valid:
            QMessageBox.warning(self, "Validation Error", error_msg)
            return
        
        # Validate struct numbers
        is_valid, error_msg = validate_struct_num(server_struct_num)
        if not is_valid:
            QMessageBox.warning(self, "Validation Error", f"Server struct: {error_msg}")
            return
        
        is_valid, error_msg = validate_struct_num(client_struct_num)
        if not is_valid:
            QMessageBox.warning(self, "Validation Error", f"Client struct: {error_msg}")
            return
        
        # Create or update server
        if self.server:
            self.server.server_id = server_id
            self.server.name = name
            self.server.struct_type = struct_type
            self.server.server_struct_num = server_struct_num
            self.server.client_struct_num = client_struct_num
            self.server.description = description
        else:
            self.server = ServerConfig(
                server_id=server_id,
                name=name,
                struct_type=struct_type,
                server_struct_num=server_struct_num,
                client_struct_num=client_struct_num,
                description=description
            )
        
        self.server_saved.emit(self.server)
        self.accept()
