"""
Tool Registration for QGIS Metadata Reader MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP

from .tiff_metadata import register_tiff_tools
from .csv_metadata import register_csv_tools
from .shapefile_metadata import register_shapefile_tools


def register_tools(mcp: "FastMCP"):
    """Register all metadata reader tools"""

    register_tiff_tools(mcp)        # 1 tool
    register_csv_tools(mcp)         # 1 tool
    register_shapefile_tools(mcp)   # 1 tool

    print(f"✓ Registered 3 Metadata Reader tools")
