"""
Vector Table Tools for QGIS Vector Table & Selection MCP
Implements 13 attribute table manipulation tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_table_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register attribute table manipulation tools"""

    @mcp.tool()
    def add_field_to_attributes_table(
        input_layer: str,
        field_name: str,
        field_type: int,
        output: str,
        field_length: int = 10,
        field_precision: int = 3
    ) -> Dict[str, Any]:
        """
        Add new field to attributes table

        Args:
            input_layer: Path to input vector layer
            field_name: Name of new field
            field_type: Field type - 0:Integer, 1:Float, 2:String, 3:Date
            output: Path for output layer
            field_length: Field length (default: 10)
            field_precision: Field precision for numeric types (default: 3)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:addfieldtoattributestable
        """
        params = {
            'INPUT': input_layer,
            'FIELD_NAME': field_name,
            'FIELD_TYPE': field_type,
            'FIELD_LENGTH': field_length,
            'FIELD_PRECISION': field_precision,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:addfieldtoattributestable', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:addfieldtoattributestable"
        }

    @mcp.tool()
    def add_autoincremental_field(
        input_layer: str,
        field_name: str,
        output: str,
        start: int = 0,
        group_fields: List[str] = None
    ) -> Dict[str, Any]:
        """
        Add auto-incremental field to table

        Args:
            input_layer: Path to input vector layer
            field_name: Name of new field
            output: Path for output layer
            start: Start value (default: 0)
            group_fields: Fields to group by for separate sequences (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:addautoincrementalfield
        """
        params = {
            'INPUT': input_layer,
            'FIELD_NAME': field_name,
            'START': start,
            'OUTPUT': output
        }

        if group_fields is not None:
            params['GROUP_FIELDS'] = group_fields

        result = executor.run_algorithm('native:addautoincrementalfield', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:addautoincrementalfield"
        }

    @mcp.tool()
    def add_unique_value_index_field(
        input_layer: str,
        field: str,
        field_name: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Add unique index field based on unique values in another field

        Args:
            input_layer: Path to input vector layer
            field: Field containing values to index
            field_name: Name of new index field
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:adduniquevalueindexfield
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'FIELD_NAME': field_name,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:adduniquevalueindexfield', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:adduniquevalueindexfield"
        }

    @mcp.tool()
    def add_xy_fields_to_layer(
        input_layer: str,
        output: str,
        crs: str = None,
        prefix: str = ""
    ) -> Dict[str, Any]:
        """
        Add X and Y coordinate fields to point layer

        Args:
            input_layer: Path to input point layer
            output: Path for output layer
            crs: CRS for coordinates (optional, uses layer CRS if not specified)
            prefix: Prefix for field names (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:addxyfieldstolayer
        """
        params = {
            'INPUT': input_layer,
            'PREFIX': prefix,
            'OUTPUT': output
        }

        if crs is not None:
            params['CRS'] = crs

        result = executor.run_algorithm('native:addxyfieldstolayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:addxyfieldstolayer"
        }

    @mcp.tool()
    def field_calculator(
        input_layer: str,
        field_name: str,
        field_type: int,
        formula: str,
        output: str,
        field_length: int = 10,
        field_precision: int = 3
    ) -> Dict[str, Any]:
        """
        Calculate new field using QGIS expression

        Args:
            input_layer: Path to input vector layer
            field_name: Name of field (new or existing)
            field_type: Field type - 0:Float, 1:Integer, 2:String, 3:Date
            formula: QGIS expression for calculation
            output: Path for output layer
            field_length: Field length for string fields (default: 10)
            field_precision: Precision for numeric fields (default: 3)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fieldcalculator
        """
        params = {
            'INPUT': input_layer,
            'FIELD_NAME': field_name,
            'FIELD_TYPE': field_type,
            'FIELD_LENGTH': field_length,
            'FIELD_PRECISION': field_precision,
            'FORMULA': formula,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fieldcalculator', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fieldcalculator"
        }

    @mcp.tool()
    def advanced_python_field_calculator(
        input_layer: str,
        field_name: str,
        field_type: int,
        python_code: str,
        output: str,
        field_length: int = 10,
        field_precision: int = 3
    ) -> Dict[str, Any]:
        """
        Calculate field using Python code

        Args:
            input_layer: Path to input vector layer
            field_name: Name of new field
            field_type: Field type - 0:Float, 1:Integer, 2:String
            python_code: Python code for calculation
            output: Path for output layer
            field_length: Field length (default: 10)
            field_precision: Field precision (default: 3)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:advancedpythonfieldcalculator
        """
        params = {
            'INPUT': input_layer,
            'FIELD_NAME': field_name,
            'FIELD_TYPE': field_type,
            'FIELD_LENGTH': field_length,
            'FIELD_PRECISION': field_precision,
            'CODE': python_code,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:advancedpythonfieldcalculator', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:advancedpythonfieldcalculator"
        }

    @mcp.tool()
    def delete_column(
        input_layer: str,
        column: List[str],
        output: str
    ) -> Dict[str, Any]:
        """
        Delete columns from attribute table

        Args:
            input_layer: Path to input vector layer
            column: List of column names to delete
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:deletecolumn
        """
        params = {
            'INPUT': input_layer,
            'COLUMN': column,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:deletecolumn', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:deletecolumn"
        }

    @mcp.tool()
    def retain_fields(
        input_layer: str,
        fields: List[str],
        output: str
    ) -> Dict[str, Any]:
        """
        Keep only specified fields, delete all others

        Args:
            input_layer: Path to input vector layer
            fields: List of field names to retain
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:retainfields
        """
        params = {
            'INPUT': input_layer,
            'FIELDS': fields,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:retainfields', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:retainfields"
        }

    @mcp.tool()
    def refactor_fields(
        input_layer: str,
        fields_mapping: List[Dict],
        output: str
    ) -> Dict[str, Any]:
        """
        Refactor layer fields (rename, change type, reorder)

        Args:
            input_layer: Path to input vector layer
            fields_mapping: List of field definitions with name, type, length, precision, expression
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:refactorfields
        """
        params = {
            'INPUT': input_layer,
            'FIELDS_MAPPING': fields_mapping,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:refactorfields', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:refactorfields"
        }

    @mcp.tool()
    def rename_table_field(
        input_layer: str,
        field: str,
        new_name: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Rename field in attribute table

        Args:
            input_layer: Path to input vector layer
            field: Current field name
            new_name: New field name
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:renametablefield
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'NEW_NAME': new_name,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:renametablefield', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:renametablefield"
        }

    @mcp.tool()
    def text_to_float(
        input_layer: str,
        field: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Convert text field to float field

        Args:
            input_layer: Path to input vector layer
            field: Field name to convert
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:texttofloat
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:texttofloat', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:texttofloat"
        }

    @mcp.tool()
    def explode_hstore_field(
        input_layer: str,
        field: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Explode HStore field into separate fields

        Args:
            input_layer: Path to input vector layer
            field: HStore field to explode
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:explodehstorefield
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:explodehstorefield', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:explodehstorefield"
        }

    @mcp.tool()
    def extract_binary(
        input_layer: str,
        field: str,
        filename: str,
        output_dir: str
    ) -> Dict[str, Any]:
        """
        Extract binary data from field to files

        Args:
            input_layer: Path to input vector layer
            field: Field containing binary data
            filename: Output filename pattern
            output_dir: Directory for output files

        Returns:
            Dictionary with output directory and status

        Algorithm ID: native:extractbinary
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'FILENAME': filename,
            'FOLDER': output_dir
        }

        result = executor.run_algorithm('native:extractbinary', params)
        return {
            "output": result.get('FOLDER'),
            "status": "success",
            "algorithm": "native:extractbinary"
        }
