#!/bin/bash
# 安装所有QGIS MCP服务

cd /home/wzy/qgisToolMCP/services

echo "安装所有QGIS MCP服务..."
echo "========================================"

services=(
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
    echo "正在安装 $service..."
    pip install -e "$service" -q || echo "警告: $service 安装失败"
done

echo ""
echo "========================================"
echo "所有服务安装完成！"
echo ""
echo "现在可以运行: cd services && ./run.sh"
