"""
Tool Registration for QGIS Raster Analysis MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .raster_cellstack_tools import register_cellstack_tools
from .raster_fuzzy_tools import register_fuzzy_tools
from .raster_frequency_boolean_tools import register_frequency_boolean_tools
from .raster_statistics_tools import register_statistics_tools
from .raster_reclassify_rescale_tools import register_reclassify_rescale_tools
from .raster_zonal_terrain_tools import register_zonal_terrain_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all raster analysis tools"""

    register_cellstack_tools(mcp, executor)              # 6 tools
    register_fuzzy_tools(mcp, executor)                  # 6 tools
    register_frequency_boolean_tools(mcp, executor)      # 5 tools
    register_statistics_tools(mcp, executor)             # 6 tools
    register_reclassify_rescale_tools(mcp, executor)     # 5 tools
    register_zonal_terrain_tools(mcp, executor)          # 8 tools

    print(f"✓ Registered 36 QGIS Raster Analysis tools")
