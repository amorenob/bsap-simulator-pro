"""Main window for BSAP Simulator Pro."""
import sys
import os
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import (
    QMainWindow, QDockWidget, QWidget, QVBoxLayout,
    QMenuBar, QMenu, QToolBar, QStatusBar, QFileDialog,
    QMessageBox, QLabel, QTabWidget
)
from PySide6.QtCore import Qt, Signal, QTimer, QMetaObject
from PySide6.QtGui import QAction, QIcon, QKeySequence
import logging

from src.models import ProjectConfig, SlaveConfig, ServerConfig, DataListConfig
from src.ui.project_explorer import ProjectExplorer
from src.ui.properties_panel import PropertiesPanel
from src.ui.console_panel import ConsolePanel
from src.ui.data_viewer import DataViewer
from src.ui.dialogs import (
    SerialConfigDialog,
    SlaveDialog,
    ServerDialog,
    DataListDialog
)
from src.utils import (
    export_slave,
    export_server,
    export_data_list,
    import_from_json,
    get_export_type
)

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.project = None
        self.project_file_path = None
        self.is_connected = False
        self.serial_server = None
        self.server_context = None  # Store context for live data viewing
        
        self.setup_ui()
        self.setup_menus()
        self.setup_toolbar()
        self.setup_statusbar()
        self.connect_signals()
        
        # Start with empty project (no dialog)
        self.project = None
        self.update_window_title()
        
        logger.info("BSAP Simulator Pro started")
    
    def setup_ui(self):
        """Set up the user interface."""
        self.setWindowTitle("BSAP Simulator Pro")
        self.setMinimumSize(1200, 800)
        
        # Central widget - data viewer
        self.data_viewer = DataViewer()
        self.setCentralWidget(self.data_viewer)
        
        # Project Explorer (left dock)
        self.explorer_dock = QDockWidget("Project Explorer", self)
        self.explorer = ProjectExplorer()
        self.explorer_dock.setWidget(self.explorer)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.explorer_dock)
        
        # Properties Panel (right dock)
        self.properties_dock = QDockWidget("Properties", self)
        self.properties = PropertiesPanel()
        self.properties_dock.setWidget(self.properties)
        self.addDockWidget(Qt.RightDockWidgetArea, self.properties_dock)
        
        # Console Panel (bottom dock)
        self.console_dock = QDockWidget("Console", self)
        self.console = ConsolePanel()
        self.console_dock.setWidget(self.console)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.console_dock)
    
    def setup_menus(self):
        """Set up the menu bar."""
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu("&File")
        
        new_action = QAction("&New Project", self)
        new_action.setShortcut(QKeySequence.New)
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        open_action = QAction("&Open Project", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self.open_project)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        save_action = QAction("&Save Project", self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self.save_project)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("Save Project &As...", self)
        save_as_action.setShortcut(QKeySequence.SaveAs)
        save_as_action.triggered.connect(self.save_project_as)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        # Import submenu
        import_menu = file_menu.addMenu("Import")
        
        import_slave_action = QAction("Import Slave", self)
        import_slave_action.triggered.connect(self.import_slave)
        import_menu.addAction(import_slave_action)
        
        import_server_action = QAction("Import Server", self)
        import_server_action.triggered.connect(self.import_server)
        import_menu.addAction(import_server_action)
        
        import_list_action = QAction("Import Data List", self)
        import_list_action.triggered.connect(self.import_list)
        import_menu.addAction(import_list_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit Menu
        edit_menu = menubar.addMenu("&Edit")
        
        add_slave_action = QAction("Add &Slave", self)
        add_slave_action.triggered.connect(self.add_slave)
        edit_menu.addAction(add_slave_action)
        
        # View Menu
        view_menu = menubar.addMenu("&View")
        
        view_menu.addAction(self.explorer_dock.toggleViewAction())
        view_menu.addAction(self.properties_dock.toggleViewAction())
        view_menu.addAction(self.console_dock.toggleViewAction())
        
        # Tools Menu
        tools_menu = menubar.addMenu("&Tools")
        
        serial_config_action = QAction("Serial &Configuration", self)
        serial_config_action.triggered.connect(self.show_serial_config)
        tools_menu.addAction(serial_config_action)
        
        tools_menu.addSeparator()
        
        connect_action = QAction("&Connect", self)
        connect_action.setShortcut("Ctrl+R")
        connect_action.triggered.connect(self.toggle_connection)
        tools_menu.addAction(connect_action)
        self.connect_action = connect_action
        
        # Help Menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_toolbar(self):
        """Set up the toolbar."""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # New project
        new_btn = QAction("New", self)
        new_btn.setToolTip("New Project (Ctrl+N)")
        new_btn.triggered.connect(self.new_project)
        toolbar.addAction(new_btn)
        
        # Open project
        open_btn = QAction("Open", self)
        open_btn.setToolTip("Open Project (Ctrl+O)")
        open_btn.triggered.connect(self.open_project)
        toolbar.addAction(open_btn)
        
        # Save project
        save_btn = QAction("Save", self)
        save_btn.setToolTip("Save Project (Ctrl+S)")
        save_btn.triggered.connect(self.save_project)
        toolbar.addAction(save_btn)
        
        toolbar.addSeparator()
        
        # Add slave
        add_slave_btn = QAction("Add Slave", self)
        add_slave_btn.setToolTip("Add New Slave")
        add_slave_btn.triggered.connect(self.add_slave)
        toolbar.addAction(add_slave_btn)
        
        toolbar.addSeparator()
        
        # Connect/Disconnect
        self.connect_btn = QAction("Connect", self)
        self.connect_btn.setToolTip("Connect to Serial Port (Ctrl+R)")
        self.connect_btn.triggered.connect(self.toggle_connection)
        toolbar.addAction(self.connect_btn)
    
    def setup_statusbar(self):
        """Set up the status bar."""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        
        # Connection status
        self.connection_label = QLabel("Disconnected")
        self.statusbar.addPermanentWidget(self.connection_label)
        
        self.statusbar.showMessage("Ready")
    
    def connect_signals(self):
        """Connect signals to slots."""
        # Explorer signals
        self.explorer.add_slave_requested.connect(self.add_slave)
        self.explorer.edit_slave_requested.connect(self.edit_slave)
        self.explorer.delete_slave_requested.connect(self.delete_slave)
        self.explorer.duplicate_slave_requested.connect(self.duplicate_slave)
        self.explorer.export_slave_requested.connect(self.export_slave_dialog)
        
        self.explorer.add_server_requested.connect(self.add_server)
        self.explorer.edit_server_requested.connect(self.edit_server)
        self.explorer.delete_server_requested.connect(self.delete_server)
        self.explorer.export_server_requested.connect(self.export_server_dialog)
        
        self.explorer.add_list_requested.connect(self.add_list)
        self.explorer.edit_list_requested.connect(self.edit_list)
        self.explorer.delete_list_requested.connect(self.delete_list)
        self.explorer.export_list_requested.connect(self.export_list_dialog)
        
        # Selection signals
        self.explorer.slave_selected.connect(self.on_slave_selected)
        self.explorer.server_selected.connect(self.on_server_selected)
        self.explorer.list_selected.connect(self.on_list_selected)
        
        # Data viewer signals
        self.data_viewer.edit_requested.connect(self.edit_list)
    
    def new_project(self):
        """Create a new project."""
        # Check if current project needs saving
        if self.project and not self.confirm_discard_changes():
            return
        
        project_name, ok = self.get_text_input("New Project", "Enter project name:")
        if not ok or not project_name:
            return
        
        self.project = ProjectConfig(project_name=project_name)
        self.project_file_path = None
        self.explorer.load_project(self.project)
        self.properties.show_empty()
        
        self.update_window_title()
        logger.info(f"New project created: {project_name}")
    
    def update_window_title(self):
        """Update window title based on current project."""
        if self.project:
            title = f"BSAP Simulator Pro - {self.project.project_name}"
            if self.project_file_path:
                title += f" [{self.project_file_path}]"
        else:
            title = "BSAP Simulator Pro"
        self.setWindowTitle(title)
    
    def open_project(self):
        """Open an existing project."""
        if self.project and not self.confirm_discard_changes():
            return
        
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Open Project",
            "projects",
            "BSAP Project Files (*.bsap *.json);;All Files (*)"
        )
        
        if not filename:
            return
        
        try:
            self.project = ProjectConfig.load_from_file(filename)
            self.project_file_path = filename
            self.explorer.load_project(self.project)
            self.properties.show_empty()
            
            self.update_window_title()
            logger.info(f"Project opened: {filename}")
            self.statusbar.showMessage(f"Opened {filename}", 5000)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open project:\n{str(e)}")
            logger.error(f"Error opening project: {str(e)}")
    
    def save_project(self):
        """Save the current project."""
        if not self.project:
            return
        
        if not self.project_file_path:
            self.save_project_as()
            return
        
        try:
            self.project.save_to_file(self.project_file_path)
            logger.info(f"Project saved: {self.project_file_path}")
            self.statusbar.showMessage(f"Saved {self.project_file_path}", 5000)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save project:\n{str(e)}")
            logger.error(f"Error saving project: {str(e)}")
    
    def save_project_as(self):
        """Save the project with a new name."""
        if not self.project:
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Project As",
            f"projects/{self.project.project_name}.bsap",
            "BSAP Project Files (*.bsap);;JSON Files (*.json);;All Files (*)"
        )
        
        if not filename:
            return
        
        self.project_file_path = filename
        self.save_project()
    
    def confirm_discard_changes(self):
        """Ask user to confirm discarding unsaved changes."""
        reply = QMessageBox.question(
            self,
            "Unsaved Changes",
            "Do you want to save the current project?",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            QMessageBox.Cancel
        )
        
        if reply == QMessageBox.Yes:
            self.save_project()
            return True
        elif reply == QMessageBox.No:
            return True
        else:
            return False
    
    def show_serial_config(self):
        """Show serial configuration dialog."""
        if not self.project:
            return
        
        dialog = SerialConfigDialog(self.project.serial_config, self)
        if dialog.exec():
            self.project.serial_config = dialog.get_config()
            logger.info(f"Serial configuration updated: {self.project.serial_config.port} @ {self.project.serial_config.baudrate}")
    
    def toggle_connection(self):
        """Toggle serial connection."""
        if self.is_connected:
            self.disconnect()
        else:
            self.connect()
    
    def connect(self):
        """Connect to serial port."""
        if not self.project:
            QMessageBox.warning(self, "No Project", "Please create or open a project first.")
            return
        
        # Validate project configuration
        if not self.project.slaves:
            QMessageBox.warning(
                self, 
                "No Slaves", 
                "Please add at least one slave to the project before connecting."
            )
            return
        
        if not self.project.serial_config:
            QMessageBox.warning(
                self, 
                "No Serial Config", 
                "Please configure serial port settings first (Tools > Serial Config)."
            )
            return
        
        # Start a new log session
        session_name = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        if self.project:
            session_name = f"{self.project.project_name}_{session_name}"
        
        log_file = self.console.start_log_session(session_name)
        if log_file:
            logger.info(f"Started log session: {log_file}")
        
        try:
            # Import pybsap modules with error handling
            logger.info("Importing pybsap modules...")
            try:
                sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
                from pybsap.datastore.context import BsapServerContext, BsapSlaveContext
                from pybsap.datastore.store import BsapDataList
                from pybsap.server.serial_server import SerialBsapServer
                from pybsap.datastore.context import BsapServer
                logger.info("Successfully imported pybsap modules")
            except ImportError as e:
                raise Exception(f"Failed to import pybsap library. Please ensure pybsap is installed.\nError: {str(e)}")
            
            # Create server context from project
            logger.info("Building server context...")
            context = BsapServerContext(single=False)
            
            for slave in self.project.slaves:
                try:
                    logger.info(f"Configuring slave {slave.slave_id}...")
                    slave_context = BsapSlaveContext(slave_id=slave.slave_id)
                    
                    # Add data lists
                    for data_list in slave.data_lists:
                        try:
                            bsap_list = BsapDataList(
                                struct_num=data_list.struct_num,
                                values=data_list.values
                            )
                            slave_context.add_data_struct("lists", bsap_list)
                            logger.debug(f"Added data list {data_list.struct_num} to slave {slave.slave_id}")
                        except Exception as e:
                            logger.error(f"Error adding data list {data_list.struct_num} to slave {slave.slave_id}: {str(e)}")
                            raise Exception(f"Failed to configure data list {data_list.struct_num} for slave {slave.slave_id}: {str(e)}")
                    
                    # Add servers
                    for server in slave.servers:
                        try:
                            bsap_server = BsapServer(
                                server_id=server.server_id,
                                struct_type=server.struct_type,
                                server_struct_num=server.server_struct_num,
                                client_struct_num=server.client_struct_num
                            )
                            slave_context.add_server(bsap_server)
                            logger.debug(f"Added server {server.server_id} to slave {slave.slave_id}")
                        except Exception as e:
                            logger.error(f"Error adding server {server.server_id} to slave {slave.slave_id}: {str(e)}")
                            raise Exception(f"Failed to configure server {server.server_id} for slave {slave.slave_id}: {str(e)}")
                    
                    context.add_slave(slave.slave_id, slave_context)
                    logger.info(f"Successfully configured slave {slave.slave_id}")
                    
                except Exception as e:
                    logger.error(f"Error configuring slave {slave.slave_id}: {str(e)}")
                    raise Exception(f"Failed to configure slave {slave.slave_id}: {str(e)}")
            
            # Create serial server
            config = self.project.serial_config
            logger.info(f"Creating serial server on {config.port} @ {config.baudrate}...")
            
            try:
                self.serial_server = SerialBsapServer(
                    context=context,
                    address=list(context.slaves()),
                    serial_port=config.port,
                    baudrate=config.baudrate
                )
                logger.info("Serial server created successfully")
            except Exception as e:
                raise Exception(f"Failed to create serial server on {config.port}.\nEnsure the port is not in use and you have permissions.\nError: {str(e)}")
            
            # Store context for live data viewing
            self.server_context = context
            self.is_connected = True
            self.connect_btn.setText("Disconnect")
            self.connect_action.setText("&Disconnect")
            self.connection_label.setText(f"Connected: {config.port} @ {config.baudrate}")
            self.connection_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            
            logger.info(f"Connected to {config.port} @ {config.baudrate}")
            self.statusbar.showMessage("Connected", 5000)
            
            # Start handling in background
            import threading
            self.server_thread = threading.Thread(target=self.handle_serial, daemon=True)
            self.server_thread.start()
            logger.info("Serial handler thread started")
            
        except Exception as e:
            # Clean up on error
            self.is_connected = False
            self.server_context = None
            if self.serial_server:
                try:
                    self.serial_server.close()
                except:
                    pass
                self.serial_server = None
            
            # End log session on error
            self.console.end_log_session()
            
            error_msg = f"Failed to connect:\n{str(e)}"
            QMessageBox.critical(self, "Connection Error", error_msg)
            logger.error(f"Connection error: {str(e)}", exc_info=True)
            self.statusbar.showMessage("Connection failed", 5000)
    
    def disconnect(self):
        """Disconnect from serial port."""
        logger.info("Disconnecting...")
        
        # Set flag first to stop the handler loop
        self.is_connected = False
        
        # Stop live data updates in viewer
        self.data_viewer.stop_live_updates()
        
        # Close serial server with error handling
        if self.serial_server:
            try:
                logger.info("Closing serial server...")
                self.serial_server.close()
                logger.info("Serial server closed successfully")
            except Exception as e:
                logger.error(f"Error closing serial server: {str(e)}", exc_info=True)
                # Don't show error dialog for disconnect issues, just log them
            finally:
                self.serial_server = None
                self.server_context = None
        
        # Wait for thread to finish (with timeout)
        if hasattr(self, 'server_thread') and self.server_thread and self.server_thread.is_alive():
            try:
                logger.info("Waiting for server thread to finish...")
                self.server_thread.join(timeout=2.0)
                if self.server_thread.is_alive():
                    logger.warning("Server thread did not finish in time")
                else:
                    logger.info("Server thread finished")
            except Exception as e:
                logger.error(f"Error waiting for thread: {str(e)}")
        
        # Update UI
        self.connect_btn.setText("Connect")
        self.connect_action.setText("&Connect")
        self.connection_label.setText("Disconnected")
        self.connection_label.setStyleSheet("")
        
        logger.info("Disconnected")
        
        # End log session with error handling
        try:
            self.console.end_log_session()
        except Exception as e:
            logger.error(f"Error ending log session: {str(e)}")
        
        self.statusbar.showMessage("Disconnected", 5000)
    
    def _handle_serial_error(self, error_msg: str):
        """Handle serial errors from background thread (called via Qt signal)."""
        logger.error(f"Serial communication failed: {error_msg}")
        
        # Disconnect if still connected
        if self.is_connected:
            self.disconnect()
        
        # Show error message to user
        QMessageBox.critical(
            self,
            "Serial Communication Error",
            f"Serial communication has failed after multiple retries:\n\n{error_msg}\n\nThe connection has been closed."
        )
        
        self.statusbar.showMessage("Connection failed - see log for details", 10000)
    
    def handle_serial(self):
        """Handle serial communication in background.
        
        Note: This is a SLAVE/SERVER that waits for requests from a master.
        The handle() call will block waiting for incoming messages, which is
        the correct behavior. It may wait indefinitely until a master sends
        a request - this is NOT an error or infinite loop!
        """
        logger.info("Serial handler thread started - waiting for master requests...")
        error_count = 0
        max_consecutive_errors = 10
        import time
        
        try:
            while self.is_connected and self.serial_server:
                try:
                    # Call handle() - this will block waiting for messages from master
                    # This is the correct behavior for a slave/server!
                    self.serial_server.handle()
                    error_count = 0  # Reset error count on successful message handling
                    
                except AttributeError as e:
                    # Handle case where serial_server becomes None during operation
                    logger.warning(f"Serial server attribute error (likely disconnecting): {str(e)}")
                    break
                
                except IOError as e:
                    # Handle serial I/O errors from pybsap's _recv_() method
                    error_count += 1
                    logger.error(f"Serial I/O error from pybsap: {str(e)}", exc_info=True)
                    
                    if error_count >= max_consecutive_errors:
                        logger.error(f"Too many consecutive I/O errors ({error_count}), stopping handler")
                        QMetaObject.invokeMethod(
                            self,
                            "_handle_serial_error",
                            Qt.QueuedConnection,
                            f"Repeated serial I/O errors: {str(e)}"
                        )
                        break
                    
                    time.sleep(0.5)
                    
                except OSError as e:
                    # Handle serial port errors (disconnected, permissions, etc.)
                    error_count += 1
                    logger.error(f"Serial port OS error: {str(e)}", exc_info=True)
                    
                    if error_count >= max_consecutive_errors:
                        logger.error(f"Too many consecutive OS errors ({error_count}), stopping handler")
                        QMetaObject.invokeMethod(
                            self,
                            "_handle_serial_error",
                            Qt.QueuedConnection,
                            f"Serial port OS error: {str(e)}"
                        )
                        break
                    
                    time.sleep(0.5)
                
                except (ValueError, TypeError, KeyError) as e:
                    # Handle data parsing/validation errors from pybsap message processing
                    error_count += 1
                    logger.error(f"Data processing error in pybsap: {type(e).__name__}: {str(e)}", exc_info=True)
                    
                    if error_count >= max_consecutive_errors:
                        logger.error(f"Too many data processing errors ({error_count}), stopping handler")
                        QMetaObject.invokeMethod(
                            self,
                            "_handle_serial_error",
                            Qt.QueuedConnection,
                            f"Repeated message parsing errors: {type(e).__name__}: {str(e)}"
                        )
                        break
                    
                    # These errors might be from bad data - continue trying
                    time.sleep(0.1)
                    
                except Exception as e:
                    # Handle any other unexpected errors from deep within pybsap
                    error_count += 1
                    error_type = type(e).__name__
                    logger.error(
                        f"Unexpected {error_type} in serial handler: {str(e)}\n"
                        f"This error originated from pybsap library code",
                        exc_info=True
                    )
                    
                    if error_count >= max_consecutive_errors:
                        logger.error(f"Too many consecutive errors ({error_count}), stopping handler")
                        QMetaObject.invokeMethod(
                            self,
                            "_handle_serial_error",
                            Qt.QueuedConnection,
                            f"Repeated {error_type} errors: {str(e)}"
                        )
                        break
                    
                    time.sleep(0.5)
                    
        except Exception as e:
            # Catch-all for any errors in the handler itself (not from pybsap)
            logger.error(f"Fatal error in serial handler thread: {str(e)}", exc_info=True)
            QMetaObject.invokeMethod(
                self,
                "_handle_serial_error",
                Qt.QueuedConnection,
                f"Fatal handler error: {str(e)}"
            )
        finally:
            logger.info("Serial handler thread exiting")
    
    # Slave operations
    def add_slave(self):
        """Add a new slave."""
        if not self.project:
            return
        
        existing_ids = self.project.get_slave_ids()
        dialog = SlaveDialog(existing_ids=existing_ids, parent=self)
        dialog.slave_saved.connect(self.on_slave_saved)
        dialog.exec()
    
    def edit_slave(self, slave_id: int):
        """Edit an existing slave."""
        if not self.project:
            return
        
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        dialog = SlaveDialog(slave=slave, parent=self)
        dialog.slave_saved.connect(self.on_slave_saved)
        dialog.exec()
    
    def delete_slave(self, slave_id: int):
        """Delete a slave."""
        if not self.project:
            return
        
        reply = QMessageBox.question(
            self,
            "Delete Slave",
            f"Are you sure you want to delete Slave {slave_id}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.project.remove_slave(slave_id)
            self.explorer.refresh()
            logger.info(f"Deleted slave {slave_id}")
    
    def duplicate_slave(self, slave_id: int):
        """Duplicate a slave."""
        if not self.project:
            return
        
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        # Find next available ID
        existing_ids = self.project.get_slave_ids()
        new_id = max(existing_ids) + 1 if existing_ids else 1
        
        # Create duplicate
        import copy
        new_slave = copy.deepcopy(slave)
        new_slave.slave_id = new_id
        new_slave.name = f"{slave.name} (Copy)" if slave.name else ""
        
        self.project.add_slave(new_slave)
        self.explorer.refresh()
        logger.info(f"Duplicated slave {slave_id} as {new_id}")
    
    def on_slave_saved(self, slave: SlaveConfig):
        """Handle slave saved."""
        # Add or update slave
        existing = self.project.get_slave(slave.slave_id)
        if not existing:
            self.project.add_slave(slave)
        
        self.explorer.refresh()
        logger.info(f"Slave {slave.slave_id} saved")
    
    def on_slave_selected(self, slave_id: int):
        """Handle slave selection."""
        slave = self.project.get_slave(slave_id)
        if slave:
            self.properties.show_slave_properties(slave)
    
    # Server operations
    def add_server(self, slave_id: int):
        """Add a server to a slave."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        dialog = ServerDialog(parent=self)
        dialog.server_saved.connect(lambda server: self.on_server_saved(slave_id, server))
        dialog.exec()
    
    def edit_server(self, slave_id: int, server_id: int):
        """Edit a server."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        server = slave.get_server(server_id)
        if not server:
            return
        
        dialog = ServerDialog(server=server, parent=self)
        dialog.server_saved.connect(lambda s: self.on_server_saved(slave_id, s))
        dialog.exec()
    
    def delete_server(self, slave_id: int, server_id: int):
        """Delete a server."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        reply = QMessageBox.question(
            self,
            "Delete Server",
            f"Are you sure you want to delete Server {server_id}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            slave.remove_server(server_id)
            self.explorer.refresh()
            logger.info(f"Deleted server {server_id} from slave {slave_id}")
    
    def on_server_saved(self, slave_id: int, server: ServerConfig):
        """Handle server saved."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        # Add or update server
        existing = slave.get_server(server.server_id)
        if not existing:
            slave.add_server(server)
        
        self.explorer.refresh()
        logger.info(f"Server {server.server_id} saved for slave {slave_id}")
    
    def on_server_selected(self, slave_id: int, server_id: int):
        """Handle server selection."""
        slave = self.project.get_slave(slave_id)
        if slave:
            server = slave.get_server(server_id)
            if server:
                self.properties.show_server_properties(server)
    
    # Data list operations
    def add_list(self, slave_id: int):
        """Add a data list to a slave."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        dialog = DataListDialog(parent=self)
        dialog.list_saved.connect(lambda lst: self.on_list_saved(slave_id, lst))
        dialog.exec()
    
    def edit_list(self, slave_id: int, struct_num: int):
        """Edit a data list."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        data_list = slave.get_data_list(struct_num)
        if not data_list:
            return
        
        dialog = DataListDialog(data_list=data_list, parent=self)
        dialog.list_saved.connect(lambda lst: self.on_list_saved(slave_id, lst))
        dialog.exec()
    
    def delete_list(self, slave_id: int, struct_num: int):
        """Delete a data list."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        reply = QMessageBox.question(
            self,
            "Delete Data List",
            f"Are you sure you want to delete List {struct_num}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            slave.remove_data_list(struct_num)
            self.explorer.refresh()
            logger.info(f"Deleted list {struct_num} from slave {slave_id}")
    
    def on_list_saved(self, slave_id: int, data_list: DataListConfig):
        """Handle data list saved."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        # Add or update data list
        existing = slave.get_data_list(data_list.struct_num)
        if not existing:
            slave.add_data_list(data_list)
        
        self.explorer.refresh()
        logger.info(f"Data list {data_list.struct_num} saved for slave {slave_id}")
    
    def on_list_selected(self, slave_id: int, struct_num: int):
        """Handle data list selection - show in data viewer."""
        slave = self.project.get_slave(slave_id)
        if slave:
            data_list = slave.get_data_list(struct_num)
            if data_list:
                # Show properties in properties panel
                self.properties.show_list_properties(data_list)
                
                # Show data in central viewer (with live updates if connected)
                self.data_viewer.show_data_list(
                    slave_id=slave_id,
                    struct_num=struct_num,
                    initial_values=data_list.values,
                    context=self.server_context,
                    is_connected=self.is_connected
                )
    
    # Export/Import operations
    def export_slave_dialog(self, slave_id: int):
        """Export a slave."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Slave",
            f"slave_{slave_id}.json",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            try:
                export_slave(slave, filename)
                logger.info(f"Exported slave {slave_id} to {filename}")
                self.statusbar.showMessage(f"Exported to {filename}", 5000)
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export slave:\n{str(e)}")
    
    def export_server_dialog(self, slave_id: int, server_id: int):
        """Export a server."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        server = slave.get_server(server_id)
        if not server:
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Server",
            f"server_{server_id}.json",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            try:
                export_server(server, filename)
                logger.info(f"Exported server {server_id} to {filename}")
                self.statusbar.showMessage(f"Exported to {filename}", 5000)
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export server:\n{str(e)}")
    
    def export_list_dialog(self, slave_id: int, struct_num: int):
        """Export a data list."""
        slave = self.project.get_slave(slave_id)
        if not slave:
            return
        
        data_list = slave.get_data_list(struct_num)
        if not data_list:
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Data List",
            f"list_{struct_num}.json",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            try:
                export_data_list(data_list, filename)
                logger.info(f"Exported list {struct_num} to {filename}")
                self.statusbar.showMessage(f"Exported to {filename}", 5000)
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export list:\n{str(e)}")
    
    def import_slave(self):
        """Import a slave."""
        if not self.project:
            return
        
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Import Slave",
            "",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if not filename:
            return
        
        try:
            data = import_from_json(filename)
            if data.get('type') != 'slave':
                raise ValueError("Invalid file type")
            
            slave = SlaveConfig.from_dict(data['data'])
            
            # Check for ID conflicts
            if self.project.get_slave(slave.slave_id):
                reply = QMessageBox.question(
                    self,
                    "Slave ID Conflict",
                    f"Slave {slave.slave_id} already exists. Assign new ID?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.Yes
                )
                
                if reply == QMessageBox.Yes:
                    existing_ids = self.project.get_slave_ids()
                    slave.slave_id = max(existing_ids) + 1 if existing_ids else 1
                else:
                    return
            
            self.project.add_slave(slave)
            self.explorer.refresh()
            logger.info(f"Imported slave from {filename}")
            self.statusbar.showMessage(f"Imported slave {slave.slave_id}", 5000)
        except Exception as e:
            QMessageBox.critical(self, "Import Error", f"Failed to import slave:\n{str(e)}")
    
    def import_server(self):
        """Import a server (prompt for target slave)."""
        QMessageBox.information(self, "Import Server", "Please select a slave in the project explorer, then right-click and choose 'Add Server' to import.")
    
    def import_list(self):
        """Import a data list (prompt for target slave)."""
        QMessageBox.information(self, "Import Data List", "Please select a slave in the project explorer, then right-click and choose 'Add Data List' to import.")
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About BSAP Simulator Pro",
            "<h2>BSAP Simulator Pro</h2>"
            "<p>A professional-grade GUI application for BSAP (Bristol Standard Asynchronous Protocol) simulation and testing.</p>"
            "<p><b>Features:</b></p>"
            "<ul>"
            "<li>Modern dark UI with VS Code theme</li>"
            "<li>Serial port configuration and monitoring</li>"
            "<li>Project management with import/export</li>"
            "<li>Real-time communication logging</li>"
            "</ul>"
            "<p>Built with PySide6 and the pybsap library.</p>"
        )
    
    def get_text_input(self, title: str, label: str) -> tuple:
        """Show input dialog and return text."""
        from PySide6.QtWidgets import QInputDialog
        return QInputDialog.getText(self, title, label)
    
    def closeEvent(self, event):
        """Handle window close event."""
        logger.info("Application closing...")
        
        try:
            # Only confirm if there's a project with potential changes
            if self.project and self.project_file_path and not self.confirm_discard_changes():
                event.ignore()
                return
            
            if self.is_connected:
                try:
                    logger.info("Disconnecting before closing...")
                    self.disconnect()
                except Exception as e:
                    logger.error(f"Error disconnecting on close: {str(e)}", exc_info=True)
            
            # End any active log session
            try:
                self.console.end_log_session()
            except Exception as e:
                logger.error(f"Error ending log session on close: {str(e)}")
            
            logger.info("Application closed successfully")
            event.accept()
            
        except Exception as e:
            logger.error(f"Error during application close: {str(e)}", exc_info=True)
            # Accept anyway to allow closing
            event.accept()
