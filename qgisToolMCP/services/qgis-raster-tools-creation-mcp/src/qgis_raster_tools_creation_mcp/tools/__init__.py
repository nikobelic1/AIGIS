"""
Tool Registration for QGIS Raster Tools & Creation MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .raster_creation_tools import register_raster_creation_tools
from .raster_utility_tools import register_raster_utility_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all raster tools and creation tools"""

    register_raster_creation_tools(mcp, executor)    # 9 tools
    register_raster_utility_tools(mcp, executor)     # 4 tools

    print(f"✓ Registered 13 QGIS Raster Tools & Creation tools")
