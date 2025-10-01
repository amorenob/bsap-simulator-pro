"""Data list configuration dialog."""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QTableWidget, QTableWidgetItem,
    QSpinBox, QLineEdit, QTextEdit, QPushButton, QComboBox, QMessageBox,
    QHeaderView, QAbstractItemView, QLabel
)
from PySide6.QtCore import Signal, Qt
from src.models import DataListConfig
from src.utils import validate_struct_num


class DataListDialog(QDialog):
    """Dialog for adding/editing data list configuration."""
    
    list_saved = Signal(DataListConfig)
    
    def __init__(self, data_list: DataListConfig = None, parent=None):
        super().__init__(parent)
        self.data_list = data_list
        self.is_edit_mode = data_list is not None
        self.setup_ui()
        if self.data_list:
            self.load_data_list()
        
    def setup_ui(self):
        """Set up the user interface."""
        title = "Edit Data List" if self.is_edit_mode else "Add New Data List"
        self.setWindowTitle(title)
        self.setMinimumSize(600, 500)
        
        layout = QVBoxLayout(self)
        
        # Form layout for basic info
        form_layout = QFormLayout()
        
        # Struct Number
        self.struct_spin = QSpinBox()
        self.struct_spin.setRange(0, 255)
        self.struct_spin.setToolTip("Struct number (0-255)")
        form_layout.addRow("Struct Number:", self.struct_spin)
        
        # Name
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter list name")
        form_layout.addRow("Name:", self.name_edit)
        
        # Description
        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText("Enter description (optional)")
        form_layout.addRow("Description:", self.desc_edit)
        
        layout.addLayout(form_layout)
        
        # Values section
        values_label = QLabel("Values:")
        values_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(values_label)
        
        # Table for values
        self.values_table = QTableWidget()
        self.values_table.setColumnCount(3)
        self.values_table.setHorizontalHeaderLabels(["Index", "Type", "Value"])
        self.values_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.values_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.values_table)
        
        # Table buttons
        table_button_layout = QHBoxLayout()
        
        add_row_btn = QPushButton("Add Row")
        add_row_btn.clicked.connect(self.add_row)
        table_button_layout.addWidget(add_row_btn)
        
        remove_row_btn = QPushButton("Remove Row")
        remove_row_btn.clicked.connect(self.remove_row)
        table_button_layout.addWidget(remove_row_btn)
        
        fill_btn = QPushButton("Fill Multiple...")
        fill_btn.clicked.connect(self.fill_multiple)
        table_button_layout.addWidget(fill_btn)
        
        clear_btn = QPushButton("Clear All")
        clear_btn.clicked.connect(self.clear_all)
        table_button_layout.addWidget(clear_btn)
        
        table_button_layout.addStretch()
        
        layout.addLayout(table_button_layout)
        
        # Dialog buttons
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
    
    def add_row(self, value_type="bool", value=False):
        """Add a new row to the table."""
        row = self.values_table.rowCount()
        self.values_table.insertRow(row)
        
        # Index (non-editable)
        index_item = QTableWidgetItem(str(row))
        index_item.setFlags(index_item.flags() & ~Qt.ItemIsEditable)
        self.values_table.setItem(row, 0, index_item)
        
        # Type (combo box)
        type_combo = QComboBox()
        type_combo.addItems(["bool", "int", "float", "str"])
        type_combo.setCurrentText(value_type)
        type_combo.currentTextChanged.connect(lambda: self.on_type_changed(row))
        self.values_table.setCellWidget(row, 1, type_combo)
        
        # Value
        value_item = QTableWidgetItem(str(value))
        self.values_table.setItem(row, 2, value_item)
    
    def remove_row(self):
        """Remove selected row."""
        current_row = self.values_table.currentRow()
        if current_row >= 0:
            self.values_table.removeRow(current_row)
            self.update_indices()
    
    def update_indices(self):
        """Update index column after row removal."""
        for row in range(self.values_table.rowCount()):
            self.values_table.item(row, 0).setText(str(row))
    
    def on_type_changed(self, row):
        """Handle type change for a row."""
        type_combo = self.values_table.cellWidget(row, 1)
        value_type = type_combo.currentText()
        
        # Set default value based on type
        default_values = {
            "bool": "False",
            "int": "0",
            "float": "0.0",
            "str": ""
        }
        
        value_item = self.values_table.item(row, 2)
        if value_item:
            value_item.setText(default_values.get(value_type, ""))
    
    def fill_multiple(self):
        """Fill multiple rows with same type."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QSpinBox, QComboBox, QLineEdit, QPushButton, QHBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Fill Multiple Rows")
        dialog.setMinimumWidth(300)
        
        layout = QVBoxLayout(dialog)
        form = QFormLayout()
        
        count_spin = QSpinBox()
        count_spin.setRange(1, 1000)
        count_spin.setValue(10)
        form.addRow("Number of rows:", count_spin)
        
        type_combo = QComboBox()
        type_combo.addItems(["bool", "int", "float", "str"])
        form.addRow("Type:", type_combo)
        
        value_edit = QLineEdit()
        value_edit.setText("0")
        form.addRow("Default value:", value_edit)
        
        layout.addLayout(form)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        
        if dialog.exec():
            count = count_spin.value()
            value_type = type_combo.currentText()
            value = value_edit.text()
            
            for _ in range(count):
                self.add_row(value_type, value)
    
    def clear_all(self):
        """Clear all rows."""
        reply = QMessageBox.question(
            self,
            "Clear All",
            "Are you sure you want to remove all values?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.values_table.setRowCount(0)
    
    def load_data_list(self):
        """Load data list into UI."""
        if self.data_list:
            self.struct_spin.setValue(self.data_list.struct_num)
            self.name_edit.setText(self.data_list.name)
            self.desc_edit.setText(self.data_list.description)
            
            # Load values
            for value in self.data_list.values:
                value_type = type(value).__name__
                self.add_row(value_type, value)
    
    def save(self):
        """Validate and save the data list configuration."""
        struct_num = self.struct_spin.value()
        name = self.name_edit.text().strip()
        description = self.desc_edit.text().strip()
        
        # Validate struct number
        is_valid, error_msg = validate_struct_num(struct_num)
        if not is_valid:
            QMessageBox.warning(self, "Validation Error", error_msg)
            return
        
        # Extract values from table
        values = []
        for row in range(self.values_table.rowCount()):
            type_combo = self.values_table.cellWidget(row, 1)
            value_type = type_combo.currentText()
            value_str = self.values_table.item(row, 2).text()
            
            try:
                if value_type == "bool":
                    value = value_str.lower() in ("true", "1", "yes")
                elif value_type == "int":
                    value = int(value_str)
                elif value_type == "float":
                    value = float(value_str)
                else:  # str
                    value = value_str
                
                values.append(value)
            except ValueError as e:
                QMessageBox.warning(
                    self,
                    "Validation Error",
                    f"Invalid value at row {row}: {str(e)}"
                )
                return
        
        # Create or update data list
        if self.data_list:
            self.data_list.struct_num = struct_num
            self.data_list.name = name
            self.data_list.description = description
            self.data_list.values = values
        else:
            self.data_list = DataListConfig(
                struct_num=struct_num,
                name=name,
                description=description,
                values=values
            )
        
        self.list_saved.emit(self.data_list)
        self.accept()
