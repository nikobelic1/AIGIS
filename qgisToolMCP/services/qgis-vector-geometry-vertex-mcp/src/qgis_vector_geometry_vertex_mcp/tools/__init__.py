"""
Tool Registration for QGIS Vector Geometry Vertex MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .vertex_extraction_tools import register_vertex_extraction_tools
from .mvalue_tools import register_mvalue_tools
from .zvalue_tools import register_zvalue_tools
from .point_operation_tools import register_point_operation_tools
from .geometry_utility_tools import register_geometry_utility_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all vertex geometry tools"""

    register_vertex_extraction_tools(mcp, executor)    # 5 tools
    register_mvalue_tools(mcp, executor)               # 4 tools
    register_zvalue_tools(mcp, executor)               # 5 tools
    register_point_operation_tools(mcp, executor)      # 4 tools
    register_geometry_utility_tools(mcp, executor)     # 2 tools

    print(f"✓ Registered 20 QGIS Vector Geometry Vertex tools")
