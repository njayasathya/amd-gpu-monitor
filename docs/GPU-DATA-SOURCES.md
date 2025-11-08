# GPU Data Sources Documentation

## Overview
This document explains where the GPU monitor reads all hardware metrics from. All data comes from the **Linux kernel's sysfs interface** exposed by the **amdgpu driver**.

**Base Path:** `/sys/class/drm/card0/device/`

---

## 📊 GPU Utilization

### gpu_busy_percent
**File:** `/sys/class/drm/card0/device/gpu_busy_percent`

**Returns:** Integer value 0-100 (percentage)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/gpu_busy_percent
0
```

**Meaning:** GPU is currently 0% busy (idle)

**Update Frequency:** Real-time, updated by kernel driver

---

## 💾 VRAM (Video Memory) Metrics

### VRAM Total
**File:** `/sys/class/drm/card0/device/mem_info_vram_total`

**Returns:** Bytes (integer)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/mem_info_vram_total
2147483648
```

**Conversion:** 2147483648 bytes = 2048 MB = 2.0 GB

**Meaning:** Total VRAM allocated by amdgpu driver

---

### VRAM Used
**File:** `/sys/class/drm/card0/device/mem_info_vram_used`

**Returns:** Bytes (integer)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/mem_info_vram_used
72208384
```

**Conversion:** 72208384 bytes = 68.86 MB = 0.067 GB

**Meaning:** Current VRAM usage by GPU processes

---

### Visible VRAM Total
**File:** `/sys/class/drm/card0/device/mem_info_vis_vram_total`

**Returns:** Bytes (integer)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/mem_info_vis_vram_total
2147483648
```

**Meaning:** Amount of VRAM that is CPU-accessible (usually same as VRAM total for integrated GPUs)

---

### Visible VRAM Used
**File:** `/sys/class/drm/card0/device/mem_info_vis_vram_used`

**Returns:** Bytes (integer)

**Meaning:** Currently used CPU-accessible VRAM

---

## 🌐 GTT Memory (Graphics Translation Table)

### GTT Total
**File:** `/sys/class/drm/card0/device/mem_info_gtt_total`

**Returns:** Bytes (integer)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/mem_info_gtt_total
32565460992
```

**Conversion:** 32565460992 bytes = 30.3 GB

**Meaning:** Total system RAM available to GPU through GTT mapping

**Note:** This is NOT physical GPU memory - it's shared system RAM

---

### GTT Used
**File:** `/sys/class/drm/card0/device/mem_info_gtt_used`

**Returns:** Bytes (integer)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/mem_info_gtt_used
14168064
```

**Conversion:** 14168064 bytes = 13.5 MB

**Meaning:** Amount of system RAM currently mapped for GPU access

---

### Preemptible Memory Used
**File:** `/sys/class/drm/card0/device/mem_info_preempt_used`

**Returns:** Bytes (integer)

**Meaning:** Memory that can be preempted/reclaimed dynamically

---

## 🌡️ Temperature Sensors

### Temperature Input
**File:** `/sys/class/drm/card0/device/hwmon/hwmon*/temp1_input`

**Returns:** Millidegrees Celsius (integer)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/hwmon/hwmon0/temp1_input
39000
```

**Conversion:** 39000 millidegrees = 39°C = 102.2°F

**Formula:** 
- Celsius = value / 1000
- Fahrenheit = (Celsius × 9/5) + 32

---

### Temperature Label
**File:** `/sys/class/drm/card0/device/hwmon/hwmon*/temp1_label`

**Returns:** String (sensor name)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/hwmon/hwmon0/temp1_label
edge
```

**Common Labels:**
- `edge` - GPU edge temperature (most common)
- `junction` - Hotspot/junction temperature
- `mem` - Memory temperature

---

## ⚡ Power Metrics

### Power Average
**File:** `/sys/class/drm/card0/device/hwmon/hwmon*/power1_average`

**Returns:** Microwatts (integer)

**Example:**
```bash
$ cat /sys/class/drm/card0/device/hwmon/hwmon0/power1_average
9032000
```

**Conversion:** 9032000 microwatts = 9.032 watts

**Formula:** watts = microwatts / 1,000,000

---

### Power Capability (Max TDP)
**File:** `/sys/class/drm/card0/device/hwmon/hwmon*/power1_cap`

**Returns:** Microwatts (integer)

**Meaning:** Maximum power limit/TDP

---

## 🎯 Performance Control

### Performance Level
**File:** `/sys/class/drm/card0/device/power_dpm_force_performance_level`

**Returns:** String

**Possible Values:**
- `auto` - Automatic power management (default)
- `low` - Force low performance mode
- `high` - Force high performance mode
- `manual` - Manual control via other interfaces
- `profile_standard` - Standard profile
- `profile_min_sclk` - Minimum shader clock
- `profile_min_mclk` - Minimum memory clock
- `profile_peak` - Peak performance

**Read/Write:** This file can be read AND written to change performance mode

**Example:**
```bash
# Read current mode
$ cat /sys/class/drm/card0/device/power_dpm_force_performance_level
auto

# Force high performance (requires root)
$ echo "high" | sudo tee /sys/class/drm/card0/device/power_dpm_force_performance_level
```

---

### DPM State
**File:** `/sys/class/drm/card0/device/power_dpm_state`

**Returns:** String

**Possible Values:**
- `battery` - Battery/power save mode
- `balanced` - Balanced mode
- `performance` - Performance mode

---

## 🖥️ System Information

### Device UEVENT
**File:** `/sys/class/drm/card0/device/uevent`

**Returns:** Key=Value pairs

**Example:**
```bash
$ cat /sys/class/drm/card0/device/uevent
DRIVER=amdgpu
PCI_CLASS=30000
PCI_ID=1002:1900
PCI_SUBSYS_ID=1002:0124
PCI_SLOT_NAME=0000:01:00.0
MODALIAS=pci:v00001002d00001900sv00001002sd00000124bc03sc00i00
```

**Key Fields:**
- `DRIVER` - Kernel driver name (amdgpu)
- `PCI_ID` - Vendor:Device ID (1002 = AMD, 1900 = Phoenix3)
- `PCI_SLOT_NAME` - PCI bus address
- `PCI_SUBSYS_ID` - Subsystem vendor:device ID

---

### PCI Device Info
**Command:** `lspci -s 01:00.0`

**Returns:** Human-readable GPU name

**Example:**
```bash
$ lspci -s 01:00.0
01:00.0 VGA compatible controller: Advanced Micro Devices, Inc. [AMD/ATI] Phoenix3 (rev d5)
```

---

### Device Vendor
**File:** `/sys/class/drm/card0/device/vendor`

**Returns:** Hex vendor ID

**Example:**
```bash
$ cat /sys/class/drm/card0/device/vendor
0x1002
```

**1002** = AMD

---

### Device ID
**File:** `/sys/class/drm/card0/device/device`

**Returns:** Hex device ID

**Example:**
```bash
$ cat /sys/class/drm/card0/device/device
0x1900
```

**1900** = Phoenix3 GPU

---

## 💻 GPU Process Detection

### Method 1: lsof (List Open Files)
**Command:** `lsof /dev/dri/card0 /dev/dri/renderD128`

**Returns:** List of PIDs with GPU device files open

**Example:**
```bash
$ lsof -t /dev/dri/card0 /dev/dri/renderD128
1446
1502
2812
3083
```

**Device Files:**
- `/dev/dri/card0` - Primary GPU device (display)
- `/dev/dri/renderD128` - Render-only GPU device (compute)

---

### Method 2: Process Info
**Files:**
- `/proc/{PID}/comm` - Process name
- `/proc/{PID}/cmdline` - Full command line (null-separated)

**Example:**
```bash
# Process name
$ cat /proc/3083/comm
python

# Command line
$ cat /proc/3083/cmdline | tr '\0' ' '
/usr/bin/python3 /usr/bin/cli --menu --pager
```

---

## 🔧 Hardware Monitoring (hwmon) Directory

**Path:** `/sys/class/drm/card0/device/hwmon/hwmon*/`

**Common Files:**
- `temp1_input` - Temperature sensor 1
- `temp1_label` - Temperature sensor 1 label
- `temp2_input` - Temperature sensor 2 (if available)
- `power1_average` - Average power consumption
- `power1_cap` - Power limit/cap
- `power1_cap_max` - Maximum power cap
- `power1_cap_min` - Minimum power cap
- `fan1_input` - Fan speed (RPM) - if fan present
- `pwm1` - Fan PWM control (0-255)

**Note:** Not all files are available on all GPUs. Integrated GPUs typically have fewer sensors than discrete GPUs.

---

## 📋 File Permissions

All sysfs files are typically readable by all users:
```bash
$ ls -la /sys/class/drm/card0/device/gpu_busy_percent
-r--r--r-- 1 root root 4096 Nov 7 21:38 gpu_busy_percent
```

- `r--r--r--` means read-only for everyone
- No root/sudo required to read metrics
- Writing to control files (like performance_level) requires root

---

## 🔄 Update Frequency

**Real-time metrics** (updated every kernel tick):
- `gpu_busy_percent`
- `mem_info_vram_used`
- `mem_info_gtt_used`
- `temp1_input`
- `power1_average`

**Static information** (doesn't change):
- `mem_info_vram_total`
- `mem_info_gtt_total`
- `uevent`
- `vendor`, `device`

**Our dashboard polls:** Every 2 seconds via JavaScript fetch API

---

## 🐍 Python Implementation

```python
def read_sysfs_file(path):
    """Safely read a sysfs file"""
    try:
        with open(path, 'r') as f:
            return f.read().strip()
    except:
        return None

# Examples
gpu_usage = read_sysfs_file('/sys/class/drm/card0/device/gpu_busy_percent')
vram_total = read_sysfs_file('/sys/class/drm/card0/device/mem_info_vram_total')
temp = read_sysfs_file('/sys/class/drm/card0/device/hwmon/hwmon0/temp1_input')

# Convert values
gpu_usage_pct = int(gpu_usage) if gpu_usage else 0
vram_total_gb = int(vram_total) / (1024**3) if vram_total else 0
temp_celsius = int(temp) / 1000 if temp else 0
```

---

## 🔍 Troubleshooting

### "No such file or directory"
- Driver not loaded: `sudo modprobe amdgpu`
- Check if GPU detected: `lspci | grep VGA`
- Check driver binding: `ls /sys/class/drm/`

### "Permission denied" 
- Reading: Should work without sudo (check file permissions)
- Writing: Requires root/sudo access

### "Invalid value"
- Some values may be 0 or unavailable depending on GPU state
- Not all sensors available on all GPU models

---

## 📚 References

- **Linux Kernel Documentation:** https://www.kernel.org/doc/html/latest/gpu/amdgpu.html
- **sysfs Documentation:** https://www.kernel.org/doc/Documentation/filesystems/sysfs.txt
- **AMD GPU Driver:** https://dri.freedesktop.org/wiki/amdgpu/
- **DRM Subsystem:** https://www.kernel.org/doc/html/latest/gpu/drm-kms.html

---

## 💡 Tips

1. **All values are plain text** - Easy to read with any tool (cat, Python, shell scripts)
2. **No special libraries needed** - Just file I/O operations
3. **Kernel does the hardware polling** - We just read the cached values
4. **Safe to read frequently** - No performance impact on GPU
5. **Cross-platform (Linux only)** - Works on any Linux system with amdgpu driver

---

**Last Updated:** November 7, 2025  
**GPU:** AMD Phoenix3  
**Driver:** amdgpu  
**Kernel:** 6.12.33-production+truenas
