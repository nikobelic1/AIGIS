"""
Geometry Utility Tools for QGIS Vector Geometry Vertex MCP
Implements 2 geometry utility tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_geometry_utility_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register geometry utility tools"""

    @mcp.tool()
    def force_right_hand_rule(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Force polygon geometries to follow right-hand rule orientation

        Args:
            input_layer: Path to input polygon layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:forcerhr
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:forcerhr', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:forcerhr"
        }

    @mcp.tool()
    def remove_null_geometries(
        input_layer: str,
        output: str,
        remove_empty: bool = True
    ) -> Dict[str, Any]:
        """
        Remove features with null or empty geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            remove_empty: Also remove empty geometries (default: True)

        Returns:
            Dictionary with output path and removed count

        Algorithm ID: native:removenullgeometries
        """
        params = {
            'INPUT': input_layer,
            'REMOVE_EMPTY': remove_empty,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:removenullgeometries', params)
        return {
            "output": result.get('OUTPUT'),
            "null_feature_count": result.get('NULL_FEATURE_COUNT', 0),
            "status": "success",
            "algorithm": "native:removenullgeometries"
        }
