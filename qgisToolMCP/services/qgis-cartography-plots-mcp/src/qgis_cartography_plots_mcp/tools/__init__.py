"""
Tool Registration for QGIS Cartography & Plots MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .cartography_tools import register_cartography_tools
from .plot_tools import register_plot_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all cartography and plot tools"""

    register_cartography_tools(mcp, executor)    # 12 tools
    register_plot_tools(mcp, executor)           # 8 tools

    print(f"✓ Registered 20 QGIS Cartography & Plots tools")
