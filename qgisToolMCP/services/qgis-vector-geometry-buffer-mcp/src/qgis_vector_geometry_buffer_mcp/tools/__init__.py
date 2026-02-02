"""
Tool registration for QGIS Vector Geometry Buffer

This module registers all 12 tools with the MCP server.
Categories: vectorgeometry

Tools:
  Buffer Tools (6):
    - buffer: Create buffer around features
    - wedge_buffers: Create wedge-shaped buffers
    - single_sided_buffer: Create single-sided buffer
    - tapered_buffer: Create tapered buffer along lines
    - variable_width_buffer: Create buffer using M values
    - multi_ring_constant_buffer: Create multi-ring buffers

  Line Tools (6):
    - offset_line: Offset lines by distance
    - extend_lines: Extend lines at start/end
    - line_substring: Extract line substring
    - reverse_line_direction: Reverse line direction
    - split_lines_by_length: Split lines by length
    - merge_lines: Merge connected lines
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

from .buffer_tools import register_buffer_tools
from .line_tools import register_line_tools


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """
    Register all tools with the MCP server

    Args:
        mcp: FastMCP server instance
        executor: QGISExecutor instance
    """

    # Register buffer tools
    register_buffer_tools(mcp, executor)

    # Register line tools
    register_line_tools(mcp, executor)

    print(f"✓ Registered 12 tools for QGIS Vector Geometry Buffer")
    print(f"  - 6 buffer tools")
    print(f"  - 6 line tools")
