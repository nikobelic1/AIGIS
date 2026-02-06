# QGIS MCP Services Management

This directory contains scripts for managing all QGIS MCP services.

## Overview

The project includes 15 QGIS MCP services, each running on a different port:

| Service Name | Port | Description |
|-------------|------|-------------|
| qgis-vector-geometry-buffer-mcp | 32821 | Buffer and offset operations |
| qgis-vector-geometry-hull-bounds-mcp | 32822 | Convex hull and bounds operations |
| qgis-vector-geometry-vertex-mcp | 32823 | Vertex manipulation |
| qgis-vector-analysis-overlay-mcp | 32824 | Overlay analysis operations |
| qgis-vector-general-creation-mcp | 32825 | Vector layer creation |
| qgis-vector-geometry-transform-mcp | 32826 | Geometry transformations |
| qgis-vector-polygon-line-mcp | 32827 | Polygon and line operations |
| qgis-vector-table-selection-mcp | 32828 | Table and selection operations |
| qgis-raster-analysis-mcp | 32829 | Raster analysis operations |
| qgis-raster-tools-creation-mcp | 32830 | Raster creation tools |
| qgis-gdal-raster-mcp | 32831 | GDAL raster operations |
| qgis-gdal-vector-mcp | 32832 | GDAL vector operations |
| qgis-cartography-plots-mcp | 32833 | Cartography and plotting |
| qgis-database-network-mcp | 32834 | Database and network operations |
| qgis-metadata-reader-mcp | 32835 | File metadata reader (TIFF, CSV, SHP) |

## Management Scripts

### 1. Start All Services

```bash
cd services
./run.sh
```

By default, services bind to `127.0.0.1` (localhost only). To allow external access:

```bash
# Allow external access
MCP_HOST=0.0.0.0 ./run.sh
```

This script will:
- Check if the virtual environment exists
- Start all 15 services in the background
- Create log files in `services/logs/` for each service
- Save PID files in `services/pids/` for each service
- Display the status of each service

### 2. Stop All Services

```bash
cd services
./stop.sh
```

This script will:
- Stop all running services gracefully
- Force stop if a service doesn't respond within 5 seconds
- Remove PID files
- Preserve log files for debugging

### 3. Check Service Status

```bash
cd services
./status.sh
```

This script will:
- Display a summary of running/stopped services
- Show PID and port for each running service
- Identify stale PID files

## Log Files

Each service has its own log file in the `services/logs/` directory:

```bash
# View logs for a specific service
tail -f services/logs/qgis-vector-geometry-buffer-mcp.log

# View all logs
tail -f services/logs/*.log

# Search for errors in logs
grep -i error services/logs/*.log
```

## Directory Structure

```
services/
├── run.sh              # Start all services
├── stop.sh             # Stop all services
├── status.sh           # Check service status
├── logs/               # Log files (created automatically)
│   ├── service1.log
│   ├── service2.log
│   └── ...
├── pids/               # PID files (created automatically)
│   ├── service1.pid
│   ├── service2.pid
│   └── ...
└── qgis-*-mcp/        # Individual service directories
```

## Prerequisites

1. Python virtual environment must be created:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Linux/Mac
   # or
   .venv\Scripts\activate     # On Windows
   ```

2. Install dependencies for each service:
   ```bash
   cd services/qgis-*-mcp
   pip install -e .
   ```

## Troubleshooting

### Service Won't Start

1. Check the log file:
   ```bash
   tail -f services/logs/<service-name>.log
   ```

2. Ensure the virtual environment is activated and dependencies are installed

3. Check if the port is already in use:
   ```bash
   netstat -tuln | grep <port-number>
   ```

### Service Shows as "DEAD" in Status

This means the PID file exists but the process is not running. The `status.sh` script will identify these. You can:

1. Clean up stale PID files:
   ```bash
   rm services/pids/*.pid
   ```

2. Restart the services:
   ```bash
   ./run.sh
   ```

### Port Conflicts

If you encounter port conflicts, you can modify the port assignments in [run.sh](run.sh). Each service's `start_service` call includes a port parameter that can be changed.

## Enabling External Access

By default, all services bind to `127.0.0.1` (localhost) for security. To allow external access:

### 1. Start Services with External Binding

```bash
# Set environment variable to bind to all interfaces
MCP_HOST=0.0.0.0 ./run.sh
```

### 2. Configure Firewall

**Using UFW (Ubuntu/Debian):**

```bash
# Open port range for all services
sudo ufw allow 32821:32835/tcp

# Or allow only from specific network
sudo ufw allow from 192.168.0.0/24 to any port 32821:32835 proto tcp

# Reload firewall
sudo ufw reload

# Check status
sudo ufw status verbose
```

**Using iptables:**

```bash
# Open port range
sudo iptables -A INPUT -p tcp --dport 32821:32835 -j ACCEPT

# Save rules
sudo iptables-save | sudo tee /etc/iptables/rules.v4
```

**Using firewalld (CentOS/RHEL):**

```bash
# Open port range
sudo firewall-cmd --permanent --add-port=32821-32835/tcp

# Reload firewall
sudo firewall-cmd --reload
```

### 3. Verify Ports are Open

```bash
# Check listening ports
sudo netstat -tuln | grep -E "3282[1-9]|3283[0-5]"

# Or using ss
sudo ss -tuln | grep -E "3282[1-9]|3283[0-5]"
```

### Security Considerations

- Only expose services if absolutely necessary
- Consider using a reverse proxy (Nginx/Apache) instead of direct exposure
- Use SSH tunneling for remote access when possible
- Implement authentication if exposing to the internet
- Monitor access logs regularly

## Manual Service Management

To start a single service manually:

```bash
# Local access only (default)
cd services/qgis-vector-geometry-buffer-mcp/src
python -m qgis_vector_geometry_buffer_mcp.server --port 32821 --host 127.0.0.1

# Allow external access
python -m qgis_vector_geometry_buffer_mcp.server --port 32821 --host 0.0.0.0
```

## Integration with Claude Desktop

To use these services with Claude Desktop, add them to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "qgis-vector-geometry-buffer": {
      "command": "python",
      "args": ["-m", "qgis_vector_geometry_buffer_mcp.server", "--port", "32821"],
      "cwd": "/path/to/qgisToolMCP/services/qgis-vector-geometry-buffer-mcp/src"
    }
    // ... add other services
  }
}
```

## Notes

- All services run on `localhost (127.0.0.1)` by default
- Services use SSE (Server-Sent Events) transport
- Log files are preserved when stopping services for debugging
- PID files are automatically cleaned up when services stop properly
