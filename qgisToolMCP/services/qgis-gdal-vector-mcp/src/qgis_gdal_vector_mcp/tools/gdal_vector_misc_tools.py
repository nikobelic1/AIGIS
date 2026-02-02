"""
GDAL Vector Miscellaneous Tools
Implements 5 GDAL vector utility and information tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_gdal_vector_misc_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register GDAL vector miscellaneous tools"""

    @mcp.tool()
    def gdal_build_virtual_vector(
        input_layers: List[str],
        output: str,
        union: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Build virtual vector (VRT) from list of vector layers

        Args:
            input_layers: List of input vector layer paths
            output: Path for output VRT file
            union: Create union of all input geometries (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:buildvirtualvector
        """
        params = {
            'INPUT': input_layers,
            'UNION': union,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:buildvirtualvector', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:buildvirtualvector"
        }

    @mcp.tool()
    def gdal_execute_sql(
        input_layer: str,
        sql: str,
        output: str = None,
        dialect: int = 0,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Execute SQL query on vector layer using GDAL

        Args:
            input_layer: Path to input vector layer
            sql: SQL statement to execute
            output: Path for output layer (optional)
            dialect: SQL dialect - 0:Standard, 1:OGR SQL, 2:SQLite (default: 0)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path (if any) and status

        Algorithm ID: gdal:executesql
        """
        params = {
            'INPUT': input_layer,
            'SQL': sql,
            'DIALECT': dialect,
            'OPTIONS': options
        }

        if output:
            params['OUTPUT'] = output

        result = executor.run_algorithm('gdal:executesql', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:executesql"
        }

    @mcp.tool()
    def gdal_ogrinfo(
        input_layer: str,
        summary_only: bool = True,
        no_metadata: bool = False
    ) -> Dict[str, Any]:
        """
        Get vector information using ogrinfo

        Args:
            input_layer: Path to input vector layer
            summary_only: Summary only (default: True)
            no_metadata: Suppress metadata info (default: False)

        Returns:
            Dictionary with layer information

        Algorithm ID: gdal:ogrinfo
        """
        params = {
            'INPUT': input_layer,
            'SUMMARY_ONLY': summary_only,
            'NO_METADATA': no_metadata
        }

        result = executor.run_algorithm('gdal:ogrinfo', params)
        return {
            "info": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:ogrinfo"
        }

    @mcp.tool()
    def gdal_import_into_postgis_available_connections(
        input_layer: str,
        database: str,
        table_name: str,
        schema: str = "public",
        primary_key: str = None,
        geometry_column: str = "geom",
        encoding: str = "UTF-8",
        overwrite: bool = False,
        createindex: bool = False,
        lowercase_names: bool = True,
        drop_string_length: bool = False,
        force_singlepart: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Import vector into PostGIS database (using available connections)

        Args:
            input_layer: Path to input vector layer
            database: Database connection name
            table_name: Target table name
            schema: Schema name (default: "public")
            primary_key: Primary key field (optional)
            geometry_column: Geometry column name (default: "geom")
            encoding: Character encoding (default: "UTF-8")
            overwrite: Overwrite existing table (default: False)
            createindex: Create spatial index (default: False)
            lowercase_names: Convert to lowercase (default: True)
            drop_string_length: Drop string length constraints (default: False)
            force_singlepart: Force singlepart geometries (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with status

        Algorithm ID: gdal:importvectorintopostgisdatabaseavailableconnections
        """
        params = {
            'INPUT': input_layer,
            'DATABASE': database,
            'TABLENAME': table_name,
            'SCHEMA': schema,
            'GCOLUMN': geometry_column,
            'ENCODING': encoding,
            'OVERWRITE': overwrite,
            'CREATEINDEX': createindex,
            'LOWERCASE_NAMES': lowercase_names,
            'DROP_STRING_LENGTH': drop_string_length,
            'FORCE_SINGLEPART': force_singlepart,
            'OPTIONS': options
        }

        if primary_key:
            params['PRIMARY_KEY'] = primary_key

        result = executor.run_algorithm('gdal:importvectorintopostgisdatabaseavailableconnections', params)
        return {
            "status": "success",
            "algorithm": "gdal:importvectorintopostgisdatabaseavailableconnections"
        }

    @mcp.tool()
    def gdal_import_into_postgis_new_connection(
        input_layer: str,
        host: str,
        port: int,
        database_name: str,
        username: str,
        password: str,
        table_name: str,
        schema: str = "public",
        primary_key: str = None,
        geometry_column: str = "geom",
        encoding: str = "UTF-8",
        overwrite: bool = False,
        createindex: bool = False,
        lowercase_names: bool = True,
        drop_string_length: bool = False,
        force_singlepart: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Import vector into PostGIS database (new connection)

        Args:
            input_layer: Path to input vector layer
            host: PostgreSQL host
            port: PostgreSQL port
            database_name: Database name
            username: Username
            password: Password
            table_name: Target table name
            schema: Schema name (default: "public")
            primary_key: Primary key field (optional)
            geometry_column: Geometry column name (default: "geom")
            encoding: Character encoding (default: "UTF-8")
            overwrite: Overwrite existing table (default: False)
            createindex: Create spatial index (default: False)
            lowercase_names: Convert to lowercase (default: True)
            drop_string_length: Drop string length constraints (default: False)
            force_singlepart: Force singlepart geometries (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with status

        Algorithm ID: gdal:importvectorintopostgisdatabasenewconnection
        """
        params = {
            'INPUT': input_layer,
            'HOST': host,
            'PORT': port,
            'DATABASE': database_name,
            'USERNAME': username,
            'PASSWORD': password,
            'TABLENAME': table_name,
            'SCHEMA': schema,
            'GCOLUMN': geometry_column,
            'ENCODING': encoding,
            'OVERWRITE': overwrite,
            'CREATEINDEX': createindex,
            'LOWERCASE_NAMES': lowercase_names,
            'DROP_STRING_LENGTH': drop_string_length,
            'FORCE_SINGLEPART': force_singlepart,
            'OPTIONS': options
        }

        if primary_key:
            params['PRIMARY_KEY'] = primary_key

        result = executor.run_algorithm('gdal:importvectorintopostgisdatabasenewconnection', params)
        return {
            "status": "success",
            "algorithm": "gdal:importvectorintopostgisdatabasenewconnection"
        }
