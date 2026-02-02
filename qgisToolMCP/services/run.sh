#!/bin/bash

# QGIS MCP Services - Start All Services Script
# This script starts all QGIS MCP services in the background and logs their output

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
LOG_DIR="$SCRIPT_DIR/logs"
PID_DIR="$SCRIPT_DIR/pids"

# Default host address - can be overridden by environment variable
# Use 127.0.0.1 for localhost only (default, secure)
# Use 0.0.0.0 to allow external access
DEFAULT_HOST="${MCP_HOST:-127.0.0.1}"

# Create directories if they don't exist
mkdir -p "$LOG_DIR"
mkdir -p "$PID_DIR"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to check if virtual environment exists
check_venv() {
    # 使用全局AIGIS环境，不需要.venv
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}Error: Python3 not found${NC}"
        exit 1
    fi
    # 确保QGIS可用
    python3 -c "from qgis.core import QgsApplication" 2>/dev/null || {
        echo -e "${RED}Error: QGIS Python bindings not found${NC}"
        echo "Please activate AIGIS conda environment first"
        exit 1
    }
}

# Function to start a service
start_service() {
    local service_name=$1
    local service_path=$2
    local port=$3
    local host=${4:-$DEFAULT_HOST}

    local log_file="$LOG_DIR/${service_name}.log"
    local pid_file="$PID_DIR/${service_name}.pid"
    local service_dir="$SCRIPT_DIR/$service_path"

    # Check if service is already running
    if [ -f "$pid_file" ]; then
        local old_pid=$(cat "$pid_file")
        if ps -p "$old_pid" > /dev/null 2>&1; then
            echo -e "${YELLOW}Service $service_name is already running (PID: $old_pid)${NC}"
            return
        else
            rm -f "$pid_file"
        fi
    fi

    echo -e "${GREEN}Starting $service_name on port $port...${NC}"

    # 使用当前环境的python（AIGIS conda环境）
    cd "$service_dir"
    nohup python3 -m "${service_name//-/_}.server" \
        --host "$host" --port "$port" \
        > "$log_file" 2>&1 &

    local pid=$!
    echo $pid > "$pid_file"

    # Wait a moment to check if the process started successfully
    sleep 1
    if ps -p $pid > /dev/null 2>&1; then
        echo -e "${GREEN}✓ $service_name started successfully (PID: $pid)${NC}"
        echo "  Log file: $log_file"
    else
        echo -e "${RED}✗ Failed to start $service_name${NC}"
        echo "  Check log file: $log_file"
        rm -f "$pid_file"
    fi

    cd "$SCRIPT_DIR"
}

# Main execution
echo "=========================================="
echo "QGIS MCP Services - Starting All Services"
echo "=========================================="
echo ""

# Check virtual environment
check_venv

echo "Binding to host: $DEFAULT_HOST"
if [ "$DEFAULT_HOST" = "0.0.0.0" ]; then
    echo -e "${YELLOW}⚠ WARNING: Services will be accessible from external networks!${NC}"
    echo -e "${YELLOW}⚠ Make sure your firewall is configured properly.${NC}"
fi
echo ""

# Start all services with their respective ports
# Note: Fixed port conflict - qgis-vector-geometry-transform-mcp changed from 32822 to 32826
start_service "qgis-vector-geometry-buffer-mcp" "qgis-vector-geometry-buffer-mcp/src" 32821
start_service "qgis-vector-geometry-hull-bounds-mcp" "qgis-vector-geometry-hull-bounds-mcp/src" 32822
start_service "qgis-vector-geometry-vertex-mcp" "qgis-vector-geometry-vertex-mcp/src" 32823
start_service "qgis-vector-analysis-overlay-mcp" "qgis-vector-analysis-overlay-mcp/src" 32824
start_service "qgis-vector-general-creation-mcp" "qgis-vector-general-creation-mcp/src" 32825
start_service "qgis-vector-geometry-transform-mcp" "qgis-vector-geometry-transform-mcp/src" 32826
start_service "qgis-vector-polygon-line-mcp" "qgis-vector-polygon-line-mcp/src" 32827
start_service "qgis-vector-table-selection-mcp" "qgis-vector-table-selection-mcp/src" 32828
start_service "qgis-raster-analysis-mcp" "qgis-raster-analysis-mcp/src" 32829
start_service "qgis-raster-tools-creation-mcp" "qgis-raster-tools-creation-mcp/src" 32830
start_service "qgis-gdal-raster-mcp" "qgis-gdal-raster-mcp/src" 32831
start_service "qgis-gdal-vector-mcp" "qgis-gdal-vector-mcp/src" 32832
start_service "qgis-cartography-plots-mcp" "qgis-cartography-plots-mcp/src" 32833
start_service "qgis-database-network-mcp" "qgis-database-network-mcp/src" 32834
start_service "qgis-metadata-reader-mcp" "qgis-metadata-reader-mcp/src" 32835

echo ""
echo "=========================================="
echo "All services have been started!"
echo "=========================================="
echo ""
echo "Logs directory: $LOG_DIR"
echo "PIDs directory: $PID_DIR"
echo ""
echo "To view logs for a specific service:"
echo "  tail -f $LOG_DIR/<service-name>.log"
echo ""
echo "To stop all services:"
echo "  ./stop.sh"
echo ""
