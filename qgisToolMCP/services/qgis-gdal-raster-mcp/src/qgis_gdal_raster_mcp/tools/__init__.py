"""
Tool Registration for QGIS GDAL Raster MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .gdal_raster_analysis_tools import register_gdal_raster_analysis_tools
from .gdal_raster_conversion_tools import register_gdal_raster_conversion_tools
from .gdal_raster_extraction_tools import register_gdal_raster_extraction_tools
from .gdal_raster_misc_tools import register_gdal_raster_misc_tools
from .gdal_raster_projection_tools import register_gdal_raster_projection_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all GDAL raster tools"""

    register_gdal_raster_analysis_tools(mcp, executor)      # 17 tools
    register_gdal_raster_conversion_tools(mcp, executor)    # 6 tools
    register_gdal_raster_extraction_tools(mcp, executor)    # 4 tools
    register_gdal_raster_misc_tools(mcp, executor)          # 10 tools
    register_gdal_raster_projection_tools(mcp, executor)    # 3 tools

    print(f"✓ Registered 40 QGIS GDAL Raster tools")
