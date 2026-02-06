"""
QGIS GDAL Vector MCP Server
GDAL vector processing tools

Tool count: 16
Priority: medium
"""

import sys
import argparse
from pathlib import Path
from fastmcp import FastMCP

# Add shared directory to path
shared_dir = Path(__file__).parent.parent.parent.parent.parent / "shared"
sys.path.insert(0, str(shared_dir))

from executor import QGISExecutor

# Support both module and direct execution
try:
    from .tools import register_tools
except ImportError:
    from tools import register_tools


# Initialize FastMCP server
mcp = FastMCP("QGIS GDAL Vector")

# Initialize QGIS executor
executor = QGISExecutor()

# Register tools at module level
register_tools(mcp, executor)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="QGIS GDAL Vector MCP Server")
    parser.add_argument('--port', type=int, default=32832, help='Port number for SSE transport')
    parser.add_argument('--host', type=str, default='127.0.0.1', help='Host address for SSE transport')
    args = parser.parse_args()

    mcp.run(transport="sse", host=args.host, port=args.port)
