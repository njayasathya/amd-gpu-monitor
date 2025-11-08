#!/bin/bash
# AMD GPU Monitor - Build and Run Script

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║           AMD GPU Monitor - Docker Build & Run               ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ ERROR: Docker is not installed"
    echo "   Please install Docker first: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "⚠️  WARNING: docker-compose not found, trying 'docker compose' instead..."
    DOCKER_COMPOSE="docker compose"
else
    DOCKER_COMPOSE="docker-compose"
fi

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
echo "🐳 Building Docker image..."
$DOCKER_COMPOSE build

echo ""
echo "🚀 Starting AMD GPU Monitor..."
$DOCKER_COMPOSE up -d

echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                 ✅ AMD GPU Monitor Started!                   ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Dashboard: http://localhost:5555"
echo "🔧 Container: amd-gpu-monitor"
echo ""
echo "Useful commands:"
echo "  View logs:    $DOCKER_COMPOSE logs -f"
echo "  Stop:         $DOCKER_COMPOSE down"
echo "  Restart:      $DOCKER_COMPOSE restart"
echo "  Status:       $DOCKER_COMPOSE ps"
echo ""
