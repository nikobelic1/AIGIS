"""
Tool Registration for QGIS Vector Geometry Transform MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .conversion_tools import register_conversion_tools
from .transform_tools import register_transform_tools
from .simplify_tools import register_simplify_tools
from .segmentize_tools import register_segmentize_tools
from .utility_tools import register_utility_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all vector geometry transformation tools"""

    register_conversion_tools(mcp, executor)      # 8 tools
    register_transform_tools(mcp, executor)        # 6 tools
    register_simplify_tools(mcp, executor)         # 6 tools
    register_segmentize_tools(mcp, executor)       # 2 tools
    register_utility_tools(mcp, executor)          # 3 tools

    print(f"✓ Registered 25 QGIS Vector Geometry Transform tools")
