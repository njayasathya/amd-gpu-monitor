#!/bin/bash
# AMD GPU Monitor - Native Installation Script

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║        AMD GPU Monitor - Native Installation                  ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ ERROR: Python 3 is not installed"
    echo "   Please install Python 3.7 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "✅ Found Python $PYTHON_VERSION"

# Check for AMD GPU
echo "🔍 Checking for AMD GPU..."
if [ ! -d "/sys/class/drm/card0/device" ]; then
    echo "❌ ERROR: No GPU found at /sys/class/drm/card0/device"
    echo "   This tool requires an AMD GPU with the amdgpu driver."
    exit 1
fi

# Check driver
if [ -L "/sys/class/drm/card0/device/driver" ]; then
    DRIVER=$(basename $(readlink /sys/class/drm/card0/device/driver))
    if [ "$DRIVER" != "amdgpu" ]; then
        echo "❌ ERROR: GPU is using '$DRIVER' driver, not 'amdgpu'"
        echo "   This tool only supports AMD GPUs."
        exit 1
    fi
    echo "✅ AMD GPU detected with amdgpu driver"
else
    echo "⚠️  WARNING: Could not verify GPU driver"
fi

echo ""
echo "🚀 Starting AMD GPU Monitor..."
cd src
python3 gpu_monitor.py
