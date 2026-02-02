"""
M Value Tools for QGIS Vector Geometry Vertex MCP
Implements 4 M value manipulation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_mvalue_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register M value manipulation tools"""

    @mcp.tool()
    def filter_vertices_by_m(
        input_layer: str,
        output: str,
        min_m: float = None,
        max_m: float = None
    ) -> Dict[str, Any]:
        """
        Filter vertices by M value range

        Args:
            input_layer: Path to input vector layer with M values
            output: Path for output layer
            min_m: Minimum M value (optional)
            max_m: Maximum M value (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:filterverticesbym
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        if min_m is not None:
            params['MIN'] = min_m
        if max_m is not None:
            params['MAX'] = max_m

        result = executor.run_algorithm('native:filterverticesbym', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:filterverticesbym"
        }

    @mcp.tool()
    def set_m_value(
        input_layer: str,
        output: str,
        m_value: float = 0.0
    ) -> Dict[str, Any]:
        """
        Set M value for geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            m_value: M value to set (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:setmvalue
        """
        params = {
            'INPUT': input_layer,
            'M_VALUE': m_value,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:setmvalue', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:setmvalue"
        }

    @mcp.tool()
    def set_m_from_raster(
        input_layer: str,
        raster_layer: str,
        output: str,
        band: int = 1,
        scale: float = 1.0,
        offset: float = 0.0
    ) -> Dict[str, Any]:
        """
        Set M values from raster layer values

        Args:
            input_layer: Path to input vector layer
            raster_layer: Path to raster layer
            output: Path for output layer
            band: Raster band to use (default: 1)
            scale: Scale factor for raster values (default: 1.0)
            offset: Offset to add to raster values (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:setmfromraster
        """
        params = {
            'INPUT': input_layer,
            'RASTER': raster_layer,
            'BAND': band,
            'SCALE': scale,
            'OFFSET': offset,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:setmfromraster', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:setmfromraster"
        }

    @mcp.tool()
    def extract_m_values(
        input_layer: str,
        output: str,
        summaries: list = None,
        column_prefix: str = "m_"
    ) -> Dict[str, Any]:
        """
        Extract M values from geometries into attributes

        Args:
            input_layer: Path to input vector layer with M values
            output: Path for output layer
            summaries: List of statistics to calculate - 0:First, 1:Last, 2:Count, 3:Sum, 4:Mean, 5:Median, 6:St.dev, 7:Min, 8:Max, 9:Range, 10:Minority, 11:Majority, 12:Variety, 13:Q1, 14:Q3, 15:IQR (default: [0,1,2,4,7,8])
            column_prefix: Prefix for output columns (default: "m_")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:extractmvalues
        """
        if summaries is None:
            summaries = [0, 1, 2, 4, 7, 8]

        params = {
            'INPUT': input_layer,
            'SUMMARIES': summaries,
            'COLUMN_PREFIX': column_prefix,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:extractmvalues', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:extractmvalues"
        }
