"""
Geometry Simplification and Densification Tools for QGIS Vector Geometry Transform MCP
Implements 6 geometry simplification, smoothing, and densification tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_simplify_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register geometry simplification and densification tools"""

    @mcp.tool()
    def simplify_geometries(
        input_layer: str,
        tolerance: float,
        output: str,
        method: int = 0
    ) -> Dict[str, Any]:
        """
        Simplify geometries using Douglas-Peucker or Visvalingam algorithm

        Args:
            input_layer: Path to input vector layer
            tolerance: Simplification tolerance (distance units)
            output: Path for output layer
            method: Simplification method - 0:Douglas-Peucker, 1:Visvalingam (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:simplifygeometries
        """
        params = {
            'INPUT': input_layer,
            'TOLERANCE': tolerance,
            'METHOD': method,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:simplifygeometries', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:simplifygeometries"
        }

    @mcp.tool()
    def smooth_geometry(
        input_layer: str,
        iterations: int,
        output: str,
        offset: float = 0.25,
        max_angle: float = 180.0
    ) -> Dict[str, Any]:
        """
        Smooth geometries using Chaikin's algorithm

        Args:
            input_layer: Path to input line or polygon layer
            iterations: Number of smoothing iterations
            output: Path for output layer
            offset: Offset value (0-0.5, default: 0.25)
            max_angle: Maximum angle to smooth (default: 180.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:smoothgeometry
        """
        params = {
            'INPUT': input_layer,
            'ITERATIONS': iterations,
            'OFFSET': offset,
            'MAX_ANGLE': max_angle,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:smoothgeometry', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:smoothgeometry"
        }

    @mcp.tool()
    def densify_geometries(
        input_layer: str,
        vertices: int,
        output: str
    ) -> Dict[str, Any]:
        """
        Densify geometries by adding vertices to line segments

        Args:
            input_layer: Path to input line or polygon layer
            vertices: Number of vertices to add to each segment
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:densifygeometries
        """
        params = {
            'INPUT': input_layer,
            'VERTICES': vertices,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:densifygeometries', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:densifygeometries"
        }

    @mcp.tool()
    def densify_geometries_given_an_interval(
        input_layer: str,
        interval: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Densify geometries by adding vertices at regular intervals

        Args:
            input_layer: Path to input line or polygon layer
            interval: Maximum distance between consecutive vertices
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:densifygeometriesgivenaninterval
        """
        params = {
            'INPUT': input_layer,
            'INTERVAL': interval,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:densifygeometriesgivenaninterval', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:densifygeometriesgivenaninterval"
        }

    @mcp.tool()
    def fix_geometries(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Fix invalid geometries using GEOS makeValid() operation

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fixgeometries
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fixgeometries', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fixgeometries"
        }

    @mcp.tool()
    def orthogonalize(
        input_layer: str,
        output: str,
        angle_tolerance: float = 15.0,
        max_iterations: int = 1000
    ) -> Dict[str, Any]:
        """
        Orthogonalize geometries by squaring angles between edges

        Args:
            input_layer: Path to input line or polygon layer
            output: Path for output layer
            angle_tolerance: Maximum angle deviation from right angle (default: 15.0)
            max_iterations: Maximum number of iterations (default: 1000)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:orthogonalize
        """
        params = {
            'INPUT': input_layer,
            'ANGLE_TOLERANCE': angle_tolerance,
            'MAX_ITERATIONS': max_iterations,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:orthogonalize', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:orthogonalize"
        }
