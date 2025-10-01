# BSAP Simulator Pro - Getting Started Guide

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step 1: Install Dependencies

Navigate to the `bsap-simulator-pro` folder and install required packages:

```powershell
cd bsap-simulator-pro
pip install -r requirements.txt
```

### Step 2: Install Parent pybsap Library

Make sure the parent pybsap library is installed or accessible:

```powershell
cd ..
pip install -e .
```

Or add the parent directory to your PYTHONPATH.

## Running the Application

From the `bsap-simulator-pro` directory:

```powershell
python main.py
```

## Quick Start Tutorial

### Creating Your First Project

1. **Launch the Application**
   - Run `python main.py`
   - The app will start with a new project dialog

2. **Configure Serial Port**
   - Go to `Tools → Serial Configuration`
   - Select your COM port from the dropdown
   - Set baud rate (default: 38400)
   - Click "Refresh Ports" if your port isn't listed
   - Click OK to save

3. **Add a Slave**
   - Right-click on the project name in Project Explorer
   - Select "Add Slave"
   - Enter Slave ID (0-255)
   - Give it a descriptive name
   - Click Save

4. **Add Servers to Slave**
   - Expand your slave in the Project Explorer
   - Right-click on "Servers" folder
   - Select "Add Server"
   - Configure:
     - Server ID
     - Struct Type (lists, signals, events)
     - Server and Client struct numbers
   - Click Save

5. **Add Data Lists**
   - Right-click on "Data Lists" folder under your slave
   - Select "Add Data List"
   - Set struct number
   - Click "Add Row" to add values
   - Select type (bool, int, float, str) for each value
   - Enter values
   - Use "Fill Multiple..." for adding many rows at once
   - Click Save

6. **Connect and Monitor**
   - Click the "Connect" button in toolbar
   - Or press `Ctrl+R`
   - Watch the Console panel for communication logs
   - Connection status shown in status bar

7. **Save Your Project**
   - `File → Save Project` or `Ctrl+S`
   - Choose location and filename (.bsap extension)
   - Project includes all slaves, servers, and data lists

## Key Features

### Project Explorer
- **Tree View**: Hierarchical view of all project components
- **Search**: Filter items by name
- **Context Menu**: Right-click items for quick actions
- **Drag & Drop**: Coming in future updates

### Properties Panel
- Shows detailed properties of selected item
- Updates automatically when selecting items
- Read-only view (use Edit dialogs to modify)

### Console Panel
- Real-time communication logs
- Color-coded by severity (Debug/Info/Warning/Error)
- Filter by log level
- Export logs to file
- Clear button to reset view

### Dialogs

#### Serial Configuration
- Port selection with auto-detection
- Baud rate: 300 to 115200
- Data bits: 5, 6, 7, 8
- Parity: None, Even, Odd, Mark, Space
- Stop bits: 1, 1.5, 2
- Timeout configuration

#### Slave Editor
- Slave ID (0-255)
- Name and description
- View server and list count

#### Server Editor
- Server ID (0-255)
- Struct type selection
- Server and client struct numbers
- Name and description

#### Data List Editor
- Struct number (0-255)
- Scrollable value table
- Type selection per row
- Add/Remove individual rows
- Fill Multiple: Quickly add many rows
- Clear All: Remove all values
- Name and description

## Import/Export

### Exporting Components

**Export a Slave** (includes all servers and lists):
1. Right-click on slave in Project Explorer
2. Select "Export"
3. Choose filename and location
4. Saves as JSON file

**Export Server or List**:
- Right-click on specific server or list
- Select "Export"
- Save to JSON file

### Importing Components

**Import Slave**:
1. `File → Import → Import Slave`
2. Select JSON file
3. If ID conflicts, you'll be prompted to assign new ID
4. Slave added to project with all servers and lists

**Import Server/List**:
- Select target slave in Project Explorer
- Right-click on "Servers" or "Data Lists" folder
- Add new item and manually configure
- (Future: direct import option)

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | New Project |
| `Ctrl+O` | Open Project |
| `Ctrl+S` | Save Project |
| `Ctrl+Shift+S` | Save Project As |
| `Ctrl+R` | Connect/Disconnect |
| `Ctrl+Q` | Quit Application |

## Advanced Features

### Duplicating Slaves
- Right-click on slave → "Duplicate"
- Creates copy with next available ID
- Name appended with "(Copy)"
- All servers and lists are duplicated

### Project File Format
- JSON format with .bsap extension
- Human-readable and editable
- Version tracking
- Created and modified timestamps

### Real-time Monitoring
- Live communication when connected
- Logs show all protocol messages
- Error detection and reporting
- Connection status in status bar

## Troubleshooting

### Port Not Detected
- Click "Refresh Ports" in Serial Configuration
- Check device manager for COM port
- Ensure no other application is using the port
- Try unplugging and replugging device

### Connection Failed
- Verify port settings match device
- Check baud rate (common: 9600, 19200, 38400)
- Ensure device is powered on
- Check cable connections

### Import Errors
- Verify JSON file format
- Check file was exported from compatible version
- Use text editor to inspect file structure

### Application Crashes
- Check Console panel for error messages
- Export logs before closing
- Report issues with log files

## Tips and Best Practices

1. **Name Everything**: Use descriptive names for slaves, servers, and lists
2. **Save Often**: Use Ctrl+S frequently to avoid data loss
3. **Test Incrementally**: Start with one slave, test, then add more
4. **Export Templates**: Create and export common configurations
5. **Monitor Console**: Watch for errors and warnings during operation
6. **Document Projects**: Use description fields to document your setup

## Example Workflows

### Setting Up Multiple Similar Slaves

1. Configure first slave completely
2. Test connection to verify it works
3. Right-click slave → Duplicate
4. Edit duplicated slave to change ID
5. Adjust any specific differences
6. Repeat for all needed slaves

### Creating Templates

1. Configure ideal slave setup
2. Export slave to JSON
3. Store in templates folder
4. Import when starting new projects
5. Adjust IDs as needed

### Migrating from Old Simulator

1. Create new project
2. Note all slaves from old system
3. Recreate each slave using dialogs
4. Export for backup
5. Test thoroughly before deployment

## Project Structure

```
bsap-simulator-pro/
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
├── README.md               # Project overview
├── src/
│   ├── ui/                 # User interface components
│   │   ├── main_window.py # Main application window
│   │   ├── project_explorer.py
│   │   ├── properties_panel.py
│   │   ├── console_panel.py
│   │   └── dialogs/       # Configuration dialogs
│   ├── models/            # Data models
│   │   └── project_model.py
│   ├── utils/             # Utility functions
│   │   ├── serialization.py
│   │   └── validators.py
│   └── resources/
│       └── styles/        # Qt stylesheets
└── projects/              # Saved project files

```

## Support and Contributing

For issues, feature requests, or contributions, please refer to the parent pybsap project repository.

## License

This project inherits the license from the parent pybsap project.
