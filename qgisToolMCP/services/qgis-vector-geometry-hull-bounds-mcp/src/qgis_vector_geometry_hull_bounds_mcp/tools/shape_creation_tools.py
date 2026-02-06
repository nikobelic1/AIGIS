"""
Shape Creation Tools for QGIS Vector Geometry Hull & Bounds MCP
Implements 5 shape generation and point manipulation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_shape_creation_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register shape creation tools"""

    @mcp.tool()
    def rectangles_ovals_diamonds(
        input_layer: str,
        output: str,
        shape: int = 0,
        width: float = 1.0,
        height: float = 1.0,
        rotation: float = 0.0,
        segments: int = 36
    ) -> Dict[str, Any]:
        """
        Create rectangles, ovals, or diamonds from point features

        Args:
            input_layer: Path to input point layer
            output: Path for output polygon layer
            shape: Shape type - 0:Rectangle, 1:Diamond, 2:Oval (default: 0)
            width: Width of shape (default: 1.0)
            height: Height of shape (default: 1.0)
            rotation: Rotation angle in degrees (default: 0.0)
            segments: Number of segments for oval (default: 36)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:rectanglesovalsdiamonds
        """
        params = {
            'INPUT': input_layer,
            'SHAPE': shape,
            'WIDTH': width,
            'HEIGHT': height,
            'ROTATION': rotation,
            'SEGMENTS': segments,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:rectanglesovalsdiamonds', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:rectanglesovalsdiamonds"
        }

    @mcp.tool()
    def transect(
        input_layer: str,
        output: str,
        length: float = 5.0,
        angle: float = 90.0,
        side: int = 0
    ) -> Dict[str, Any]:
        """
        Create transect lines at regular intervals along line features

        Args:
            input_layer: Path to input line layer
            output: Path for output line layer
            length: Length of transect lines (default: 5.0)
            angle: Angle of transects in degrees (default: 90.0)
            side: Side of line - 0:Left, 1:Right, 2:Both (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:transect
        """
        params = {
            'INPUT': input_layer,
            'LENGTH': length,
            'ANGLE': angle,
            'SIDE': side,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:transect', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:transect"
        }

    @mcp.tool()
    def point_to_layer(
        point: str,
        crs: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Create point layer from coordinate string

        Args:
            point: Point coordinates in format "x,y"
            crs: CRS authority ID (e.g., "EPSG:4326")
            output: Path for output point layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:pointtolayer
        """
        params = {
            'INPUT': point,
            'CRS': crs,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:pointtolayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:pointtolayer"
        }

    @mcp.tool()
    def pole_of_inaccessibility(
        input_layer: str,
        output: str,
        tolerance: float = 1.0
    ) -> Dict[str, Any]:
        """
        Calculate pole of inaccessibility (most distant point from boundary)

        Args:
            input_layer: Path to input polygon layer
            output: Path for output point layer
            tolerance: Distance tolerance for calculation (default: 1.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:poleofinaccessibility
        """
        params = {
            'INPUT': input_layer,
            'TOLERANCE': tolerance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:poleofinaccessibility', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:poleofinaccessibility"
        }

    @mcp.tool()
    def interpolate_point_on_line(
        input_layer: str,
        output: str,
        distance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create point at specified distance along line geometries

        Args:
            input_layer: Path to input line layer
            output: Path for output point layer
            distance: Distance along line (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:interpolatepoint
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:interpolatepoint', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:interpolatepoint"
        }
