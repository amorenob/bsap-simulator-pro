"""Properties panel for BSAP Simulator."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLabel,
    QScrollArea, QFrame
)
from PySide6.QtCore import Qt
from src.models import SlaveConfig, ServerConfig, DataListConfig


class PropertiesPanel(QWidget):
    """Properties panel for displaying and editing item properties."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_item = None
        self.setup_ui()
        
    def setup_ui(self):
        """Set up the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Scroll area for properties
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background-color: #1E1E1E; }")
        
        # Properties widget
        self.properties_widget = QWidget()
        self.properties_widget.setStyleSheet("QWidget { background-color: #1E1E1E; color: #CCCCCC; }")
        self.properties_layout = QFormLayout(self.properties_widget)
        
        scroll.setWidget(self.properties_widget)
        layout.addWidget(scroll)
        
        # Initially show empty state
        self.show_empty()
    
    def clear_properties(self):
        """Clear all properties."""
        while self.properties_layout.count():
            item = self.properties_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
    
    def show_empty(self):
        """Show empty state."""
        self.clear_properties()
        label = QLabel("Select an item to view its properties")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color: #888888; font-style: italic; padding: 20px;")
        self.properties_layout.addRow(label)
    
    def show_slave_properties(self, slave: SlaveConfig):
        """Show slave properties."""
        self.clear_properties()
        self.current_item = slave
        
        # Title
        title = QLabel("Slave Properties")
        title.setProperty("heading", True)
        self.properties_layout.addRow(title)
        
        # Properties
        self.add_property("Slave ID", str(slave.slave_id))
        self.add_property("Name", slave.name or "(unnamed)")
        self.add_property("Description", slave.description or "(no description)")
        self.add_property("Servers", str(len(slave.servers)))
        self.add_property("Data Lists", str(len(slave.data_lists)))
    
    def show_server_properties(self, server: ServerConfig):
        """Show server properties."""
        self.clear_properties()
        self.current_item = server
        
        # Title
        title = QLabel("Server Properties")
        title.setProperty("heading", True)
        self.properties_layout.addRow(title)
        
        # Properties
        self.add_property("Server ID", str(server.server_id))
        self.add_property("Name", server.name or "(unnamed)")
        self.add_property("Struct Type", server.struct_type)
        self.add_property("Server Struct #", str(server.server_struct_num))
        self.add_property("Client Struct #", str(server.client_struct_num))
        self.add_property("Description", server.description or "(no description)")
    
    def show_list_properties(self, data_list: DataListConfig):
        """Show data list properties."""
        self.clear_properties()
        self.current_item = data_list
        
        # Title
        title = QLabel("Data List Properties")
        title.setProperty("heading", True)
        self.properties_layout.addRow(title)
        
        # Properties
        self.add_property("Struct Number", str(data_list.struct_num))
        self.add_property("Name", data_list.name or "(unnamed)")
        self.add_property("Description", data_list.description or "(no description)")
        self.add_property("Value Count", str(len(data_list.values)))
        
        # Value types summary
        if data_list.values:
            types = data_list.get_value_types()
            type_counts = {}
            for t in types:
                type_counts[t] = type_counts.get(t, 0) + 1
            
            type_summary = ", ".join([f"{count} {t}" for t, count in type_counts.items()])
            self.add_property("Value Types", type_summary)
    
    def add_property(self, name: str, value: str):
        """Add a property to the layout."""
        name_label = QLabel(name + ":")
        name_label.setStyleSheet("font-weight: bold;")
        
        value_label = QLabel(value)
        value_label.setWordWrap(True)
        value_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        
        self.properties_layout.addRow(name_label, value_label)
