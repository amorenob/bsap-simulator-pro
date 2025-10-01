#!/bin/bash
# BSAP Simulator Pro - Installation Script (Linux/Mac)

echo "====================================="
echo "BSAP Simulator Pro - Installation"
echo "====================================="
echo ""

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo "Found: $PYTHON_VERSION"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies."
    exit 1
fi

echo ""
echo "Dependencies installed successfully!"
echo ""

# Check if parent pybsap is accessible
echo "Checking pybsap library access..."
PARENT_PATH="$(dirname "$(pwd)")"
PYBSAP_PATH="$PARENT_PATH/pybsap"

if [ -d "$PYBSAP_PATH" ]; then
    echo "Found pybsap library at: $PYBSAP_PATH"
else
    echo "WARNING: pybsap library not found in expected location."
    echo "The application may not run correctly."
fi

echo ""
echo "====================================="
echo "Installation Complete!"
echo "====================================="
echo ""
echo "To run the application:"
echo "  python3 main.py"
echo ""
echo "For help, see:"
echo "  README.md"
echo "  GETTING_STARTED.md"
echo ""
