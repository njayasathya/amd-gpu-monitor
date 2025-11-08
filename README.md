# 🎮 AMD GPU Monitor

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-brightgreen.svg)](https://www.docker.com/)

A lightweight, real-time web dashboard for monitoring AMD GPU metrics on Linux. Built with zero external dependencies using only Python's standard library!

![AMD GPU Monitor Dashboard](docs/screenshot.png)

## ✨ Features

- **📊 Real-Time Monitoring** - GPU usage, VRAM, temperature, power consumption
- **💻 Process Tracking** - See which applications are using your GPU
- **🖥️ System Information** - Hardware details, driver info, memory configuration
- **🎨 Beautiful UI** - Modern, responsive design with glass morphism effects
- **🚀 Zero Dependencies** - Pure Python 3, no pip packages required
- **🐳 Docker Ready** - Easy containerized deployment
- **⚡ Lightweight** - Minimal CPU/memory footprint
- **🔄 Auto-Refresh** - Updates every 2 seconds

## 📋 Requirements

### Hardware
- **AMD GPU** with amdgpu driver
  - Radeon RX 400 series or newer
  - Radeon Vega, RDNA, RDNA2, RDNA3
  - AMD APUs with integrated graphics

### Software
- **Linux** (kernel with amdgpu driver)
- **Python 3.7+** (for native installation)
- **Docker** (optional, for containerized deployment)

### Supported Distributions
- Ubuntu 20.04+
- Debian 11+
- Fedora 35+
- Arch Linux
- Any Linux with amdgpu driver

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/amd-gpu-monitor.git
cd amd-gpu-monitor

# Build and run with docker-compose
docker-compose up -d

# Access dashboard
open http://localhost:5555
```

Or use the convenience script:
```bash
./scripts/run-docker.sh
```

### Option 2: Native Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/amd-gpu-monitor.git
cd amd-gpu-monitor

# Run directly (no installation needed!)
python3 src/gpu_monitor.py

# Or use the convenience script
./scripts/run-native.sh
```

## 📊 Metrics Monitored

### GPU Performance
- **Utilization** - Real-time GPU usage percentage (0-100%)
- **Temperature** - GPU edge temperature in Celsius/Fahrenheit
- **Power Draw** - Current power consumption in watts
- **Performance Level** - Current DPM state (auto/high/low)

### Memory
- **VRAM Usage** - Dedicated video memory usage and capacity
- **GTT Memory** - Shared system RAM available to GPU
- **Visible VRAM** - CPU-accessible GPU memory

### Processes
- **Active Applications** - List of processes using GPU
- **Process Details** - PID, name, and command line
- **Real-time Updates** - Live process monitoring

### System Info
- **GPU Model** - Hardware identification
- **Driver Version** - amdgpu driver info
- **PCI Information** - Bus address and IDs
- **Kernel Version** - Linux kernel details

## 🖥️ Dashboard Preview

The dashboard displays 5 main cards:

1. **GPU Utilization** - Usage percentage with progress bar
2. **VRAM Memory** - Used/free/total memory with visualization
3. **Temperature** - Current temperature with color indicators
4. **Power & Performance** - Power draw and performance mode
5. **System Information** - Hardware and driver details
6. **GPU Processes** - Table of applications using GPU

## 🐳 Docker Deployment

### Using docker-compose (Recommended)

```bash
docker-compose up -d
```

### Using Docker CLI

```bash
docker build -t amd-gpu-monitor .

docker run -d \
  --name amd-gpu-monitor \
  -p 5555:5555 \
  -v /sys/class/drm:/sys/class/drm:ro \
  -v /dev/dri:/dev/dri:ro \
  --device=/dev/dri/card0 \
  --device=/dev/dri/renderD128 \
  amd-gpu-monitor
```

### Docker Commands

```bash
# View logs
docker-compose logs -f

# Stop container
docker-compose down

# Restart container
docker-compose restart

# Check status
docker-compose ps
```

## 🔧 Configuration

### Change Port

**Docker:**
Edit `docker-compose.yml`:
```yaml
ports:
  - "8080:5555"  # Change host port to 8080
```

**Native:**
Set environment variable:
```bash
PORT=8080 python3 src/gpu_monitor.py
```

### Custom Refresh Rate

Edit `src/templates/index.html`:
```javascript
// Change from 2000ms (2 seconds) to desired interval
updateInterval = setInterval(updateMetrics, 5000); // 5 seconds
```

## 📚 Data Sources

All metrics are read from Linux sysfs interface:
- `/sys/class/drm/card0/device/gpu_busy_percent` - GPU usage
- `/sys/class/drm/card0/device/mem_info_vram_*` - VRAM metrics
- `/sys/class/drm/card0/device/hwmon/*/temp*` - Temperature sensors
- `/sys/class/drm/card0/device/hwmon/*/power*` - Power metrics

See [GPU-DATA-SOURCES.md](docs/GPU-DATA-SOURCES.md) for complete documentation.

## 🛠️ Troubleshooting

### "No GPU found" Error

**Check if GPU is detected:**
```bash
lspci | grep VGA
```

**Check if amdgpu driver is loaded:**
```bash
lsmod | grep amdgpu
```

**Check DRM devices:**
```bash
ls -la /sys/class/drm/
```

### Permission Issues

Make sure you can read GPU metrics:
```bash
cat /sys/class/drm/card0/device/gpu_busy_percent
```

If permission denied, check file permissions or add user to `video` group:
```bash
sudo usermod -a -G video $USER
# Log out and back in
```

### Docker Container Not Starting

**Check logs:**
```bash
docker-compose logs
```

**Verify GPU devices:**
```bash
ls -la /dev/dri/
```

### No Metrics Showing

**Test API endpoint:**
```bash
curl http://localhost:5555/api/metrics | python3 -m json.tool
```

## 🔐 Security Considerations

### Docker
- Container runs as non-root user (uid 1000)
- Read-only mounts for GPU sysfs
- No privileged mode required
- Limited to necessary devices only

### Native
- No root/sudo required for reading metrics
- Web server binds to all interfaces (0.0.0.0)
- Consider firewall rules for production use

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup

```bash
git clone https://github.com/YOUR_USERNAME/amd-gpu-monitor.git
cd amd-gpu-monitor
python3 src/gpu_monitor.py
```

### Code Style
- Follow PEP 8 guidelines
- Use descriptive variable names
- Add docstrings to functions
- Test changes on real AMD hardware

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built using Python's built-in `http.server` module
- Metrics provided by the Linux kernel's amdgpu driver
- Inspired by tools like `radeontop` and `nvtop`

## 📧 Support

- **Issues:** [GitHub Issues](https://github.com/YOUR_USERNAME/amd-gpu-monitor/issues)
- **Discussions:** [GitHub Discussions](https://github.com/YOUR_USERNAME/amd-gpu-monitor/discussions)

## 🔗 Links

- [AMD GPU Driver Documentation](https://www.kernel.org/doc/html/latest/gpu/amdgpu.html)
- [Linux DRM Documentation](https://dri.freedesktop.org/)
- [Docker Documentation](https://docs.docker.com/)

---

**Made with ❤️ for AMD GPU users on Linux**

**Star ⭐ this repo if you find it useful!**
