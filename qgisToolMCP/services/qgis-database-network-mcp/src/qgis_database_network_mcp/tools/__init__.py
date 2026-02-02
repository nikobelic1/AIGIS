"""
Tool Registration for QGIS Database & Network MCP
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .database_tools import register_database_tools
from .network_tools import register_network_tools
from .other_tools import register_other_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register all database, network, mesh, GPS and utility tools"""

    register_database_tools(mcp, executor)    # 7 tools
    register_network_tools(mcp, executor)     # 5 tools
    register_other_tools(mcp, executor)       # 17 tools (9 mesh + 4 GPS + 3 layer + 1 file)

    print(f"✓ Registered 29 QGIS Database & Network tools")
