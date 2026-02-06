"""
Layer Management Tools for QGIS Vector General MCP
Implements 12 layer management tools (split, reproject, duplicate removal, etc.)
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_layer_management_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register layer management tools"""

    @mcp.tool()
    def split_vector_layer(
        input_layer: str,
        field: str,
        output_dir: str,
        file_type: int = 0
    ) -> Dict[str, Any]:
        """
        Split vector layer into multiple layers by unique field values

        Args:
            input_layer: Path to input vector layer
            field: Field to split by
            output_dir: Directory for output layers
            file_type: Output format - 0:gpkg, 1:shp, 2:geojson (default: 0)

        Returns:
            Dictionary with output directory and status

        Algorithm ID: native:splitvectorlayer
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'FILE_TYPE': file_type,
            'OUTPUT': output_dir
        }

        result = executor.run_algorithm('native:splitvectorlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "output_layers": result.get('OUTPUT_LAYERS', []),
            "status": "success",
            "algorithm": "native:splitvectorlayer"
        }

    @mcp.tool()
    def split_features_by_character(
        input_layer: str,
        field: str,
        char: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Split features by character in field (creates multiple features)

        Args:
            input_layer: Path to input vector layer
            field: Field containing values to split
            char: Character to split by
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:splitfeaturesbycharacter
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'CHAR': char,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:splitfeaturesbycharacter', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:splitfeaturesbycharacter"
        }

    @mcp.tool()
    def reproject_layer(
        input_layer: str,
        target_crs: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Reproject layer to different CRS

        Args:
            input_layer: Path to input vector layer
            target_crs: Target CRS (e.g., "EPSG:4326")
            output: Path for output reprojected layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:reprojectlayer
        """
        params = {
            'INPUT': input_layer,
            'TARGET_CRS': target_crs,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:reprojectlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:reprojectlayer"
        }

    @mcp.tool()
    def delete_duplicate_geometries(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Remove features with duplicate geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer without duplicates

        Returns:
            Dictionary with output path, duplicate count, and status

        Algorithm ID: native:deleteduplicategeometries
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:deleteduplicategeometries', params)
        return {
            "output": result.get('OUTPUT'),
            "duplicate_count": result.get('DUPLICATE_COUNT', 0),
            "retained_count": result.get('RETAINED_COUNT', 0),
            "status": "success",
            "algorithm": "native:deleteduplicategeometries"
        }

    @mcp.tool()
    def remove_duplicates_by_attribute(
        input_layer: str,
        fields: List[str],
        output: str
    ) -> Dict[str, Any]:
        """
        Remove features with duplicate attribute values

        Args:
            input_layer: Path to input vector layer
            fields: List of fields to check for duplicates
            output: Path for output layer without duplicates

        Returns:
            Dictionary with output path, duplicate count, and status

        Algorithm ID: native:removeduplicatesbyattribute
        """
        params = {
            'INPUT': input_layer,
            'FIELDS': fields,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:removeduplicatesbyattribute', params)
        return {
            "output": result.get('OUTPUT'),
            "duplicate_count": result.get('DUPLICATE_COUNT', 0),
            "retained_count": result.get('RETAINED_COUNT', 0),
            "status": "success",
            "algorithm": "native:removeduplicatesbyattribute"
        }

    @mcp.tool()
    def drop_geometries(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Drop geometries from layer (create table from layer)

        Args:
            input_layer: Path to input vector layer
            output: Path for output table (no geometry)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:dropgeometries
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:dropgeometries', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:dropgeometries"
        }

    @mcp.tool()
    def order_by_expression(
        input_layer: str,
        expression: str,
        output: str,
        ascending: bool = True
    ) -> Dict[str, Any]:
        """
        Sort features by expression or field

        Args:
            input_layer: Path to input vector layer
            expression: Expression or field name to sort by
            output: Path for output sorted layer
            ascending: Sort in ascending order (default: True)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:orderbyexpression
        """
        params = {
            'INPUT': input_layer,
            'EXPRESSION': expression,
            'ASCENDING': ascending,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:orderbyexpression', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:orderbyexpression"
        }

    @mcp.tool()
    def save_selected_features(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Save only selected features to new layer

        Args:
            input_layer: Path to input vector layer (with selection)
            output: Path for output layer with selected features

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:saveselectedfeatures
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:saveselectedfeatures', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:saveselectedfeatures"
        }

    @mcp.tool()
    def save_features(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Save vector layer to file

        Args:
            input_layer: Path to input vector layer
            output: Path for output saved layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:savefeatures
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:savefeatures', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:savefeatures"
        }

    @mcp.tool()
    def detect_vector_changes(
        original_layer: str,
        revised_layer: str,
        output_added: str,
        output_deleted: str,
        compare_attributes: List[str] = None,
        match_type: int = 0
    ) -> Dict[str, Any]:
        """
        Detect changes between two vector layers

        Args:
            original_layer: Path to original vector layer
            revised_layer: Path to revised vector layer
            output_added: Path for layer with added features
            output_deleted: Path for layer with deleted features
            compare_attributes: List of attribute fields to compare (optional)
            match_type: Geometry match type - 0:Exact, 1:Topological (default: 0)

        Returns:
            Dictionary with output paths and counts

        Algorithm ID: native:detectvectorchanges
        """
        params = {
            'ORIGINAL': original_layer,
            'REVISED': revised_layer,
            'MATCH_TYPE': match_type,
            'ADDED': output_added,
            'DELETED': output_deleted
        }

        if compare_attributes is not None:
            params['COMPARE_ATTRIBUTES'] = compare_attributes

        result = executor.run_algorithm('native:detectvectorchanges', params)
        return {
            "output_added": result.get('ADDED'),
            "output_deleted": result.get('DELETED'),
            "unchanged_count": result.get('UNCHANGED_COUNT', 0),
            "added_count": result.get('ADDED_COUNT', 0),
            "deleted_count": result.get('DELETED_COUNT', 0),
            "status": "success",
            "algorithm": "native:detectvectorchanges"
        }

    @mcp.tool()
    def truncate_table(
        input_layer: str
    ) -> Dict[str, Any]:
        """
        Truncate table (delete all features but keep structure)

        Args:
            input_layer: Path to input vector layer

        Returns:
            Dictionary with status

        Algorithm ID: native:truncatetable
        """
        params = {
            'INPUT': input_layer
        }

        result = executor.run_algorithm('native:truncatetable', params)
        return {
            "status": "success",
            "algorithm": "native:truncatetable"
        }

    @mcp.tool()
    def execute_sql(
        input_datasources: List[str],
        sql: str,
        output: str,
        uid_field: str = "",
        geometry_field: str = ""
    ) -> Dict[str, Any]:
        """
        Execute SQL query on vector layers

        Args:
            input_datasources: List of paths to input layers
            sql: SQL query string
            output: Path for output layer
            uid_field: Unique ID field name (default: "")
            geometry_field: Geometry field name (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:executesql
        """
        params = {
            'INPUT_DATASOURCES': input_datasources,
            'INPUT_QUERY': sql,
            'INPUT_UID_FIELD': uid_field,
            'INPUT_GEOMETRY_FIELD': geometry_field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:executesql', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:executesql"
        }
