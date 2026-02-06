"""
Tool Registration for QGIS Vector Geometry Hull & Bounds MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .hull_tools import register_hull_tools
from .bounding_tools import register_bounding_tools
from .algorithmic_tools import register_algorithmic_tools
from .shape_creation_tools import register_shape_creation_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all hull and bounds tools"""

    register_hull_tools(mcp, executor)              # 3 tools
    register_bounding_tools(mcp, executor)          # 5 tools
    register_algorithmic_tools(mcp, executor)       # 4 tools
    register_shape_creation_tools(mcp, executor)    # 5 tools

    print(f"✓ Registered 17 QGIS Vector Geometry Hull & Bounds tools")
