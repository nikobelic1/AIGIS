"""
Geometry Conversion Tools for QGIS Vector Geometry Transform MCP
Implements 8 geometry type conversion and boundary tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_conversion_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register geometry conversion tools"""

    @mcp.tool()
    def convert_geometry_type(
        input_layer: str,
        type: int,
        output: str
    ) -> Dict[str, Any]:
        """
        Convert geometries to a different type

        Args:
            input_layer: Path to input vector layer
            type: Target geometry type - 0:Centroids, 1:Nodes, 2:Linestrings, 3:Multilinestrings, 4:Polygons
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:convertgeometrytype
        """
        params = {
            'INPUT': input_layer,
            'TYPE': type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:convertgeometrytype', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:convertgeometrytype"
        }

    @mcp.tool()
    def convert_to_curves(
        input_layer: str,
        output: str,
        distance: float = 0.000001,
        angle: float = 0.000001
    ) -> Dict[str, Any]:
        """
        Convert geometries to curved geometry types (compound curve, curve polygon)

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            distance: Maximum distance between original geometry and curve (default: 0.000001)
            angle: Maximum angle between original geometry and curve (default: 0.000001)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:converttocurves
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'ANGLE': angle,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:converttocurves', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:converttocurves"
        }

    @mcp.tool()
    def multipart_to_singleparts(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Split multipart features into singlepart features

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:multiparttosingleparts
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:multiparttosingleparts', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:multiparttosingleparts"
        }

    @mcp.tool()
    def promote_to_multi(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Convert singlepart features to multipart features

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:promotetomulti
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:promotetomulti', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:promotetomulti"
        }

    @mcp.tool()
    def lines_to_polygons(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Convert lines to polygons

        Args:
            input_layer: Path to input line layer
            output: Path for output polygon layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:linestopolygons
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:linestopolygons', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:linestopolygons"
        }

    @mcp.tool()
    def polygons_to_lines(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Convert polygons to lines

        Args:
            input_layer: Path to input polygon layer
            output: Path for output line layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:polygonstolines
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:polygonstolines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:polygonstolines"
        }

    @mcp.tool()
    def boundary(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Returns the closure of the combinatorial boundary of geometries (topological boundary)

        Args:
            input_layer: Path to input line or polygon layer
            output: Path for output layer (points for lines, lines for polygons)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:boundary
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:boundary', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:boundary"
        }

    @mcp.tool()
    def explode_lines(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Split multipart lines into singlepart lines and line segments

        Args:
            input_layer: Path to input line layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:explodelines
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:explodelines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:explodelines"
        }
