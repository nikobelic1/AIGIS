#!/bin/bash

# QGIS MCP Services - Status Check Script
# This script shows the status of all QGIS MCP services

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_DIR="$SCRIPT_DIR/pids"
LOG_DIR="$SCRIPT_DIR/logs"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check service status
check_service() {
    local service_name=$1
    local port=$2
    local pid_file="$PID_DIR/${service_name}.pid"

    printf "%-45s " "$service_name"

    if [ ! -f "$pid_file" ]; then
        echo -e "${RED}NOT RUNNING${NC}"
        return 1
    fi

    local pid=$(cat "$pid_file")

    if ps -p "$pid" > /dev/null 2>&1; then
        echo -e "${GREEN}RUNNING${NC} (PID: $pid, Port: $port)"
        return 0
    else
        echo -e "${RED}DEAD${NC} (stale PID file: $pid)"
        return 1
    fi
}

# Function to get service count
get_service_count() {
    local services=(
        "qgis-vector-geometry-buffer-mcp:32821"
        "qgis-vector-geometry-hull-bounds-mcp:32822"
        "qgis-vector-geometry-vertex-mcp:32823"
        "qgis-vector-analysis-overlay-mcp:32824"
        "qgis-vector-general-creation-mcp:32825"
        "qgis-vector-geometry-transform-mcp:32826"
        "qgis-vector-polygon-line-mcp:32827"
        "qgis-vector-table-selection-mcp:32828"
        "qgis-raster-analysis-mcp:32829"
        "qgis-raster-tools-creation-mcp:32830"
        "qgis-gdal-raster-mcp:32831"
        "qgis-gdal-vector-mcp:32832"
        "qgis-cartography-plots-mcp:32833"
        "qgis-database-network-mcp:32834"
        "qgis-metadata-reader-mcp:32835"
    )

    local running=0
    local total=${#services[@]}

    for service_info in "${services[@]}"; do
        IFS=':' read -r service_name port <<< "$service_info"
        local pid_file="$PID_DIR/${service_name}.pid"

        if [ -f "$pid_file" ]; then
            local pid=$(cat "$pid_file")
            if ps -p "$pid" > /dev/null 2>&1; then
                running=$((running + 1))
            fi
        fi
    done

    echo "$running $total"
}

# Main execution
echo "=========================================="
echo "QGIS MCP Services - Status Report"
echo "=========================================="
echo ""

if [ ! -d "$PID_DIR" ]; then
    echo -e "${YELLOW}No PID directory found. No services appear to be running.${NC}"
    echo ""
    echo "To start services: ./run.sh"
    exit 0
fi

# Get service counts
read running total <<< "$(get_service_count)"

echo -e "${BLUE}Service Status Summary: $running/$total running${NC}"
echo ""
printf "%-45s %s\n" "SERVICE NAME" "STATUS"
echo "--------------------------------------------------------------------"

# Check all services
check_service "qgis-vector-geometry-buffer-mcp" 32821
check_service "qgis-vector-geometry-hull-bounds-mcp" 32822
check_service "qgis-vector-geometry-vertex-mcp" 32823
check_service "qgis-vector-analysis-overlay-mcp" 32824
check_service "qgis-vector-general-creation-mcp" 32825
check_service "qgis-vector-geometry-transform-mcp" 32826
check_service "qgis-vector-polygon-line-mcp" 32827
check_service "qgis-vector-table-selection-mcp" 32828
check_service "qgis-raster-analysis-mcp" 32829
check_service "qgis-raster-tools-creation-mcp" 32830
check_service "qgis-gdal-raster-mcp" 32831
check_service "qgis-gdal-vector-mcp" 32832
check_service "qgis-cartography-plots-mcp" 32833
check_service "qgis-database-network-mcp" 32834
check_service "qgis-metadata-reader-mcp" 32835

echo ""
echo "=========================================="
echo ""
echo "Logs directory: $LOG_DIR"
echo "PIDs directory: $PID_DIR"
echo ""
echo "To view logs: tail -f $LOG_DIR/<service-name>.log"
echo "To stop services: ./stop.sh"
echo ""
