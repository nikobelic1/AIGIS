"""
Tool Registration for QGIS GDAL Vector MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .gdal_vector_geoprocessing_tools import register_gdal_vector_geoprocessing_tools
from .gdal_vector_conversion_tools import register_gdal_vector_conversion_tools
from .gdal_vector_misc_tools import register_gdal_vector_misc_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all GDAL vector tools"""

    register_gdal_vector_geoprocessing_tools(mcp, executor)    # 7 tools
    register_gdal_vector_conversion_tools(mcp, executor)       # 4 tools
    register_gdal_vector_misc_tools(mcp, executor)             # 5 tools

    print(f"✓ Registered 16 QGIS GDAL Vector tools")
