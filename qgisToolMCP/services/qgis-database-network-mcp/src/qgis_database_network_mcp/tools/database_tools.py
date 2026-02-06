"""
Database Tools for QGIS Database & Network MCP
Implements 7 database connection and SQL execution tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_database_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register database tools"""

    @mcp.tool()
    def import_into_postgis(
        input_layer: str,
        database: str,
        schema: str,
        table_name: str,
        primary_key: str = None,
        geometry_column: str = "geom",
        encoding: str = "UTF-8",
        overwrite: bool = True,
        createindex: bool = True,
        lowercase_names: bool = True,
        drop_string_length: bool = False,
        force_singlepart: bool = False
    ) -> Dict[str, Any]:
        """
        Import vector layer into PostGIS database

        Args:
            input_layer: Path to input vector layer
            database: Database connection name
            schema: Schema name
            table_name: Target table name
            primary_key: Primary key field (optional)
            geometry_column: Geometry column name (default: "geom")
            encoding: Character encoding (default: "UTF-8")
            overwrite: Overwrite existing table (default: True)
            createindex: Create spatial index (default: True)
            lowercase_names: Convert to lowercase (default: True)
            drop_string_length: Drop string length constraints (default: False)
            force_singlepart: Force singlepart geometries (default: False)

        Returns:
            Dictionary with status

        Algorithm ID: qgis:importintopostgis
        """
        params = {
            'INPUT': input_layer,
            'DATABASE': database,
            'SCHEMA': schema,
            'TABLENAME': table_name,
            'GEOMETRY_COLUMN': geometry_column,
            'ENCODING': encoding,
            'OVERWRITE': overwrite,
            'CREATEINDEX': createindex,
            'LOWERCASE_NAMES': lowercase_names,
            'DROP_STRING_LENGTH': drop_string_length,
            'FORCE_SINGLEPART': force_singlepart
        }

        if primary_key:
            params['PRIMARY_KEY'] = primary_key

        result = executor.run_algorithm('qgis:importintopostgis', params)
        return {
            "status": "success",
            "algorithm": "qgis:importintopostgis"
        }

    @mcp.tool()
    def import_into_spatialite(
        input_layer: str,
        database: str,
        table_name: str,
        primary_key: str = None,
        geometry_column: str = "geom",
        encoding: str = "UTF-8",
        overwrite: bool = True,
        createindex: bool = True,
        lowercase_names: bool = True
    ) -> Dict[str, Any]:
        """
        Import vector layer into SpatiaLite database

        Args:
            input_layer: Path to input vector layer
            database: Path to SpatiaLite database file
            table_name: Target table name
            primary_key: Primary key field (optional)
            geometry_column: Geometry column name (default: "geom")
            encoding: Character encoding (default: "UTF-8")
            overwrite: Overwrite existing table (default: True)
            createindex: Create spatial index (default: True)
            lowercase_names: Convert to lowercase (default: True)

        Returns:
            Dictionary with status

        Algorithm ID: qgis:importintospatialite
        """
        params = {
            'INPUT': input_layer,
            'DATABASE': database,
            'TABLENAME': table_name,
            'GEOMETRY_COLUMN': geometry_column,
            'ENCODING': encoding,
            'OVERWRITE': overwrite,
            'CREATEINDEX': createindex,
            'LOWERCASE_NAMES': lowercase_names
        }

        if primary_key:
            params['PRIMARY_KEY'] = primary_key

        result = executor.run_algorithm('qgis:importintospatialite', params)
        return {
            "status": "success",
            "algorithm": "qgis:importintospatialite"
        }

    @mcp.tool()
    def package_layers(
        layers: list,
        output: str,
        overwrite: bool = True,
        save_styles: bool = True
    ) -> Dict[str, Any]:
        """
        Package layers into GeoPackage

        Args:
            layers: List of layer paths to package
            output: Path for output GeoPackage file
            overwrite: Overwrite existing file (default: True)
            save_styles: Save layer styles (default: True)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:package
        """
        params = {
            'LAYERS': layers,
            'OVERWRITE': overwrite,
            'SAVE_STYLES': save_styles,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:package', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:package"
        }

    @mcp.tool()
    def postgis_execute_and_load_sql(
        database: str,
        sql: str,
        geometry_field: str = None,
        unique_id_field: str = None
    ) -> Dict[str, Any]:
        """
        Execute SQL in PostGIS and load result as layer

        Args:
            database: Database connection name
            sql: SQL query to execute
            geometry_field: Geometry field name (optional)
            unique_id_field: Unique ID field name (optional)

        Returns:
            Dictionary with output layer and status

        Algorithm ID: qgis:postgisexecuteandloadsql
        """
        params = {
            'DATABASE': database,
            'SQL': sql
        }

        if geometry_field:
            params['GEOMETRY_FIELD'] = geometry_field
        if unique_id_field:
            params['ID_FIELD'] = unique_id_field

        result = executor.run_algorithm('qgis:postgisexecuteandloadsql', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:postgisexecuteandloadsql"
        }

    @mcp.tool()
    def postgis_execute_sql(
        database: str,
        sql: str
    ) -> Dict[str, Any]:
        """
        Execute SQL in PostGIS (no result)

        Args:
            database: Database connection name
            sql: SQL statement to execute

        Returns:
            Dictionary with status

        Algorithm ID: native:postgisexecutesql
        """
        params = {
            'DATABASE': database,
            'SQL': sql
        }

        result = executor.run_algorithm('native:postgisexecutesql', params)
        return {
            "status": "success",
            "algorithm": "native:postgisexecutesql"
        }

    @mcp.tool()
    def spatialite_execute_sql(
        database: str,
        sql: str
    ) -> Dict[str, Any]:
        """
        Execute SQL in SpatiaLite database

        Args:
            database: Path to SpatiaLite database file
            sql: SQL statement to execute

        Returns:
            Dictionary with status

        Algorithm ID: native:spatialiteexecutesql
        """
        params = {
            'DATABASE': database,
            'SQL': sql
        }

        result = executor.run_algorithm('native:spatialiteexecutesql', params)
        return {
            "status": "success",
            "algorithm": "native:spatialiteexecutesql"
        }

    @mcp.tool()
    def spatialite_execute_sql_registered(
        database: str,
        sql: str
    ) -> Dict[str, Any]:
        """
        Execute SQL in registered SpatiaLite database

        Args:
            database: Database connection name
            sql: SQL statement to execute

        Returns:
            Dictionary with status

        Algorithm ID: native:spatialiteexecutesqlregistered
        """
        params = {
            'DATABASE': database,
            'SQL': sql
        }

        result = executor.run_algorithm('native:spatialiteexecutesqlregistered', params)
        return {
            "status": "success",
            "algorithm": "native:spatialiteexecutesqlregistered"
        }
