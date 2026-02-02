"""
Raster Zonal and Terrain Analysis Tools for QGIS Raster Analysis MCP
Implements 8 zonal statistics and terrain analysis tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_zonal_terrain_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register zonal statistics and terrain analysis tools"""

    @mcp.tool()
    def zonal_histogram(
        input_raster: str,
        raster_band: int,
        zones_layer: str,
        output: str,
        zones_band: int = 1,
        column_prefix: str = "HISTO_"
    ) -> Dict[str, Any]:
        """
        Calculate histogram of raster values for each zone

        Args:
            input_raster: Path to input raster layer
            raster_band: Band number for values
            zones_layer: Path to zones raster layer
            output: Path for output layer
            zones_band: Band number for zones (default: 1)
            column_prefix: Prefix for histogram columns (default: "HISTO_")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:zonalhistogram
        """
        params = {
            'INPUT_RASTER': input_raster,
            'RASTER_BAND': raster_band,
            'INPUT_ZONES': zones_layer,
            'ZONES_BAND': zones_band,
            'COLUMN_PREFIX': column_prefix,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:zonalhistogram', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:zonalhistogram"
        }

    @mcp.tool()
    def zonal_statistics_fb(
        input_raster: str,
        zones_layer: str,
        output: str,
        raster_band: int = 1,
        column_prefix: str = "_",
        statistics: List[int] = None
    ) -> Dict[str, Any]:
        """
        Calculate zonal statistics (feature-based)

        Args:
            input_raster: Path to input raster layer
            zones_layer: Path to zones polygon layer
            output: Path for output layer
            raster_band: Band number (default: 1)
            column_prefix: Prefix for statistic columns (default: "_")
            statistics: List of statistics - 0:Count, 1:Sum, 2:Mean, 3:Median, 4:Std dev, 5:Min, 6:Max, 7:Range, 8:Minority, 9:Majority, 10:Variety, 11:Variance (optional, all if not specified)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:zonalstatisticsfb
        """
        params = {
            'INPUT': zones_layer,
            'INPUT_RASTER': input_raster,
            'RASTER_BAND': raster_band,
            'COLUMN_PREFIX': column_prefix,
            'OUTPUT': output
        }

        if statistics is not None:
            params['STATISTICS'] = statistics

        result = executor.run_algorithm('native:zonalstatisticsfb', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:zonalstatisticsfb"
        }

    @mcp.tool()
    def aspect(
        input_layer: str,
        output: str,
        z_factor: float = 1.0
    ) -> Dict[str, Any]:
        """
        Calculate aspect (orientation of slope) from DEM

        Args:
            input_layer: Path to input DEM raster
            output: Path for output aspect raster
            z_factor: Vertical exaggeration factor (default: 1.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:aspect
        """
        params = {
            'INPUT': input_layer,
            'Z_FACTOR': z_factor,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:aspect', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:aspect"
        }

    @mcp.tool()
    def hillshade(
        input_layer: str,
        output: str,
        z_factor: float = 1.0,
        azimuth: float = 300.0,
        altitude: float = 40.0
    ) -> Dict[str, Any]:
        """
        Calculate hillshade from DEM

        Args:
            input_layer: Path to input DEM raster
            output: Path for output hillshade raster
            z_factor: Vertical exaggeration factor (default: 1.0)
            azimuth: Light azimuth in degrees (default: 300.0)
            altitude: Light altitude angle in degrees (default: 40.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:hillshade
        """
        params = {
            'INPUT': input_layer,
            'Z_FACTOR': z_factor,
            'AZIMUTH': azimuth,
            'V_ANGLE': altitude,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:hillshade', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:hillshade"
        }

    @mcp.tool()
    def hypsometric_curves(
        input_layer: str,
        boundary_layer: str,
        output_directory: str,
        step: float = 100.0
    ) -> Dict[str, Any]:
        """
        Generate hypsometric curves from DEM

        Args:
            input_layer: Path to input DEM raster
            boundary_layer: Path to boundary polygon layer
            output_directory: Directory for output files
            step: Elevation step for curves (default: 100.0)

        Returns:
            Dictionary with output directory and status

        Algorithm ID: qgis:hypsometriccurves
        """
        params = {
            'INPUT_DEM': input_layer,
            'BOUNDARY_LAYER': boundary_layer,
            'STEP': step,
            'OUTPUT_DIRECTORY': output_directory
        }

        result = executor.run_algorithm('qgis:hypsometriccurves', params)
        return {
            "output": result.get('OUTPUT_DIRECTORY'),
            "status": "success",
            "algorithm": "qgis:hypsometriccurves"
        }

    @mcp.tool()
    def relief(
        input_layer: str,
        output: str,
        z_factor: float = 1.0,
        colors_file: str = None
    ) -> Dict[str, Any]:
        """
        Create relief map from DEM with shading

        Args:
            input_layer: Path to input DEM raster
            output: Path for output relief raster
            z_factor: Vertical exaggeration factor (default: 1.0)
            colors_file: Optional path to colors configuration file

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:relief
        """
        params = {
            'INPUT': input_layer,
            'Z_FACTOR': z_factor,
            'OUTPUT': output
        }

        if colors_file is not None:
            params['COLORS'] = colors_file

        result = executor.run_algorithm('qgis:relief', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:relief"
        }

    @mcp.tool()
    def ruggedness_index(
        input_layer: str,
        output: str,
        z_factor: float = 1.0
    ) -> Dict[str, Any]:
        """
        Calculate terrain ruggedness index (TRI)

        Args:
            input_layer: Path to input DEM raster
            output: Path for output ruggedness raster
            z_factor: Vertical exaggeration factor (default: 1.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:ruggednessindex
        """
        params = {
            'INPUT': input_layer,
            'Z_FACTOR': z_factor,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:ruggednessindex', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:ruggednessindex"
        }

    @mcp.tool()
    def slope(
        input_layer: str,
        output: str,
        z_factor: float = 1.0,
        as_percent: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate slope from DEM

        Args:
            input_layer: Path to input DEM raster
            output: Path for output slope raster
            z_factor: Vertical exaggeration factor (default: 1.0)
            as_percent: Output as percentage instead of degrees (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:slope
        """
        params = {
            'INPUT': input_layer,
            'Z_FACTOR': z_factor,
            'AS_PERCENT': as_percent,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:slope', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:slope"
        }
