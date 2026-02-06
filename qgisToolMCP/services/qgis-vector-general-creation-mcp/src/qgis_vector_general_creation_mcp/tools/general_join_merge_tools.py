"""
Layer Join and Merge Tools for QGIS Vector General MCP
Implements 7 join, merge, and combination tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_join_merge_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register join and merge tools"""

    @mcp.tool()
    def join_attributes_table(
        input_layer: str,
        input_field: str,
        join_layer: str,
        join_field: str,
        output: str,
        fields_to_add: List[str] = None,
        prefix: str = ""
    ) -> Dict[str, Any]:
        """
        Join attributes from table to vector layer by field value

        Args:
            input_layer: Path to input vector layer
            input_field: Field in input layer for join
            join_layer: Path to table/layer with attributes to join
            join_field: Field in join layer for join
            output: Path for output layer
            fields_to_add: List of fields to add from join layer (optional, all if not specified)
            prefix: Prefix for joined field names (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:joinattributestable
        """
        params = {
            'INPUT': input_layer,
            'FIELD': input_field,
            'INPUT_2': join_layer,
            'FIELD_2': join_field,
            'PREFIX': prefix,
            'OUTPUT': output
        }

        if fields_to_add is not None:
            params['FIELDS_TO_ADD'] = fields_to_add

        result = executor.run_algorithm('native:joinattributestable', params)
        return {
            "output": result.get('OUTPUT'),
            "joined_count": result.get('JOINED_COUNT', 0),
            "status": "success",
            "algorithm": "native:joinattributestable"
        }

    @mcp.tool()
    def join_attributes_by_location(
        input_layer: str,
        join_layer: str,
        output: str,
        predicate: List[int] = None,
        join_fields: List[str] = None,
        method: int = 0,
        prefix: str = ""
    ) -> Dict[str, Any]:
        """
        Join attributes by spatial location

        Args:
            input_layer: Path to input vector layer
            join_layer: Path to join vector layer
            output: Path for output layer
            predicate: List of spatial predicates - 0:intersects, 1:contains, 2:equals, 3:touches, 4:overlaps, 5:within, 6:crosses (default: [0])
            join_fields: List of fields to add from join layer (optional)
            method: Join method - 0:Create separate feature for each located feature, 1:Take attributes of first located feature only (default: 0)
            prefix: Prefix for joined field names (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:joinattributesbylocation
        """
        params = {
            'INPUT': input_layer,
            'JOIN': join_layer,
            'PREDICATE': predicate if predicate is not None else [0],
            'METHOD': method,
            'PREFIX': prefix,
            'OUTPUT': output
        }

        if join_fields is not None:
            params['JOIN_FIELDS'] = join_fields

        result = executor.run_algorithm('native:joinattributesbylocation', params)
        return {
            "output": result.get('OUTPUT'),
            "joined_count": result.get('JOINED_COUNT', 0),
            "status": "success",
            "algorithm": "native:joinattributesbylocation"
        }

    @mcp.tool()
    def join_by_location_summary(
        input_layer: str,
        join_layer: str,
        output: str,
        predicate: List[int] = None,
        summaries: List[int] = None,
        discard_nonmatching: bool = False
    ) -> Dict[str, Any]:
        """
        Join attributes by location with summary statistics

        Args:
            input_layer: Path to input vector layer
            join_layer: Path to join vector layer
            output: Path for output layer
            predicate: List of spatial predicates (default: [0] intersects)
            summaries: List of statistics to calculate - 0:count, 1:unique, 2:min, 3:max, 4:range, 5:sum, 6:mean, 7:median, 8:stddev, 9:minority, 10:majority, 11:q1, 12:q3, 13:iqr (optional)
            discard_nonmatching: Discard records with no location match (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:joinbylocationsummary
        """
        params = {
            'INPUT': input_layer,
            'JOIN': join_layer,
            'PREDICATE': predicate if predicate is not None else [0],
            'DISCARD_NONMATCHING': discard_nonmatching,
            'OUTPUT': output
        }

        if summaries is not None:
            params['SUMMARIES'] = summaries

        result = executor.run_algorithm('qgis:joinbylocationsummary', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:joinbylocationsummary"
        }

    @mcp.tool()
    def join_by_nearest(
        input_layer: str,
        input_layer_2: str,
        output: str,
        neighbors: int = 1,
        max_distance: float = None,
        prefix: str = "",
        discard_nonmatching: bool = False
    ) -> Dict[str, Any]:
        """
        Join attributes from nearest features

        Args:
            input_layer: Path to input vector layer
            input_layer_2: Path to join vector layer
            output: Path for output layer
            neighbors: Maximum number of nearest neighbors (default: 1)
            max_distance: Maximum search distance (optional)
            prefix: Prefix for joined field names (default: "")
            discard_nonmatching: Discard records with no match (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:joinbynearest
        """
        params = {
            'INPUT': input_layer,
            'INPUT_2': input_layer_2,
            'NEIGHBORS': neighbors,
            'PREFIX': prefix,
            'DISCARD_NONMATCHING': discard_nonmatching,
            'OUTPUT': output
        }

        if max_distance is not None:
            params['MAX_DISTANCE'] = max_distance

        result = executor.run_algorithm('native:joinbynearest', params)
        return {
            "output": result.get('OUTPUT'),
            "joined_count": result.get('JOINED_COUNT', 0),
            "status": "success",
            "algorithm": "native:joinbynearest"
        }

    @mcp.tool()
    def merge_vector_layers(
        layers: List[str],
        output: str,
        crs: str = None
    ) -> Dict[str, Any]:
        """
        Merge multiple vector layers into single layer

        Args:
            layers: List of paths to input vector layers
            output: Path for output merged layer
            crs: Target CRS for output (optional, uses first layer CRS if not specified)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:mergevectorlayers
        """
        params = {
            'LAYERS': layers,
            'OUTPUT': output
        }

        if crs is not None:
            params['CRS'] = crs

        result = executor.run_algorithm('native:mergevectorlayers', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:mergevectorlayers"
        }

    @mcp.tool()
    def flatten_relationships(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Flatten relationship for one-to-many joins

        Args:
            input_layer: Path to input vector layer with relationships
            output: Path for output flattened layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:flattenrelationships
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:flattenrelationships', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:flattenrelationships"
        }

    @mcp.tool()
    def import_photos(
        folder: str,
        output: str,
        recursive: bool = False
    ) -> Dict[str, Any]:
        """
        Create point layer from geotagged photos

        Args:
            folder: Path to folder containing photos
            output: Path for output point layer
            recursive: Scan subfolders recursively (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:importphotos
        """
        params = {
            'FOLDER': folder,
            'RECURSIVE': recursive,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:importphotos', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:importphotos"
        }
