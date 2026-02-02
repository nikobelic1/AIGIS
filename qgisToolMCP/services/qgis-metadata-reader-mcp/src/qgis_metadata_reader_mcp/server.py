"""
QGIS Metadata Reader MCP Server
File metadata reader for TIFF, CSV, and SHP files

Tool count: 3
Priority: medium
"""

import sys
import argparse
from pathlib import Path
from fastmcp import FastMCP

# Support both module and direct execution
try:
    from .tools import register_tools
except ImportError:
    from tools import register_tools


# Initialize FastMCP server
mcp = FastMCP("QGIS Metadata Reader")

# Register tools at module level
register_tools(mcp)


def main():
    """Main entry point for the server"""
    parser = argparse.ArgumentParser(description="QGIS Metadata Reader MCP Server")
    parser.add_argument('--port', type=int, default=32835, help='Port number for SSE transport')
    parser.add_argument('--host', type=str, default='127.0.0.1', help='Host address for SSE transport')
    args = parser.parse_args()

    mcp.run(transport="sse", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
