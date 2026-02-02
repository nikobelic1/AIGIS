#!/bin/bash

# QGIS MCP Services - Stop All Services Script
# This script stops all running QGIS MCP services

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_DIR="$SCRIPT_DIR/pids"
LOG_DIR="$SCRIPT_DIR/logs"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to stop a service
stop_service() {
    local service_name=$1
    local pid_file="$PID_DIR/${service_name}.pid"

    if [ ! -f "$pid_file" ]; then
        echo -e "${YELLOW}✗ $service_name: No PID file found (not running)${NC}"
        return
    fi

    local pid=$(cat "$pid_file")

    if ps -p "$pid" > /dev/null 2>&1; then
        echo -e "${GREEN}Stopping $service_name (PID: $pid)...${NC}"
        kill "$pid"

        # Wait for process to terminate (max 5 seconds)
        local count=0
        while ps -p "$pid" > /dev/null 2>&1 && [ $count -lt 5 ]; do
            sleep 1
            count=$((count + 1))
        done

        # Force kill if still running
        if ps -p "$pid" > /dev/null 2>&1; then
            echo -e "${YELLOW}Force stopping $service_name...${NC}"
            kill -9 "$pid"
            sleep 1
        fi

        if ps -p "$pid" > /dev/null 2>&1; then
            echo -e "${RED}✗ Failed to stop $service_name${NC}"
        else
            echo -e "${GREEN}✓ $service_name stopped successfully${NC}"
            rm -f "$pid_file"
        fi
    else
        echo -e "${YELLOW}✗ $service_name: Process not running (PID $pid)${NC}"
        rm -f "$pid_file"
    fi
}

# Function to stop all services
stop_all_services() {
    local services=(
        "qgis-vector-geometry-buffer-mcp"
        "qgis-vector-geometry-hull-bounds-mcp"
        "qgis-vector-geometry-vertex-mcp"
        "qgis-vector-analysis-overlay-mcp"
        "qgis-vector-general-creation-mcp"
        "qgis-vector-geometry-transform-mcp"
        "qgis-vector-polygon-line-mcp"
        "qgis-vector-table-selection-mcp"
        "qgis-raster-analysis-mcp"
        "qgis-raster-tools-creation-mcp"
        "qgis-gdal-raster-mcp"
        "qgis-gdal-vector-mcp"
        "qgis-cartography-plots-mcp"
        "qgis-database-network-mcp"
        "qgis-metadata-reader-mcp"
    )

    for service in "${services[@]}"; do
        stop_service "$service"
    done
}

# Main execution
echo "=========================================="
echo "QGIS MCP Services - Stopping All Services"
echo "=========================================="
echo ""

if [ ! -d "$PID_DIR" ]; then
    echo -e "${YELLOW}No PID directory found. Services may not be running.${NC}"
    exit 0
fi

stop_all_services

echo ""
echo "=========================================="
echo "All services have been stopped!"
echo "=========================================="
echo ""
echo "Note: Log files are preserved in $LOG_DIR"
echo "To view logs: tail -f $LOG_DIR/<service-name>.log"
echo ""
