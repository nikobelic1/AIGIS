"""
Raster Cell Stack Tools for QGIS Raster Analysis MCP
Implements 5 cell stack analysis tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_cellstack_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register raster cell stack analysis tools"""

    @mcp.tool()
    def cell_statistics(
        input_layers: List[str],
        output: str,
        statistic: int = 0,
        ignore_nodata: bool = True,
        reference_layer: str = None
    ) -> Dict[str, Any]:
        """
        Calculate cell-by-cell statistics across multiple rasters

        Args:
            input_layers: List of paths to input raster layers
            output: Path for output raster
            statistic: Statistic type - 0:Sum, 1:Count, 2:Mean, 3:Median, 4:Std dev, 5:Variance, 6:Min, 7:Max, 8:Minority, 9:Majority, 10:Range (default: 0)
            ignore_nodata: Ignore NoData values (default: True)
            reference_layer: Optional reference layer for extent/resolution

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:cellstatistics
        """
        params = {
            'INPUT': input_layers,
            'STATISTIC': statistic,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        if reference_layer is not None:
            params['REFERENCE_LAYER'] = reference_layer

        result = executor.run_algorithm('native:cellstatistics', params)
        return {
            "output": result.get('OUTPUT'),
            "crs": result.get('CRS'),
            "extent": result.get('EXTENT'),
            "status": "success",
            "algorithm": "native:cellstatistics"
        }

    @mcp.tool()
    def cell_stack_percentile(
        input_layers: List[str],
        output: str,
        percentile: float = 50.0,
        ignore_nodata: bool = True
    ) -> Dict[str, Any]:
        """
        Calculate percentile value across raster stack

        Args:
            input_layers: List of paths to input raster layers
            output: Path for output raster
            percentile: Percentile value (0-100, default: 50.0)
            ignore_nodata: Ignore NoData values (default: True)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:cellstackpercentile
        """
        params = {
            'INPUT': input_layers,
            'PERCENTILE': percentile,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:cellstackpercentile', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:cellstackpercentile"
        }

    @mcp.tool()
    def cell_stack_percent_rank_from_value(
        input_layers: List[str],
        value: float,
        output: str,
        ignore_nodata: bool = True
    ) -> Dict[str, Any]:
        """
        Calculate percent rank of given value in raster stack

        Args:
            input_layers: List of paths to input raster layers
            value: Value to calculate percent rank for
            output: Path for output raster
            ignore_nodata: Ignore NoData values (default: True)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:cellstackpercentrankfromvalue
        """
        params = {
            'INPUT': input_layers,
            'VALUE': value,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:cellstackpercentrankfromvalue', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:cellstackpercentrankfromvalue"
        }

    @mcp.tool()
    def cell_stack_percent_rank_from_raster_layer(
        input_layers: List[str],
        value_raster: str,
        output: str,
        value_band: int = 1,
        ignore_nodata: bool = True
    ) -> Dict[str, Any]:
        """
        Calculate percent rank from raster layer values in stack

        Args:
            input_layers: List of paths to input raster layers (stack)
            value_raster: Path to raster layer containing values
            output: Path for output raster
            value_band: Band number in value raster (default: 1)
            ignore_nodata: Ignore NoData values (default: True)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:cellstackpercentrankfromrasterlayer
        """
        params = {
            'INPUT': input_layers,
            'VALUE_RASTER': value_raster,
            'VALUE_RASTER_BAND': value_band,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:cellstackpercentrankfromrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:cellstackpercentrankfromrasterlayer"
        }

    @mcp.tool()
    def highest_position_in_raster_stack(
        input_layers: List[str],
        output: str,
        ignore_nodata: bool = False
    ) -> Dict[str, Any]:
        """
        Find position (index) of maximum value in raster stack

        Args:
            input_layers: List of paths to input raster layers
            output: Path for output raster (position indices)
            ignore_nodata: Ignore NoData values (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:highestpositioninrasterstack
        """
        params = {
            'INPUT_RASTERS': input_layers,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:highestpositioninrasterstack', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:highestpositioninrasterstack"
        }

    @mcp.tool()
    def lowest_position_in_raster_stack(
        input_layers: List[str],
        output: str,
        ignore_nodata: bool = False
    ) -> Dict[str, Any]:
        """
        Find position (index) of minimum value in raster stack

        Args:
            input_layers: List of paths to input raster layers
            output: Path for output raster (position indices)
            ignore_nodata: Ignore NoData values (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:lowestpositioninrasterstack
        """
        params = {
            'INPUT_RASTERS': input_layers,
            'IGNORE_NODATA': ignore_nodata,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:lowestpositioninrasterstack', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:lowestpositioninrasterstack"
        }
