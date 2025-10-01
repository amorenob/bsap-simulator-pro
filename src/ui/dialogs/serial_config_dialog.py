"""Serial port configuration dialog."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QComboBox, QSpinBox, QPushButton, QLabel, QGroupBox
)
from PySide6.QtCore import Signal
from PySide6.QtSerialPort import QSerialPortInfo
from src.models import SerialConfig


class SerialConfigDialog(QDialog):
    """Dialog for configuring serial port settings."""
    
    config_changed = Signal(SerialConfig)
    
    def __init__(self, config: SerialConfig = None, parent=None):
        super().__init__(parent)
        self.config = config or SerialConfig()
        self.setup_ui()
        self.load_config()
        
    def setup_ui(self):
        """Set up the user interface."""
        self.setWindowTitle("Serial Port Configuration")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        # Serial port group
        port_group = QGroupBox("Port Settings")
        port_layout = QFormLayout()
        
        # Port selection
        self.port_combo = QComboBox()
        self.refresh_ports()
        port_layout.addRow("Port:", self.port_combo)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Ports")
        refresh_btn.clicked.connect(self.refresh_ports)
        port_layout.addRow("", refresh_btn)
        
        # Baud rate
        self.baudrate_combo = QComboBox()
        self.baudrate_combo.addItems([
            "300", "600", "1200", "2400", "4800", "9600",
            "14400", "19200", "38400", "57600", "115200"
        ])
        self.baudrate_combo.setEditable(True)
        port_layout.addRow("Baud Rate:", self.baudrate_combo)
        
        port_group.setLayout(port_layout)
        layout.addWidget(port_group)
        
        # Data settings group
        data_group = QGroupBox("Data Settings")
        data_layout = QFormLayout()
        
        # Data bits
        self.databits_combo = QComboBox()
        self.databits_combo.addItems(["5", "6", "7", "8"])
        data_layout.addRow("Data Bits:", self.databits_combo)
        
        # Parity
        self.parity_combo = QComboBox()
        self.parity_combo.addItems([
            "None", "Even", "Odd", "Mark", "Space"
        ])
        data_layout.addRow("Parity:", self.parity_combo)
        
        # Stop bits
        self.stopbits_combo = QComboBox()
        self.stopbits_combo.addItems(["1", "1.5", "2"])
        data_layout.addRow("Stop Bits:", self.stopbits_combo)
        
        # Timeout
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 10000)
        self.timeout_spin.setSuffix(" ms")
        data_layout.addRow("Timeout:", self.timeout_spin)
        
        data_group.setLayout(data_layout)
        layout.addWidget(data_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        ok_btn = QPushButton("OK")
        ok_btn.setDefault(True)
        ok_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
    def refresh_ports(self):
        """Refresh the list of available serial ports."""
        current_port = self.port_combo.currentText()
        self.port_combo.clear()
        
        available_ports = QSerialPortInfo.availablePorts()
        for port_info in available_ports:
            port_name = port_info.portName()
            description = port_info.description()
            self.port_combo.addItem(f"{port_name} - {description}", port_name)
        
        # Restore previous selection if available
        index = self.port_combo.findData(current_port)
        if index >= 0:
            self.port_combo.setCurrentIndex(index)
    
    def load_config(self):
        """Load configuration into UI."""
        # Port
        index = self.port_combo.findData(self.config.port)
        if index >= 0:
            self.port_combo.setCurrentIndex(index)
        
        # Baud rate
        self.baudrate_combo.setCurrentText(str(self.config.baudrate))
        
        # Data bits
        self.databits_combo.setCurrentText(str(self.config.bytesize))
        
        # Parity
        parity_map = {'N': 'None', 'E': 'Even', 'O': 'Odd', 'M': 'Mark', 'S': 'Space'}
        self.parity_combo.setCurrentText(parity_map.get(self.config.parity, 'None'))
        
        # Stop bits
        self.stopbits_combo.setCurrentText(str(self.config.stopbits))
        
        # Timeout (convert seconds to milliseconds)
        self.timeout_spin.setValue(int(self.config.timeout * 1000))
    
    def get_config(self) -> SerialConfig:
        """Get configuration from UI."""
        # Get port name from combo box data
        port = self.port_combo.currentData()
        if port is None:
            port = self.port_combo.currentText().split(' - ')[0] if ' - ' in self.port_combo.currentText() else self.port_combo.currentText()
        
        # Parity map
        parity_map = {'None': 'N', 'Even': 'E', 'Odd': 'O', 'Mark': 'M', 'Space': 'S'}
        parity = parity_map.get(self.parity_combo.currentText(), 'N')
        
        return SerialConfig(
            port=port,
            baudrate=int(self.baudrate_combo.currentText()),
            bytesize=int(self.databits_combo.currentText()),
            parity=parity,
            stopbits=float(self.stopbits_combo.currentText()),
            timeout=self.timeout_spin.value() / 1000.0  # Convert ms to seconds
        )
    
    def accept(self):
        """Accept the dialog and emit config."""
        self.config = self.get_config()
        self.config_changed.emit(self.config)
        super().accept()
