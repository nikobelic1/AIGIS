"""
Tool Registration for QGIS Vector Table & Selection MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .selection_tools import register_selection_tools
from .table_tools import register_table_tools
from .vectortiles_tools import register_vectortiles_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all vector table and selection tools"""

    register_selection_tools(mcp, executor)       # 12 tools
    register_table_tools(mcp, executor)           # 13 tools
    register_vectortiles_tools(mcp, executor)     # 2 tools

    print(f"✓ Registered 27 QGIS Vector Table & Selection tools")
