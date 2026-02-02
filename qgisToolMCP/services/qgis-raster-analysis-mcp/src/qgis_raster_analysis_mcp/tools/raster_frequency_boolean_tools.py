"""
Raster Frequency and Boolean Tools for QGIS Raster Analysis MCP
Implements 5 frequency counting and boolean operation tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_frequency_boolean_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register frequency and boolean tools"""

    @mcp.tool()
    def equal_to_frequency(
        input_value_raster: str,
        input_value_raster_band: int,
        input_rasters: List[str],
        output: str,
        ignore_nodata: bool = False
    ) -> Dict[str, Any]:
        """
        Count frequency of cells equal to value raster

        Args:
            input_value_raster: Path to value raster layer
            input_value_raster_band: Band number in value raster
            input_rasters: List of paths to raster layers to compare
            output: Path for output raster (frequency count)
            ignore_nodata: Ignore NoData values (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:equaltofrequency
        """
        params = {
            'INPUT_VALUE_RASTER': input_value_raster,
            'INPUT_VALUE_RASTER_BAND': input_value_raster_band,
            'INPUT_RASTERS': input_rasters,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:equaltofrequency', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:equaltofrequency"
        }

    @mcp.tool()
    def greater_than_frequency(
        input_value_raster: str,
        input_value_raster_band: int,
        input_rasters: List[str],
        output: str,
        ignore_nodata: bool = False
    ) -> Dict[str, Any]:
        """
        Count frequency of cells greater than value raster

        Args:
            input_value_raster: Path to value raster layer
            input_value_raster_band: Band number in value raster
            input_rasters: List of paths to raster layers to compare
            output: Path for output raster (frequency count)
            ignore_nodata: Ignore NoData values (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:greaterthanfrequency
        """
        params = {
            'INPUT_VALUE_RASTER': input_value_raster,
            'INPUT_VALUE_RASTER_BAND': input_value_raster_band,
            'INPUT_RASTERS': input_rasters,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:greaterthanfrequency', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:greaterthanfrequency"
        }

    @mcp.tool()
    def less_than_frequency(
        input_value_raster: str,
        input_value_raster_band: int,
        input_rasters: List[str],
        output: str,
        ignore_nodata: bool = False
    ) -> Dict[str, Any]:
        """
        Count frequency of cells less than value raster

        Args:
            input_value_raster: Path to value raster layer
            input_value_raster_band: Band number in value raster
            input_rasters: List of paths to raster layers to compare
            output: Path for output raster (frequency count)
            ignore_nodata: Ignore NoData values (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:lessthanfrequency
        """
        params = {
            'INPUT_VALUE_RASTER': input_value_raster,
            'INPUT_VALUE_RASTER_BAND': input_value_raster_band,
            'INPUT_RASTERS': input_rasters,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:lessthanfrequency', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:lessthanfrequency"
        }

    @mcp.tool()
    def raster_boolean_and(
        input_layers: List[str],
        output: str,
        reference_layer: str = None,
        nodata_value: float = -9999.0,
        data_type: int = 5
    ) -> Dict[str, Any]:
        """
        Calculate boolean AND across multiple rasters

        Args:
            input_layers: List of paths to input raster layers
            output: Path for output raster
            reference_layer: Optional reference layer for extent/resolution
            nodata_value: NoData value for output (default: -9999.0)
            data_type: Output data type - 0:Byte, 1:Int16, 2:UInt16, 3:Int32, 4:UInt32, 5:Float32, 6:Float64 (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:rasterbooleanand
        """
        params = {
            'INPUT': input_layers,
            'NO_DATA': nodata_value,
            'DATA_TYPE': data_type,
            'OUTPUT': output
        }

        if reference_layer is not None:
            params['REF_LAYER'] = reference_layer

        result = executor.run_algorithm('native:rasterbooleanand', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:rasterbooleanand"
        }

    @mcp.tool()
    def raster_boolean_or(
        input_layers: List[str],
        output: str,
        reference_layer: str = None,
        nodata_value: float = -9999.0,
        data_type: int = 5
    ) -> Dict[str, Any]:
        """
        Calculate boolean OR across multiple rasters

        Args:
            input_layers: List of paths to input raster layers
            output: Path for output raster
            reference_layer: Optional reference layer for extent/resolution
            nodata_value: NoData value for output (default: -9999.0)
            data_type: Output data type - 0:Byte, 1:Int16, 2:UInt16, 3:Int32, 4:UInt32, 5:Float32, 6:Float64 (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:rasterbooleanor
        """
        params = {
            'INPUT': input_layers,
            'NO_DATA': nodata_value,
            'DATA_TYPE': data_type,
            'OUTPUT': output
        }

        if reference_layer is not None:
            params['REF_LAYER'] = reference_layer

        result = executor.run_algorithm('native:rasterbooleanor', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:rasterbooleanor"
        }
