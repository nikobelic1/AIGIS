"""
Geometry Transform Tools for QGIS Vector Geometry Transform MCP
Implements 6 geometry transformation tools (translate, rotate, scale, etc.)
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_transform_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register geometry transformation tools"""

    @mcp.tool()
    def affine_transform(
        input_layer: str,
        output: str,
        delta_x: float = 0,
        delta_y: float = 0,
        delta_z: float = 0,
        delta_m: float = 0,
        scale_x: float = 1,
        scale_y: float = 1,
        scale_z: float = 1,
        scale_m: float = 1,
        rotation_z: float = 0
    ) -> Dict[str, Any]:
        """
        Apply affine transformation to geometries (scale, rotation, translation)

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            delta_x: Translation on X axis (default: 0)
            delta_y: Translation on Y axis (default: 0)
            delta_z: Translation on Z axis (default: 0)
            delta_m: Offset for M values (default: 0)
            scale_x: Scale factor on X axis (default: 1)
            scale_y: Scale factor on Y axis (default: 1)
            scale_z: Scale factor on Z axis (default: 1)
            scale_m: Scale factor for M values (default: 1)
            rotation_z: Rotation around Z axis in degrees counter-clockwise (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:affinetransform
        """
        params = {
            'INPUT': input_layer,
            'DELTA_X': delta_x,
            'DELTA_Y': delta_y,
            'DELTA_Z': delta_z,
            'DELTA_M': delta_m,
            'SCALE_X': scale_x,
            'SCALE_Y': scale_y,
            'SCALE_Z': scale_z,
            'SCALE_M': scale_m,
            'ROTATION_Z': rotation_z,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:affinetransform', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:affinetransform"
        }

    @mcp.tool()
    def rotate_features(
        input_layer: str,
        angle: float,
        output: str,
        anchor_point: str = None
    ) -> Dict[str, Any]:
        """
        Rotate features by specified angle around their centroid or a specified point

        Args:
            input_layer: Path to input vector layer
            angle: Rotation angle in degrees clockwise
            output: Path for output layer
            anchor_point: Anchor point for rotation (x,y format). If not specified, feature centroid is used

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:rotatefeatures
        """
        params = {
            'INPUT': input_layer,
            'ANGLE': angle,
            'OUTPUT': output
        }

        if anchor_point is not None:
            params['ANCHOR'] = anchor_point

        result = executor.run_algorithm('native:rotatefeatures', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:rotatefeatures"
        }

    @mcp.tool()
    def translate_geometry(
        input_layer: str,
        delta_x: float,
        delta_y: float,
        output: str,
        delta_z: float = 0,
        delta_m: float = 0
    ) -> Dict[str, Any]:
        """
        Translate (move) geometries by specified offsets

        Args:
            input_layer: Path to input vector layer
            delta_x: Offset distance on X axis
            delta_y: Offset distance on Y axis
            output: Path for output layer
            delta_z: Offset distance on Z axis (default: 0)
            delta_m: Offset for M values (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:translategeometry
        """
        params = {
            'INPUT': input_layer,
            'DELTA_X': delta_x,
            'DELTA_Y': delta_y,
            'DELTA_Z': delta_z,
            'DELTA_M': delta_m,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:translategeometry', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:translategeometry"
        }

    @mcp.tool()
    def swap_xy(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Swap X and Y coordinate values in geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:swapxy
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:swapxy', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:swapxy"
        }

    @mcp.tool()
    def project_point_cartesian(
        input_layer: str,
        bearing: float,
        distance: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Project point geometries by specified distance and bearing (azimuth)

        Args:
            input_layer: Path to input point layer
            bearing: Bearing angle in degrees clockwise from north
            distance: Distance to project in layer units
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:projectpointcartesian
        """
        params = {
            'INPUT': input_layer,
            'BEARING': bearing,
            'DISTANCE': distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:projectpointcartesian', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:projectpointcartesian"
        }

    @mcp.tool()
    def antimeridian_split(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Split geometries at the antimeridian (180 degrees longitude)

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:antimeridiansplit
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:antimeridiansplit', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:antimeridiansplit"
        }
