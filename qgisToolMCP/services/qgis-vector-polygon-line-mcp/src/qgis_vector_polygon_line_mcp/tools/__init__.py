"""
Tool Registration for QGIS Vector Polygon & Line MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .polygon_tools import register_polygon_tools
from .aggregation_tools import register_aggregation_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all polygon and line tools"""

    register_polygon_tools(mcp, executor)          # 4 tools
    register_aggregation_tools(mcp, executor)      # 3 tools

    print(f"✓ Registered 7 QGIS Vector Polygon & Line tools")
