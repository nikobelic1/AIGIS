"""
Raster Reclassify and Rescale Tools for QGIS Raster Analysis MCP
Implements 5 reclassification, rescaling, and calculation tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_reclassify_rescale_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register reclassify and rescale tools"""

    @mcp.tool()
    def reclassify_by_table(
        input_raster: str,
        table: List[float],
        output: str,
        band: int = 1,
        range_boundaries: int = 0,
        nodata_value: float = -9999.0,
        data_type: int = 5
    ) -> Dict[str, Any]:
        """
        Reclassify raster values using lookup table

        Args:
            input_raster: Path to input raster layer
            table: Reclassification table as list [min1, max1, value1, min2, max2, value2, ...]
            output: Path for output raster
            band: Band number (default: 1)
            range_boundaries: Range boundary behavior - 0:min < value <= max, 1:min <= value < max, 2:min <= value <= max, 3:min < value < max (default: 0)
            nodata_value: NoData value (default: -9999.0)
            data_type: Output data type - 0:Byte, 1:Int16, 2:UInt16, 3:Int32, 4:UInt32, 5:Float32, 6:Float64 (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:reclassifybytable
        """
        params = {
            'INPUT_RASTER': input_raster,
            'RASTER_BAND': band,
            'TABLE': table,
            'RANGE_BOUNDARIES': range_boundaries,
            'NODATA_FOR_MISSING': nodata_value,
            'DATA_TYPE': data_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:reclassifybytable', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:reclassifybytable"
        }

    @mcp.tool()
    def reclassify_by_layer(
        input_raster: str,
        raster_band: int,
        table_layer: str,
        min_field: str,
        max_field: str,
        value_field: str,
        output: str,
        range_boundaries: int = 0,
        nodata_value: float = -9999.0,
        data_type: int = 5
    ) -> Dict[str, Any]:
        """
        Reclassify raster using table from vector layer

        Args:
            input_raster: Path to input raster layer
            raster_band: Band number
            table_layer: Path to table/vector layer with reclassification rules
            min_field: Field containing minimum values
            max_field: Field containing maximum values
            value_field: Field containing output values
            output: Path for output raster
            range_boundaries: Range boundary behavior - 0:min < value <= max, 1:min <= value < max, 2:min <= value <= max, 3:min < value < max (default: 0)
            nodata_value: NoData value (default: -9999.0)
            data_type: Output data type (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:reclassifybylayer
        """
        params = {
            'INPUT_RASTER': input_raster,
            'RASTER_BAND': raster_band,
            'INPUT_TABLE': table_layer,
            'MIN_FIELD': min_field,
            'MAX_FIELD': max_field,
            'VALUE_FIELD': value_field,
            'RANGE_BOUNDARIES': range_boundaries,
            'NODATA_FOR_MISSING': nodata_value,
            'DATA_TYPE': data_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:reclassifybylayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:reclassifybylayer"
        }

    @mcp.tool()
    def rescale_raster(
        input_raster: str,
        output: str,
        band: int = 1,
        minimum: float = 0.0,
        maximum: float = 1.0
    ) -> Dict[str, Any]:
        """
        Rescale raster values to new range

        Args:
            input_raster: Path to input raster layer
            output: Path for output raster
            band: Band number (default: 1)
            minimum: Minimum output value (default: 0.0)
            maximum: Maximum output value (default: 1.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:rescaleraster
        """
        params = {
            'INPUT': input_raster,
            'BAND': band,
            'MINIMUM': minimum,
            'MAXIMUM': maximum,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:rescaleraster', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:rescaleraster"
        }

    @mcp.tool()
    def round_raster_values(
        input_raster: str,
        output: str,
        band: int = 1,
        rounding_direction: int = 1,
        decimal_places: int = 2
    ) -> Dict[str, Any]:
        """
        Round raster cell values

        Args:
            input_raster: Path to input raster layer
            output: Path for output raster
            band: Band number (default: 1)
            rounding_direction: Direction - 0:Round up, 1:Round to nearest, 2:Round down (default: 1)
            decimal_places: Number of decimal places (default: 2)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:roundrastervalues
        """
        params = {
            'INPUT': input_raster,
            'BAND': band,
            'ROUNDING_DIRECTION': rounding_direction,
            'DECIMAL_PLACES': decimal_places,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:roundrastervalues', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:roundrastervalues"
        }

    @mcp.tool()
    def raster_calculator(
        expression: str,
        output: str,
        extent: str = None,
        cell_size: float = None,
        crs: str = None
    ) -> Dict[str, Any]:
        """
        Perform raster calculations using map algebra expression

        Args:
            expression: Raster calculator expression (e.g., "raster1@1 + raster2@1")
            output: Path for output raster
            extent: Optional extent string (xmin,xmax,ymin,ymax)
            cell_size: Optional cell size
            crs: Optional output CRS

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:rastercalculator
        """
        params = {
            'EXPRESSION': expression,
            'OUTPUT': output
        }

        if extent is not None:
            params['EXTENT'] = extent
        if cell_size is not None:
            params['CELLSIZE'] = cell_size
        if crs is not None:
            params['CRS'] = crs

        result = executor.run_algorithm('qgis:rastercalculator', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:rastercalculator"
        }
