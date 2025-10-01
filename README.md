# BSAP Simulator Pro

A professional-grade GUI application for BSAP (Bristol Standard Asynchronous Protocol) simulation and testing.

## Features

- **Modern Dark UI**: VS Code-inspired theme with intuitive layout
- **Serial Port Configuration**: Easy setup with auto-detection
- **Project Management**: Save, load, import, and export configurations
- **Real-time Monitoring**: Live data updates and communication logs
- **Comprehensive Editor**: Create and manage slaves, servers, and data lists
- **Professional Tools**: Validation, undo/redo, templates, and more

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure the pybsap library is accessible (install parent package or add to PYTHONPATH)

3. Run the application:
```bash
python main.py
```

## Usage

### Creating a New Project
1. File → New Project
2. Configure serial port settings (Tools → Serial Configuration)
3. Add slaves, servers, and data lists using the project explorer
4. Save your project (File → Save Project)

### Connecting to Device
1. Ensure serial port is configured
2. Click Connect button or use Ctrl+R
3. Monitor communication in the console panel

### Import/Export
- Export individual components: Right-click item → Export
- Import components: File → Import → Select component type

## Project Structure

```
bsap-simulator-pro/
├── main.py                 # Application entry point
├── src/
│   ├── ui/                # User interface components
│   ├── models/            # Data models
│   ├── controllers/       # Business logic
│   ├── utils/             # Utility functions
│   └── resources/         # Styles and assets
└── projects/              # Saved project files
```

## License

See parent pybsap project for license information.

## Contributing

This is a sub-project of pybsap. Contributions should align with the parent project's guidelines.
