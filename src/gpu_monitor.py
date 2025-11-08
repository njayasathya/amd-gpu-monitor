#!/usr/bin/env python3
"""
AMD GPU Monitoring Dashboard
A lightweight web-based UI for monitoring AMD GPU metrics
Uses only Python built-in modules (no external dependencies!)

Supports: AMD GPUs with amdgpu driver (Radeon RX 400+, Vega, RDNA, RDNA2, RDNA3)
Platform: Linux only
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os
import sys
import time
from urllib.parse import urlparse

def check_amd_gpu():
    """Check if AMD GPU is present and accessible"""
    device_path = "/sys/class/drm/card0/device"
    
    # Check if DRM device exists
    if not os.path.exists(device_path):
        print("❌ ERROR: No GPU device found at /sys/class/drm/card0/device")
        print("   This tool requires an AMD GPU with the amdgpu driver.")
        print("\n   Troubleshooting:")
        print("   1. Check if GPU is detected: lspci | grep VGA")
        print("   2. Check if amdgpu driver is loaded: lsmod | grep amdgpu")
        print("   3. Check DRM devices: ls /sys/class/drm/")
        return False
    
    # Check if it's an AMD GPU
    driver_path = os.path.join(device_path, "driver")
    if os.path.islink(driver_path):
        driver_name = os.path.basename(os.readlink(driver_path))
        if driver_name != "amdgpu":
            print(f"❌ ERROR: GPU is using '{driver_name}' driver, not 'amdgpu'")
            print("   This tool only supports AMD GPUs with the amdgpu driver.")
            return False
    
    # Check if we can read GPU metrics
    test_file = os.path.join(device_path, "gpu_busy_percent")
    if not os.path.exists(test_file):
        print("⚠️  WARNING: GPU device found but gpu_busy_percent is not available")
        print("   The amdgpu driver may not be properly initialized.")
    
    # Try to read vendor ID
    vendor_path = os.path.join(device_path, "vendor")
    if os.path.exists(vendor_path):
        try:
            with open(vendor_path, 'r') as f:
                vendor = f.read().strip()
                if vendor != "0x1002":
                    print(f"⚠️  WARNING: GPU vendor ID is {vendor}, expected 0x1002 (AMD)")
        except:
            pass
    
    print("✅ AMD GPU detected successfully!")
    return True

class AMDGPUMonitor:
    def __init__(self):
        self.device_path = "/sys/class/drm/card0/device"
        self.hwmon_path = None
        self._find_hwmon_path()
    
    def _find_hwmon_path(self):
        """Find the hwmon path for temperature/power sensors"""
        hwmon_base = os.path.join(self.device_path, "hwmon")
        if os.path.exists(hwmon_base):
            for item in os.listdir(hwmon_base):
                if item.startswith("hwmon"):
                    self.hwmon_path = os.path.join(hwmon_base, item)
                    break
    
    def _read_file(self, path):
        """Safely read a sysfs file"""
        try:
            with open(path, 'r') as f:
                return f.read().strip()
        except:
            return None
    
    def get_gpu_usage(self):
        """Get GPU utilization percentage"""
        path = os.path.join(self.device_path, "gpu_busy_percent")
        usage = self._read_file(path)
        return int(usage) if usage else 0
    
    def get_vram_info(self):
        """Get VRAM usage information"""
        total_path = os.path.join(self.device_path, "mem_info_vram_total")
        used_path = os.path.join(self.device_path, "mem_info_vram_used")
        
        total = self._read_file(total_path)
        used = self._read_file(used_path)
        
        if total and used:
            total_gb = int(total) / (1024**3)
            used_gb = int(used) / (1024**3)
            free_gb = total_gb - used_gb
            usage_pct = (int(used) / int(total)) * 100
            
            return {
                'total': round(total_gb, 2),
                'used': round(used_gb, 2),
                'free': round(free_gb, 2),
                'usage_percent': round(usage_pct, 1)
            }
        return None
    
    def get_temperatures(self):
        """Get GPU temperature sensors"""
        temps = []
        if not self.hwmon_path:
            return temps
        
        for file in os.listdir(self.hwmon_path):
            if file.startswith('temp') and file.endswith('_input'):
                temp_path = os.path.join(self.hwmon_path, file)
                label_path = os.path.join(self.hwmon_path, file.replace('_input', '_label'))
                
                temp_val = self._read_file(temp_path)
                label = self._read_file(label_path) or "GPU"
                
                if temp_val:
                    temps.append({
                        'label': label,
                        'value': int(temp_val) // 1000
                    })
        
        return temps
    
    def get_power_info(self):
        """Get power consumption info"""
        if not self.hwmon_path:
            return None
        
        power_path = os.path.join(self.hwmon_path, "power1_average")
        power = self._read_file(power_path)
        
        if power:
            power_watts = int(power) / 1000000
            return round(power_watts, 2)
        
        return None
    
    def get_performance_level(self):
        """Get current performance level"""
        path = os.path.join(self.device_path, "power_dpm_force_performance_level")
        return self._read_file(path) or "unknown"
    
    def get_system_info(self):
        """Get GPU and system information"""
        info = {}
        
        # GPU Model from uevent
        uevent_path = os.path.join(self.device_path, "uevent")
        uevent_data = self._read_file(uevent_path)
        if uevent_data:
            for line in uevent_data.split('\n'):
                if 'PCI_ID=' in line:
                    info['pci_id'] = line.split('=')[1]
                elif 'DRIVER=' in line:
                    info['driver'] = line.split('=')[1]
        
        # GPU Name from lspci
        try:
            import subprocess
            result = subprocess.run(
                ['lspci', '-s', '01:00.0'],
                capture_output=True,
                text=True,
                timeout=2
            )
            if result.stdout:
                # Extract GPU name from lspci output
                parts = result.stdout.split(':')
                if len(parts) >= 3:
                    info['gpu_name'] = parts[2].strip()
        except:
            info['gpu_name'] = 'AMD GPU'
        
        # VRAM Memory Info
        vram = self.get_vram_info()
        if vram:
            info['vram_total'] = f"{vram['total']} GB"
        
        # GTT Memory Info
        gtt_total_path = os.path.join(self.device_path, "mem_info_gtt_total")
        gtt_total = self._read_file(gtt_total_path)
        if gtt_total:
            gtt_gb = int(gtt_total) / (1024**3)
            info['gtt_total'] = f"{round(gtt_gb, 1)} GB"
        
        # Visible VRAM
        vis_vram_path = os.path.join(self.device_path, "mem_info_vis_vram_total")
        vis_vram = self._read_file(vis_vram_path)
        if vis_vram:
            vis_gb = int(vis_vram) / (1024**3)
            info['visible_vram'] = f"{round(vis_gb, 2)} GB"
        
        # Kernel version
        try:
            with open('/proc/version', 'r') as f:
                version_line = f.read()
                if 'Linux version' in version_line:
                    kernel = version_line.split()[2]
                    info['kernel'] = kernel
        except:
            pass
        
        # Performance level
        info['performance_level'] = self.get_performance_level()
        
        return info
    
    def get_gpu_processes(self):
        """Get list of processes using the GPU"""
        processes = []
        
        # Method 1: Check processes with open GPU device files
        try:
            import subprocess
            # Find processes with /dev/dri/* open
            result = subprocess.run(
                ['lsof', '-t', '/dev/dri/card0', '/dev/dri/renderD128'],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            pids = result.stdout.strip().split('\n')
            for pid in pids:
                if pid and pid.isdigit():
                    try:
                        # Get process info
                        with open(f'/proc/{pid}/comm', 'r') as f:
                            name = f.read().strip()
                        with open(f'/proc/{pid}/cmdline', 'r') as f:
                            cmdline = f.read().replace('\x00', ' ').strip()
                        
                        processes.append({
                            'pid': int(pid),
                            'name': name,
                            'cmdline': cmdline[:100]  # Truncate long commands
                        })
                    except:
                        pass
        except:
            pass
        
        # Method 2: If lsof fails, check common GPU-using processes
        if not processes:
            try:
                import subprocess
                # Look for processes that commonly use GPU
                gpu_keywords = ['Xorg', 'wayland', 'kwin', 'mutter', 'picom', 
                               'chrome', 'firefox', 'vlc', 'mpv', 'ffmpeg',
                               'python', 'blender', 'obs']
                
                ps_output = subprocess.run(
                    ['ps', 'aux'],
                    capture_output=True,
                    text=True,
                    timeout=2
                ).stdout
                
                for line in ps_output.split('\n'):
                    for keyword in gpu_keywords:
                        if keyword.lower() in line.lower():
                            parts = line.split(None, 10)
                            if len(parts) >= 11:
                                try:
                                    processes.append({
                                        'pid': int(parts[1]),
                                        'name': keyword,
                                        'cmdline': parts[10][:100]
                                    })
                                    break  # Only add once per line
                                except:
                                    pass
            except:
                pass
        
        # Remove duplicates by PID
        seen_pids = set()
        unique_processes = []
        for proc in processes:
            if proc['pid'] not in seen_pids:
                seen_pids.add(proc['pid'])
                unique_processes.append(proc)
        
        return unique_processes[:10]  # Limit to 10 processes
    
    def get_all_metrics(self):
        """Get all GPU metrics"""
        return {
            'gpu_usage': self.get_gpu_usage(),
            'vram': self.get_vram_info(),
            'temperatures': self.get_temperatures(),
            'power': self.get_power_info(),
            'performance_level': self.get_performance_level(),
            'processes': self.get_gpu_processes(),
            'system_info': self.get_system_info(),
            'timestamp': time.time()
        }

# Initialize monitor
monitor = AMDGPUMonitor()

class GPUMonitorHandler(BaseHTTPRequestHandler):
    """HTTP request handler for GPU monitoring"""
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/':
            # Serve the main HTML page
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            try:
                with open('templates/index.html', 'r') as f:
                    html_content = f.read()
                self.wfile.write(html_content.encode())
            except FileNotFoundError:
                self.wfile.write(b'<h1>Error: template not found</h1>')
                
        elif parsed_path.path == '/api/metrics':
            # Serve GPU metrics as JSON
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            metrics = monitor.get_all_metrics()
            self.wfile.write(json.dumps(metrics).encode())
        
        else:
            # 404 for other paths
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')

def run_server(port=5555):
    """Start the HTTP server"""
    # Change to script directory to find templates
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    server_address = ('', port)
    httpd = HTTPServer(server_address, GPUMonitorHandler)
    
    print(f'Server running on port {port}')
    print(f'Access at: http://localhost:{port}')
    print('Press Ctrl+C to stop\n')
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('\nShutting down server...')
        httpd.shutdown()

if __name__ == '__main__':
    print("=" * 60)
    print("AMD GPU Monitor - Starting Up")
    print("=" * 60)
    print()
    
    # Check for AMD GPU before starting server
    if not check_amd_gpu():
        print("\n❌ Startup failed: AMD GPU not detected or not accessible")
        print("   Exiting...")
        sys.exit(1)
    
    print()
    
    # Get port from environment variable or use default
    port = int(os.environ.get('PORT', 5555))
    
    run_server(port)
