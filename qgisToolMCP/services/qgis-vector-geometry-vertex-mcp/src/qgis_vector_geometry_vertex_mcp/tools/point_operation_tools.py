"""
Point Operation Tools for QGIS Vector Geometry Vertex MCP
Implements 4 point generation and manipulation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_point_operation_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register point operation tools"""

    @mcp.tool()
    def centroids(
        input_layer: str,
        output: str,
        all_parts: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate centroids of geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output point layer
            all_parts: Create centroid for each part of multipart features (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:centroids
        """
        params = {
            'INPUT': input_layer,
            'ALL_PARTS': all_parts,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:centroids', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:centroids"
        }

    @mcp.tool()
    def point_on_surface(
        input_layer: str,
        output: str,
        all_parts: bool = False
    ) -> Dict[str, Any]:
        """
        Create point guaranteed to be on surface of geometry

        Args:
            input_layer: Path to input vector layer
            output: Path for output point layer
            all_parts: Create point for each part of multipart features (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:pointonsurface
        """
        params = {
            'INPUT': input_layer,
            'ALL_PARTS': all_parts,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:pointonsurface', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:pointonsurface"
        }

    @mcp.tool()
    def points_along_lines(
        input_layer: str,
        output: str,
        distance: float = 1.0,
        start_offset: float = 0.0,
        end_offset: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create points at regular intervals along line geometries

        Args:
            input_layer: Path to input line layer
            output: Path for output point layer
            distance: Distance between points (default: 1.0)
            start_offset: Offset from start of line (default: 0.0)
            end_offset: Offset from end of line (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:pointsalonglines
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'START_OFFSET': start_offset,
            'END_OFFSET': end_offset,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:pointsalonglines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:pointsalonglines"
        }

    @mcp.tool()
    def points_displacement(
        input_layer: str,
        output: str,
        proximity: float = 1.0,
        distance: float = 1.0,
        horizontal: bool = True
    ) -> Dict[str, Any]:
        """
        Displace overlapping points to make them visible

        Args:
            input_layer: Path to input point layer
            output: Path for output layer
            proximity: Distance threshold for considering points as overlapping (default: 1.0)
            distance: Displacement distance (default: 1.0)
            horizontal: Use horizontal distribution (vs circular) (default: True)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:pointsdisplacement
        """
        params = {
            'INPUT': input_layer,
            'PROXIMITY': proximity,
            'DISTANCE': distance,
            'HORIZONTAL': horizontal,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:pointsdisplacement', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:pointsdisplacement"
        }
