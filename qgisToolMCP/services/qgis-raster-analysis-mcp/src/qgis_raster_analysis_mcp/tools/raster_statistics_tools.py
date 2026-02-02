"""
Raster Statistics Tools for QGIS Raster Analysis MCP
Implements 6 raster statistics and sampling tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_statistics_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register raster statistics tools"""

    @mcp.tool()
    def raster_layer_properties(
        input_layer: str,
        band: int = 1
    ) -> Dict[str, Any]:
        """
        Get raster layer properties (extent, CRS, dimensions, etc.)

        Args:
            input_layer: Path to input raster layer
            band: Band number (default: 1)

        Returns:
            Dictionary with raster properties

        Algorithm ID: native:rasterlayerproperties
        """
        params = {
            'INPUT': input_layer,
            'BAND': band
        }

        result = executor.run_algorithm('native:rasterlayerproperties', params)
        return {
            "x_min": result.get('X_MIN'),
            "x_max": result.get('X_MAX'),
            "y_min": result.get('Y_MIN'),
            "y_max": result.get('Y_MAX'),
            "pixel_width": result.get('PIXEL_WIDTH'),
            "pixel_height": result.get('PIXEL_HEIGHT'),
            "column_count": result.get('COLUMN_COUNT'),
            "row_count": result.get('ROW_COUNT'),
            "band_count": result.get('BAND_COUNT'),
            "nodata_value": result.get('NODATA_VALUE'),
            "crs": result.get('CRS'),
            "status": "success",
            "algorithm": "native:rasterlayerproperties"
        }

    @mcp.tool()
    def raster_layer_statistics(
        input_layer: str,
        output: str,
        band: int = 1
    ) -> Dict[str, Any]:
        """
        Calculate raster layer statistics (min, max, mean, stddev, etc.)

        Args:
            input_layer: Path to input raster layer
            output: Path for output HTML file
            band: Band number (default: 1)

        Returns:
            Dictionary with statistics

        Algorithm ID: native:rasterlayerstatistics
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'OUTPUT_HTML_FILE': output
        }

        result = executor.run_algorithm('native:rasterlayerstatistics', params)
        return {
            "output": result.get('OUTPUT_HTML_FILE'),
            "min": result.get('MIN'),
            "max": result.get('MAX'),
            "range": result.get('RANGE'),
            "sum": result.get('SUM'),
            "mean": result.get('MEAN'),
            "std_dev": result.get('STD_DEV'),
            "sum_of_squares": result.get('SUM_OF_SQUARES'),
            "status": "success",
            "algorithm": "native:rasterlayerstatistics"
        }

    @mcp.tool()
    def raster_layer_unique_values_report(
        input_layer: str,
        output: str,
        band: int = 1
    ) -> Dict[str, Any]:
        """
        Get report of unique values in raster layer

        Args:
            input_layer: Path to input raster layer
            output: Path for output HTML file
            band: Band number (default: 1)

        Returns:
            Dictionary with output path and value count

        Algorithm ID: native:rasterlayeruniquevaluesreport
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'OUTPUT_HTML_FILE': output
        }

        result = executor.run_algorithm('native:rasterlayeruniquevaluesreport', params)
        return {
            "output": result.get('OUTPUT_HTML_FILE'),
            "unique_value_count": result.get('UNIQUE_VALUE_COUNT'),
            "total_pixel_count": result.get('TOTAL_PIXEL_COUNT'),
            "status": "success",
            "algorithm": "native:rasterlayeruniquevaluesreport"
        }

    @mcp.tool()
    def raster_layer_zonal_stats(
        input_layer: str,
        band: int = 1,
        zones: str = None
    ) -> Dict[str, Any]:
        """
        Calculate zonal statistics for raster layer

        Args:
            input_layer: Path to input raster layer
            band: Band number (default: 1)
            zones: Optional path to zones raster layer

        Returns:
            Dictionary with zonal statistics

        Algorithm ID: native:rasterlayerzonalstats
        """
        params = {
            'INPUT': input_layer,
            'BAND': band
        }

        if zones is not None:
            params['ZONES'] = zones

        result = executor.run_algorithm('native:rasterlayerzonalstats', params)
        return {
            "status": "success",
            "algorithm": "native:rasterlayerzonalstats"
        }

    @mcp.tool()
    def raster_surface_volume(
        input_layer: str,
        band: int,
        level: float,
        output: str,
        method: int = 0
    ) -> Dict[str, Any]:
        """
        Calculate volume between raster surface and base level

        Args:
            input_layer: Path to input raster layer (DEM)
            band: Band number
            level: Base level for volume calculation
            output: Path for output HTML file
            method: Calculation method - 0:Count only above base level, 1:Count only below base level, 2:Subtract volumes (default: 0)

        Returns:
            Dictionary with volume statistics

        Algorithm ID: native:rastersurfacevolume
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'LEVEL': level,
            'METHOD': method,
            'OUTPUT_HTML_FILE': output
        }

        result = executor.run_algorithm('native:rastersurfacevolume', params)
        return {
            "output": result.get('OUTPUT_HTML_FILE'),
            "volume": result.get('VOLUME'),
            "area": result.get('AREA'),
            "pixel_count": result.get('PIXEL_COUNT'),
            "status": "success",
            "algorithm": "native:rastersurfacevolume"
        }

    @mcp.tool()
    def raster_sampling(
        input_layer: str,
        points: str,
        output: str,
        column_prefix: str = "rvalue"
    ) -> Dict[str, Any]:
        """
        Sample raster values at point locations

        Args:
            input_layer: Path to input raster layer or list of rasters
            points: Path to input point layer
            output: Path for output point layer with sampled values
            column_prefix: Prefix for output column names (default: "rvalue")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:rastersampling
        """
        params = {
            'INPUT': points,
            'RASTERCOPY': input_layer,
            'COLUMN_PREFIX': column_prefix,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:rastersampling', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:rastersampling"
        }
