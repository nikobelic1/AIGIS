"""
Distance and Proximity Analysis Tools for QGIS Vector Analysis MCP
Implements 5 distance and nearest neighbor tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_distance_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register distance and proximity analysis tools"""

    @mcp.tool()
    def distance_matrix(
        input_layer: str,
        target_layer: str,
        output: str,
        matrix_type: int = 0,
        nearest_points: int = 0
    ) -> Dict[str, Any]:
        """
        Calculate distance matrix between features

        Args:
            input_layer: Path to input point layer
            target_layer: Path to target point layer
            output: Path for output CSV file
            matrix_type: Matrix type - 0:Linear, 1:Standard, 2:Summary (default: 0)
            nearest_points: Number of nearest points (0 for all, default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:distancematrix
        """
        params = {
            'INPUT': input_layer,
            'INPUT_FIELD': 'id',
            'TARGET': target_layer,
            'TARGET_FIELD': 'id',
            'MATRIX_TYPE': matrix_type,
            'NEAREST_POINTS': nearest_points,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:distancematrix', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:distancematrix"
        }

    @mcp.tool()
    def hub_lines(
        input_layer: str,
        hub_layer: str,
        output: str,
        hub_field: str = None
    ) -> Dict[str, Any]:
        """
        Create hub and spoke diagram by connecting points to their nearest hub

        Args:
            input_layer: Path to input point layer (spokes)
            hub_layer: Path to hub point layer
            output: Path for output line layer
            hub_field: Field in hub layer to match features (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:hublines
        """
        params = {
            'HUBS': hub_layer,
            'SPOKES': input_layer,
            'OUTPUT': output
        }

        if hub_field is not None:
            params['HUB_FIELD'] = hub_field

        result = executor.run_algorithm('native:hublines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:hublines"
        }

    @mcp.tool()
    def distance_to_nearest_hub_line(
        input_layer: str,
        hub_layer: str,
        hub_field: str,
        output: str,
        unit: int = 0
    ) -> Dict[str, Any]:
        """
        Create lines from points to their nearest hub point

        Args:
            input_layer: Path to input point layer
            hub_layer: Path to hub point layer
            hub_field: Field in hub layer containing hub names
            output: Path for output line layer
            unit: Distance unit - 0:Meters, 1:Feet, 2:Miles, 3:Kilometers (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:distancetonearesthublinetohub
        """
        params = {
            'INPUT': input_layer,
            'HUBS': hub_layer,
            'FIELD': hub_field,
            'UNIT': unit,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:distancetonearesthublinetohub', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:distancetonearesthublinetohub"
        }

    @mcp.tool()
    def distance_to_nearest_hub_points(
        input_layer: str,
        hub_layer: str,
        hub_field: str,
        output: str,
        unit: int = 0
    ) -> Dict[str, Any]:
        """
        Add distance attributes to points for their nearest hub

        Args:
            input_layer: Path to input point layer
            hub_layer: Path to hub point layer
            hub_field: Field in hub layer containing hub names
            output: Path for output point layer
            unit: Distance unit - 0:Meters, 1:Feet, 2:Miles, 3:Kilometers (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:distancetonearesthubpoints
        """
        params = {
            'INPUT': input_layer,
            'HUBS': hub_layer,
            'FIELD': hub_field,
            'UNIT': unit,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:distancetonearesthubpoints', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:distancetonearesthubpoints"
        }

    @mcp.tool()
    def nearest_neighbour_analysis(
        input_layer: str
    ) -> Dict[str, Any]:
        """
        Perform nearest neighbor analysis for point patterns

        Args:
            input_layer: Path to input point layer

        Returns:
            Dictionary with analysis results (observed mean distance, expected mean distance, nearest neighbour index, etc.)

        Algorithm ID: native:nearestneighbouranalysis
        """
        params = {
            'INPUT': input_layer
        }

        result = executor.run_algorithm('native:nearestneighbouranalysis', params)
        return {
            "observed_md": result.get('OBSERVED_MD'),
            "expected_md": result.get('EXPECTED_MD'),
            "nn_index": result.get('NN_INDEX'),
            "point_count": result.get('POINT_COUNT'),
            "z_score": result.get('Z_SCORE'),
            "status": "success",
            "algorithm": "native:nearestneighbouranalysis"
        }
