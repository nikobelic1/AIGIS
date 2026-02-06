"""
Tool Registration for QGIS Vector Analysis & Overlay MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .analysis_clustering_tools import register_clustering_tools
from .analysis_distance_tools import register_distance_tools
from .analysis_stats_count_tools import register_stats_count_tools
from .analysis_overlap_tools import register_overlap_tools
from .overlay_tools import register_overlay_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all vector analysis and overlay tools"""

    # Analysis tools
    register_clustering_tools(mcp, executor)       # 3 tools
    register_distance_tools(mcp, executor)         # 5 tools
    register_stats_count_tools(mcp, executor)      # 7 tools
    register_overlap_tools(mcp, executor)          # 1 tool

    # Overlay tools
    register_overlay_tools(mcp, executor)          # 8 tools

    print(f"✓ Registered 24 QGIS Vector Analysis & Overlay tools")
