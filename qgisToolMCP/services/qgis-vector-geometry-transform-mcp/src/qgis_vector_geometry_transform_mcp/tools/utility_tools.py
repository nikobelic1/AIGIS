"""
Geometry Utility Tools for QGIS Vector Geometry Transform MCP
Implements 3 utility tools for geometry attributes, validation, and expression
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_utility_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register geometry utility tools"""

    @mcp.tool()
    def export_add_geometry_columns(
        input_layer: str,
        output: str,
        calc_method: int = 0
    ) -> Dict[str, Any]:
        """
        Add geometry attributes to layer (area, perimeter, length, coordinates)

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            calc_method: Calculation method - 0:Layer CRS, 1:Project CRS, 2:Ellipsoidal (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:exportaddgeometrycolumns
        """
        params = {
            'INPUT': input_layer,
            'CALC_METHOD': calc_method,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:exportaddgeometrycolumns', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:exportaddgeometrycolumns"
        }

    @mcp.tool()
    def check_validity(
        input_layer: str,
        valid_output: str,
        method: int = 2,
        ignore_ring_self_intersection: bool = False,
        invalid_output: str = None,
        error_output: str = None
    ) -> Dict[str, Any]:
        """
        Check geometry validity and output valid, invalid, and error features

        Args:
            input_layer: Path to input vector layer
            valid_output: Path for valid geometries output layer
            method: Validation method - 0:QGIS, 1:GEOS, 2:GEOS (allow self-touching) (default: 2)
            ignore_ring_self_intersection: Ignore self-intersecting rings (default: False)
            invalid_output: Optional path for invalid geometries output layer
            error_output: Optional path for error locations output layer

        Returns:
            Dictionary with output paths and status

        Algorithm ID: qgis:checkvalidity
        """
        params = {
            'INPUT_LAYER': input_layer,
            'METHOD': method,
            'IGNORE_RING_SELF_INTERSECTION': ignore_ring_self_intersection,
            'VALID_OUTPUT': valid_output
        }

        if invalid_output is not None:
            params['INVALID_OUTPUT'] = invalid_output
        if error_output is not None:
            params['ERROR_OUTPUT'] = error_output

        result = executor.run_algorithm('qgis:checkvalidity', params)
        return {
            "valid_output": result.get('VALID_OUTPUT'),
            "invalid_output": result.get('INVALID_OUTPUT'),
            "error_output": result.get('ERROR_OUTPUT'),
            "invalid_count": result.get('INVALID_COUNT', 0),
            "status": "success",
            "algorithm": "qgis:checkvalidity"
        }

    @mcp.tool()
    def geometry_by_expression(
        input_layer: str,
        expression: str,
        output: str,
        output_geometry: int = 0,
        with_m: bool = False,
        with_z: bool = False
    ) -> Dict[str, Any]:
        """
        Create or modify geometries using QGIS expressions

        Args:
            input_layer: Path to input vector layer
            expression: QGIS expression to generate/modify geometry
            output: Path for output layer
            output_geometry: Output geometry type - 0:Polygon, 1:Line, 2:Point (default: 0)
            with_m: Include M values (default: False)
            with_z: Include Z values (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:geometrybyexpression
        """
        params = {
            'INPUT': input_layer,
            'EXPRESSION': expression,
            'OUTPUT_GEOMETRY': output_geometry,
            'WITH_M': with_m,
            'WITH_Z': with_z,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:geometrybyexpression', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:geometrybyexpression"
        }
