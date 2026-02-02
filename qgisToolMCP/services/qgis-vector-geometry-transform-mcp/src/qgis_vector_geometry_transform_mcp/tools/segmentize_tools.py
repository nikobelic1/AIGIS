"""
Geometry Segmentization Tools for QGIS Vector Geometry Transform MCP
Implements 2 geometry segmentization tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_segmentize_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register geometry segmentization tools"""

    @mcp.tool()
    def segmentize_by_max_angle(
        input_layer: str,
        angle: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Segmentize curved geometries by maximum angle between vertices

        Args:
            input_layer: Path to input vector layer with curves
            angle: Maximum angle between consecutive vertices in degrees
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:segmentizebymaxangle
        """
        params = {
            'INPUT': input_layer,
            'ANGLE': angle,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:segmentizebymaxangle', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:segmentizebymaxangle"
        }

    @mcp.tool()
    def segmentize_by_max_distance(
        input_layer: str,
        distance: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Segmentize curved geometries by maximum distance between vertices

        Args:
            input_layer: Path to input vector layer with curves
            distance: Maximum distance between consecutive vertices in layer units
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:segmentizebymaxdistance
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:segmentizebymaxdistance', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:segmentizebymaxdistance"
        }
