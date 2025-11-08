#!/bin/bash
# SingularityEngine Quick Start Script (Linux/Mac)

echo "=== SingularityEngine - Black Hole Simulator ==="
echo ""

# Check Python installation
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found! Please install Python 3.10+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo "Found: $PYTHON_VERSION"

# Check Taichi installation
echo "Checking Taichi installation..."
if ! python3 -c "import taichi" 2>/dev/null; then
    echo "Taichi not found. Installing..."
    python3 -m pip install -U taichi pillow numpy
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to install dependencies!"
        exit 1
    fi
else
    TAICHI_VERSION=$(python3 -c "import taichi; print(taichi.__version__)")
    echo "Found Taichi: $TAICHI_VERSION"
fi

# Run simulation
echo ""
echo "Starting SingularityEngine..."
echo ""
python3 main.py
