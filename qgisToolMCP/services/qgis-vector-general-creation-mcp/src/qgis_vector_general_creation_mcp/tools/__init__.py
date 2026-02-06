"""
Tool Registration for QGIS Vector General & Creation MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .creation_point_tools import register_point_creation_tools
from .creation_grid_array_tools import register_grid_array_tools
from .general_join_merge_tools import register_join_merge_tools
from .general_layer_management_tools import register_layer_management_tools
from .general_utility_projection_tools import register_utility_projection_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all vector general and creation tools"""

    # Creation tools
    register_point_creation_tools(mcp, executor)          # 11 tools
    register_grid_array_tools(mcp, executor)              # 5 tools

    # General tools
    register_join_merge_tools(mcp, executor)              # 8 tools
    register_layer_management_tools(mcp, executor)        # 12 tools
    register_utility_projection_tools(mcp, executor)      # 12 tools

    print(f"✓ Registered 48 QGIS Vector General & Creation tools")
