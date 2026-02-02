#!/bin/bash
# Launch multiple QGIS MCP services

echo "🚀 Launching QGIS MCP Services..."

# Phase 1: Core Vector Services
echo "Phase 1: Core Vector Services"
cd services/qgis-vector-geometry-buffer-mcp && qgis-vector-geometry-buffer-mcp &
cd services/qgis-vector-geometry-transform-mcp && qgis-vector-geometry-transform-mcp &
cd services/qgis-vector-analysis-overlay-mcp && qgis-vector-analysis-overlay-mcp &
cd services/qgis-vector-general-creation-mcp && qgis-vector-general-creation-mcp &

echo "✓ Launched 4 core vector services"
echo "Use 'pkill -f qgis-vector' to stop all services"
