"""
Z Value Tools for QGIS Vector Geometry Vertex MCP
Implements 5 Z value manipulation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_zvalue_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register Z value manipulation tools"""

    @mcp.tool()
    def filter_vertices_by_z(
        input_layer: str,
        output: str,
        min_z: float = None,
        max_z: float = None
    ) -> Dict[str, Any]:
        """
        Filter vertices by Z value range

        Args:
            input_layer: Path to input vector layer with Z values
            output: Path for output layer
            min_z: Minimum Z value (optional)
            max_z: Maximum Z value (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:filterverticesbyz
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        if min_z is not None:
            params['MIN'] = min_z
        if max_z is not None:
            params['MAX'] = max_z

        result = executor.run_algorithm('native:filterverticesbyz', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:filterverticesbyz"
        }

    @mcp.tool()
    def set_z_value(
        input_layer: str,
        output: str,
        z_value: float = 0.0
    ) -> Dict[str, Any]:
        """
        Set Z value for geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            z_value: Z value to set (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:setzvalue
        """
        params = {
            'INPUT': input_layer,
            'Z_VALUE': z_value,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:setzvalue', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:setzvalue"
        }

    @mcp.tool()
    def set_z_from_raster(
        input_layer: str,
        raster_layer: str,
        output: str,
        band: int = 1,
        scale: float = 1.0,
        offset: float = 0.0
    ) -> Dict[str, Any]:
        """
        Set Z values from raster layer values (drape to DEM)

        Args:
            input_layer: Path to input vector layer
            raster_layer: Path to raster layer (e.g., DEM)
            output: Path for output layer
            band: Raster band to use (default: 1)
            scale: Scale factor for raster values (default: 1.0)
            offset: Offset to add to raster values (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:setzfromraster
        """
        params = {
            'INPUT': input_layer,
            'RASTER': raster_layer,
            'BAND': band,
            'SCALE': scale,
            'OFFSET': offset,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:setzfromraster', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:setzfromraster"
        }

    @mcp.tool()
    def extract_z_values(
        input_layer: str,
        output: str,
        summaries: list = None,
        column_prefix: str = "z_"
    ) -> Dict[str, Any]:
        """
        Extract Z values from geometries into attributes

        Args:
            input_layer: Path to input vector layer with Z values
            output: Path for output layer
            summaries: List of statistics to calculate - 0:First, 1:Last, 2:Count, 3:Sum, 4:Mean, 5:Median, 6:St.dev, 7:Min, 8:Max, 9:Range, 10:Minority, 11:Majority, 12:Variety, 13:Q1, 14:Q3, 15:IQR (default: [0,1,2,4,7,8])
            column_prefix: Prefix for output columns (default: "z_")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:extractzvalues
        """
        if summaries is None:
            summaries = [0, 1, 2, 4, 7, 8]

        params = {
            'INPUT': input_layer,
            'SUMMARIES': summaries,
            'COLUMN_PREFIX': column_prefix,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:extractzvalues', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:extractzvalues"
        }

    @mcp.tool()
    def drop_mz_values(
        input_layer: str,
        output: str,
        drop_m_values: bool = True,
        drop_z_values: bool = True
    ) -> Dict[str, Any]:
        """
        Drop M and/or Z values from geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            drop_m_values: Drop M values (default: True)
            drop_z_values: Drop Z values (default: True)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:dropmzvalues
        """
        params = {
            'INPUT': input_layer,
            'DROP_M_VALUES': drop_m_values,
            'DROP_Z_VALUES': drop_z_values,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:dropmzvalues', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:dropmzvalues"
        }
