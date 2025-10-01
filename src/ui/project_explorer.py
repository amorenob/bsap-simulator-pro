"""Project explorer panel for BSAP Simulator Pro."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem,
    QMenu, QLineEdit, QHBoxLayout, QPushButton
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIcon, QAction
from src.models import ProjectConfig, SlaveConfig, ServerConfig, DataListConfig


class ProjectExplorer(QWidget):
    """Project explorer tree widget."""
    
    # Signals
    slave_selected = Signal(int)  # slave_id
    server_selected = Signal(int, int)  # slave_id, server_id
    list_selected = Signal(int, int)  # slave_id, struct_num
    
    add_slave_requested = Signal()
    edit_slave_requested = Signal(int)
    delete_slave_requested = Signal(int)
    duplicate_slave_requested = Signal(int)
    export_slave_requested = Signal(int)
    
    add_server_requested = Signal(int)  # slave_id
    edit_server_requested = Signal(int, int)  # slave_id, server_id
    delete_server_requested = Signal(int, int)
    export_server_requested = Signal(int, int)
    
    add_list_requested = Signal(int)  # slave_id
    edit_list_requested = Signal(int, int)  # slave_id, struct_num
    delete_list_requested = Signal(int, int)
    export_list_requested = Signal(int, int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.project = None
        self.setup_ui()
        
    def setup_ui(self):
        """Set up the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Search bar
        search_layout = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Search...")
        self.search_edit.textChanged.connect(self.filter_tree)
        search_layout.addWidget(self.search_edit)
        
        clear_btn = QPushButton("×")
        clear_btn.setMaximumWidth(30)
        clear_btn.clicked.connect(lambda: self.search_edit.clear())
        search_layout.addWidget(clear_btn)
        
        layout.addLayout(search_layout)
        
        # Tree widget
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("Project")
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.show_context_menu)
        self.tree.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.tree)
    
    def load_project(self, project: ProjectConfig):
        """Load project into tree."""
        self.project = project
        self.tree.clear()
        
        if not project:
            return
        
        # Root item
        root = QTreeWidgetItem(self.tree)
        root.setText(0, project.project_name)
        root.setData(0, Qt.UserRole, {'type': 'project'})
        root.setExpanded(True)
        
        # Slaves
        for slave in project.slaves:
            self.add_slave_item(root, slave)
        
        self.tree.addTopLevelItem(root)
    
    def add_slave_item(self, parent: QTreeWidgetItem, slave: SlaveConfig):
        """Add a slave item to the tree."""
        slave_item = QTreeWidgetItem(parent)
        slave_item.setText(0, f"Slave {slave.slave_id}" + (f" - {slave.name}" if slave.name else ""))
        slave_item.setData(0, Qt.UserRole, {'type': 'slave', 'id': slave.slave_id})
        slave_item.setExpanded(True)
        
        # Servers folder
        servers_folder = QTreeWidgetItem(slave_item)
        servers_folder.setText(0, "Servers")
        servers_folder.setData(0, Qt.UserRole, {'type': 'servers_folder', 'slave_id': slave.slave_id})
        
        for server in slave.servers:
            self.add_server_item(servers_folder, slave.slave_id, server)
        
        # Data lists folder
        lists_folder = QTreeWidgetItem(slave_item)
        lists_folder.setText(0, "Data Lists")
        lists_folder.setData(0, Qt.UserRole, {'type': 'lists_folder', 'slave_id': slave.slave_id})
        
        for data_list in slave.data_lists:
            self.add_list_item(lists_folder, slave.slave_id, data_list)
    
    def add_server_item(self, parent: QTreeWidgetItem, slave_id: int, server: ServerConfig):
        """Add a server item to the tree."""
        server_item = QTreeWidgetItem(parent)
        text = f"Server {server.server_id}"
        if server.name:
            text += f" - {server.name}"
        server_item.setText(0, text)
        server_item.setData(0, Qt.UserRole, {
            'type': 'server',
            'slave_id': slave_id,
            'server_id': server.server_id
        })
    
    def add_list_item(self, parent: QTreeWidgetItem, slave_id: int, data_list: DataListConfig):
        """Add a data list item to the tree."""
        list_item = QTreeWidgetItem(parent)
        text = f"List {data_list.struct_num}"
        if data_list.name:
            text += f" - {data_list.name}"
        text += f" ({len(data_list.values)} values)"
        list_item.setText(0, text)
        list_item.setData(0, Qt.UserRole, {
            'type': 'list',
            'slave_id': slave_id,
            'struct_num': data_list.struct_num
        })
    
    def filter_tree(self, text: str):
        """Filter tree items based on search text."""
        text = text.lower()
        
        def filter_item(item: QTreeWidgetItem):
            """Recursively filter items."""
            if not text:
                item.setHidden(False)
                for i in range(item.childCount()):
                    filter_item(item.child(i))
                return
            
            # Check if item matches
            matches = text in item.text(0).lower()
            
            # Check children
            has_visible_child = False
            for i in range(item.childCount()):
                filter_item(item.child(i))
                if not item.child(i).isHidden():
                    has_visible_child = True
            
            # Show item if it matches or has visible children
            item.setHidden(not (matches or has_visible_child))
        
        root = self.tree.topLevelItem(0)
        if root:
            filter_item(root)
    
    def on_item_clicked(self, item: QTreeWidgetItem, column: int):
        """Handle item click."""
        data = item.data(0, Qt.UserRole)
        if not data:
            return
        
        item_type = data.get('type')
        
        if item_type == 'slave':
            self.slave_selected.emit(data['id'])
        elif item_type == 'server':
            self.server_selected.emit(data['slave_id'], data['server_id'])
        elif item_type == 'list':
            self.list_selected.emit(data['slave_id'], data['struct_num'])
    
    def show_context_menu(self, position):
        """Show context menu for tree items."""
        item = self.tree.itemAt(position)
        if not item:
            return
        
        data = item.data(0, Qt.UserRole)
        if not data:
            return
        
        menu = QMenu(self)
        item_type = data.get('type')
        
        if item_type == 'project':
            add_slave_action = QAction("Add Slave", self)
            add_slave_action.triggered.connect(self.add_slave_requested.emit)
            menu.addAction(add_slave_action)
        
        elif item_type == 'slave':
            slave_id = data['id']
            
            add_server_action = QAction("Add Server", self)
            add_server_action.triggered.connect(lambda: self.add_server_requested.emit(slave_id))
            menu.addAction(add_server_action)
            
            add_list_action = QAction("Add Data List", self)
            add_list_action.triggered.connect(lambda: self.add_list_requested.emit(slave_id))
            menu.addAction(add_list_action)
            
            menu.addSeparator()
            
            edit_action = QAction("Edit", self)
            edit_action.triggered.connect(lambda: self.edit_slave_requested.emit(slave_id))
            menu.addAction(edit_action)
            
            duplicate_action = QAction("Duplicate", self)
            duplicate_action.triggered.connect(lambda: self.duplicate_slave_requested.emit(slave_id))
            menu.addAction(duplicate_action)
            
            export_action = QAction("Export", self)
            export_action.triggered.connect(lambda: self.export_slave_requested.emit(slave_id))
            menu.addAction(export_action)
            
            menu.addSeparator()
            
            delete_action = QAction("Delete", self)
            delete_action.triggered.connect(lambda: self.delete_slave_requested.emit(slave_id))
            menu.addAction(delete_action)
        
        elif item_type == 'servers_folder':
            slave_id = data['slave_id']
            add_action = QAction("Add Server", self)
            add_action.triggered.connect(lambda: self.add_server_requested.emit(slave_id))
            menu.addAction(add_action)
        
        elif item_type == 'server':
            slave_id = data['slave_id']
            server_id = data['server_id']
            
            edit_action = QAction("Edit", self)
            edit_action.triggered.connect(lambda: self.edit_server_requested.emit(slave_id, server_id))
            menu.addAction(edit_action)
            
            export_action = QAction("Export", self)
            export_action.triggered.connect(lambda: self.export_server_requested.emit(slave_id, server_id))
            menu.addAction(export_action)
            
            menu.addSeparator()
            
            delete_action = QAction("Delete", self)
            delete_action.triggered.connect(lambda: self.delete_server_requested.emit(slave_id, server_id))
            menu.addAction(delete_action)
        
        elif item_type == 'lists_folder':
            slave_id = data['slave_id']
            add_action = QAction("Add Data List", self)
            add_action.triggered.connect(lambda: self.add_list_requested.emit(slave_id))
            menu.addAction(add_action)
        
        elif item_type == 'list':
            slave_id = data['slave_id']
            struct_num = data['struct_num']
            
            edit_action = QAction("Edit", self)
            edit_action.triggered.connect(lambda: self.edit_list_requested.emit(slave_id, struct_num))
            menu.addAction(edit_action)
            
            export_action = QAction("Export", self)
            export_action.triggered.connect(lambda: self.export_list_requested.emit(slave_id, struct_num))
            menu.addAction(export_action)
            
            menu.addSeparator()
            
            delete_action = QAction("Delete", self)
            delete_action.triggered.connect(lambda: self.delete_list_requested.emit(slave_id, struct_num))
            menu.addAction(delete_action)
        
        menu.exec_(self.tree.viewport().mapToGlobal(position))
    
    def refresh(self):
        """Refresh the tree view."""
        if self.project:
            self.load_project(self.project)
