"""
Statistical and Count Analysis Tools for QGIS Vector Analysis MCP
Implements 7 statistical, count, and aggregation tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_stats_count_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register statistical and count analysis tools"""

    @mcp.tool()
    def count_points_in_polygon(
        polygons: str,
        points: str,
        output: str,
        field: str = "NUMPOINTS",
        weight_field: str = None
    ) -> Dict[str, Any]:
        """
        Count number of points inside each polygon

        Args:
            polygons: Path to input polygon layer
            points: Path to input point layer
            output: Path for output polygon layer with counts
            field: Name of field to store counts (default: "NUMPOINTS")
            weight_field: Optional field from points layer to sum instead of counting (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:countpointsinpolygon
        """
        params = {
            'POLYGONS': polygons,
            'POINTS': points,
            'FIELD': field,
            'OUTPUT': output
        }

        if weight_field is not None:
            params['WEIGHT'] = weight_field

        result = executor.run_algorithm('native:countpointsinpolygon', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:countpointsinpolygon"
        }

    @mcp.tool()
    def sum_line_lengths(
        polygons: str,
        lines: str,
        output: str,
        len_field: str = "LENGTH",
        count_field: str = "COUNT"
    ) -> Dict[str, Any]:
        """
        Calculate sum of line lengths within each polygon

        Args:
            polygons: Path to input polygon layer
            lines: Path to input line layer
            output: Path for output polygon layer
            len_field: Name of field for sum of line lengths (default: "LENGTH")
            count_field: Name of field for count of lines (default: "COUNT")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:sumlinelengths
        """
        params = {
            'POLYGONS': polygons,
            'LINES': lines,
            'LEN_FIELD': len_field,
            'COUNT_FIELD': count_field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:sumlinelengths', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:sumlinelengths"
        }

    @mcp.tool()
    def basic_statistics_for_fields(
        input_layer: str,
        field_name: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Calculate basic statistics (min, max, mean, etc.) for numeric field

        Args:
            input_layer: Path to input vector layer
            field_name: Name of numeric field to analyze
            output: Path for output HTML file with statistics

        Returns:
            Dictionary with statistics and output path

        Algorithm ID: qgis:basicstatisticsforfields
        """
        params = {
            'INPUT_LAYER': input_layer,
            'FIELD_NAME': field_name,
            'OUTPUT_HTML_FILE': output
        }

        result = executor.run_algorithm('qgis:basicstatisticsforfields', params)
        return {
            "output": result.get('OUTPUT_HTML_FILE'),
            "count": result.get('COUNT'),
            "min": result.get('MIN'),
            "max": result.get('MAX'),
            "mean": result.get('MEAN'),
            "median": result.get('MEDIAN'),
            "std_dev": result.get('STD_DEV'),
            "cv": result.get('CV'),
            "sum": result.get('SUM'),
            "status": "success",
            "algorithm": "qgis:basicstatisticsforfields"
        }

    @mcp.tool()
    def statistics_by_categories(
        input_layer: str,
        values_field: str,
        output: str,
        categories_fields: List[str] = None
    ) -> Dict[str, Any]:
        """
        Calculate statistics on numeric field grouped by categories

        Args:
            input_layer: Path to input vector layer
            values_field: Numeric field to calculate statistics on
            output: Path for output CSV file
            categories_fields: List of fields to group by (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:statisticsbycategories
        """
        params = {
            'INPUT': input_layer,
            'VALUES_FIELD_NAME': values_field,
            'OUTPUT': output
        }

        if categories_fields is not None and len(categories_fields) > 0:
            params['CATEGORIES_FIELD_NAME'] = categories_fields

        result = executor.run_algorithm('qgis:statisticsbycategories', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:statisticsbycategories"
        }

    @mcp.tool()
    def list_unique_values(
        input_layer: str,
        field_name: str,
        output: str
    ) -> Dict[str, Any]:
        """
        List all unique values in a field

        Args:
            input_layer: Path to input vector layer
            field_name: Field to extract unique values from
            output: Path for output HTML file

        Returns:
            Dictionary with unique values and output path

        Algorithm ID: qgis:listuniquevalues
        """
        params = {
            'INPUT_LAYER': input_layer,
            'FIELD_NAME': field_name,
            'OUTPUT_HTML_FILE': output
        }

        result = executor.run_algorithm('qgis:listuniquevalues', params)
        return {
            "output": result.get('OUTPUT_HTML_FILE'),
            "unique_values": result.get('UNIQUE_VALUES'),
            "total_values": result.get('TOTAL_VALUES'),
            "status": "success",
            "algorithm": "qgis:listuniquevalues"
        }

    @mcp.tool()
    def mean_coordinates(
        input_layer: str,
        output: str,
        weight_field: str = None,
        uid_field: str = None
    ) -> Dict[str, Any]:
        """
        Calculate mean center (centroid) of features

        Args:
            input_layer: Path to input vector layer
            output: Path for output point layer
            weight_field: Optional field to use as weights (optional)
            uid_field: Optional unique ID field for grouping (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:meancoordinates
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        if weight_field is not None:
            params['WEIGHT'] = weight_field
        if uid_field is not None:
            params['UID'] = uid_field

        result = executor.run_algorithm('native:meancoordinates', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:meancoordinates"
        }

    @mcp.tool()
    def climb_along_line(
        input_layer: str,
        dem_layer: str,
        output: str,
        band: int = 1
    ) -> Dict[str, Any]:
        """
        Calculate total climb and descent along line geometries using DEM

        Args:
            input_layer: Path to input line layer
            dem_layer: Path to DEM raster layer
            output: Path for output line layer with elevation attributes
            band: DEM band to use (default: 1)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:climbalongline
        """
        params = {
            'INPUT': input_layer,
            'DEM': dem_layer,
            'BAND': band,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:climbalongline', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:climbalongline"
        }
