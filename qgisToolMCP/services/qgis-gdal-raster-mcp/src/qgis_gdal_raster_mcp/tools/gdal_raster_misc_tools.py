"""
GDAL Raster Miscellaneous Tools
Implements 10 GDAL raster utility and management tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_gdal_raster_misc_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register GDAL raster miscellaneous tools"""

    @mcp.tool()
    def gdal_build_overviews(
        input_layer: str,
        clean: bool = False,
        levels: str = "2 4 8 16",
        resampling: int = 0,
        format: int = 0
    ) -> Dict[str, Any]:
        """
        Build pyramid overviews for raster

        Args:
            input_layer: Path to input raster (will be modified)
            clean: Remove all existing overviews (default: False)
            levels: Overview levels as space-separated list (default: "2 4 8 16")
            resampling: Resampling method - 0:Nearest, 1:Average, 2:Gauss, 3:Cubic, 4:CubicSpline, 5:Lanczos, 6:Average_mp, 7:Average_magphase, 8:Mode (default: 0)
            format: Overview format - 0:Internal (GTiff), 1:External (GTiff .ovr), 2:External (ERDAS Imagine .aux) (default: 0)

        Returns:
            Dictionary with status

        Algorithm ID: gdal:overviews
        """
        params = {
            'INPUT': input_layer,
            'CLEAN': clean,
            'LEVELS': levels,
            'RESAMPLING': resampling,
            'FORMAT': format
        }

        result = executor.run_algorithm('gdal:overviews', params)
        return {
            "status": "success",
            "algorithm": "gdal:overviews"
        }

    @mcp.tool()
    def gdal_build_vrt(
        input_layers: List[str],
        output: str,
        resolution: int = 0,
        separate: bool = False,
        proj_difference: bool = False,
        add_alpha: bool = False,
        assign_crs: str = None,
        resampling: int = 0,
        src_nodata: str = "",
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Build virtual raster (VRT) from list of rasters

        Args:
            input_layers: List of input raster paths
            output: Path for output VRT file
            resolution: Resolution - 0:Average, 1:Highest, 2:Lowest (default: 0)
            separate: Place each input as separate band (default: False)
            proj_difference: Allow projection difference (default: False)
            add_alpha: Add alpha mask band (default: False)
            assign_crs: Override CRS (optional)
            resampling: Resampling method - 0:Nearest, 1:Bilinear, 2:Cubic, 3:CubicSpline, 4:Lanczos, 5:Average, 6:Mode (default: 0)
            src_nodata: Source NoData value (default: "")
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:buildvirtualraster
        """
        params = {
            'INPUT': input_layers,
            'RESOLUTION': resolution,
            'SEPARATE': separate,
            'PROJ_DIFFERENCE': proj_difference,
            'ADD_ALPHA': add_alpha,
            'RESAMPLING': resampling,
            'SRC_NODATA': src_nodata,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if assign_crs:
            params['ASSIGN_CRS'] = assign_crs

        result = executor.run_algorithm('gdal:buildvirtualraster', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:buildvirtualraster"
        }

    @mcp.tool()
    def gdal_merge(
        input_layers: List[str],
        output: str,
        nodata_input: float = None,
        nodata_output: float = None,
        separate: bool = False,
        pct: bool = False,
        data_type: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Merge multiple rasters into one

        Args:
            input_layers: List of input raster paths
            output: Path for output raster
            nodata_input: Input NoData value (optional)
            nodata_output: Output NoData value (optional)
            separate: Place each input as separate band (default: False)
            pct: Preserve color table (default: False)
            data_type: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:merge
        """
        params = {
            'INPUT': input_layers,
            'SEPARATE': separate,
            'PCT': pct,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if nodata_input is not None:
            params['NODATA_INPUT'] = nodata_input
        if nodata_output is not None:
            params['NODATA_OUTPUT'] = nodata_output

        result = executor.run_algorithm('gdal:merge', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:merge"
        }

    @mcp.tool()
    def gdal_raster_calculator(
        expression: str,
        output: str,
        input_a: str = None,
        band_a: int = None,
        input_b: str = None,
        band_b: int = None,
        input_c: str = None,
        band_c: int = None,
        input_d: str = None,
        band_d: int = None,
        input_e: str = None,
        band_e: int = None,
        input_f: str = None,
        band_f: int = None,
        nodata: float = None,
        extent: str = None,
        projwin: str = None,
        rtype: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Raster calculator using GDAL (NumPy syntax)

        Args:
            expression: Calculation formula (use A, B, C, D, E, F for inputs)
            output: Path for output raster
            input_a: Path to input raster A (optional)
            band_a: Band number for A (optional)
            input_b: Path to input raster B (optional)
            band_b: Band number for B (optional)
            input_c: Path to input raster C (optional)
            band_c: Band number for C (optional)
            input_d: Path to input raster D (optional)
            band_d: Band number for D (optional)
            input_e: Path to input raster E (optional)
            band_e: Band number for E (optional)
            input_f: Path to input raster F (optional)
            band_f: Band number for F (optional)
            nodata: Output NoData value (optional)
            extent: Output extent (optional)
            projwin: Output extent as projwin (optional)
            rtype: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:rastercalculator
        """
        params = {
            'FORMULA': expression,
            'RTYPE': rtype,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if input_a:
            params['INPUT_A'] = input_a
        if band_a is not None:
            params['BAND_A'] = band_a
        if input_b:
            params['INPUT_B'] = input_b
        if band_b is not None:
            params['BAND_B'] = band_b
        if input_c:
            params['INPUT_C'] = input_c
        if band_c is not None:
            params['BAND_C'] = band_c
        if input_d:
            params['INPUT_D'] = input_d
        if band_d is not None:
            params['BAND_D'] = band_d
        if input_e:
            params['INPUT_E'] = input_e
        if band_e is not None:
            params['BAND_E'] = band_e
        if input_f:
            params['INPUT_F'] = input_f
        if band_f is not None:
            params['BAND_F'] = band_f
        if nodata is not None:
            params['NO_DATA'] = nodata
        if extent:
            params['EXTENT'] = extent
        if projwin:
            params['PROJWIN'] = projwin

        result = executor.run_algorithm('gdal:rastercalculator', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:rastercalculator"
        }

    @mcp.tool()
    def gdal_gdalinfo(
        input_layer: str,
        min_max: bool = False,
        stats: bool = False,
        no_gcp: bool = False,
        no_metadata: bool = False
    ) -> Dict[str, Any]:
        """
        Get raster information using gdalinfo

        Args:
            input_layer: Path to input raster
            min_max: Compute min/max values (default: False)
            stats: Read and display image statistics (default: False)
            no_gcp: Suppress GCP info (default: False)
            no_metadata: Suppress metadata info (default: False)

        Returns:
            Dictionary with raster information

        Algorithm ID: gdal:gdalinfo
        """
        params = {
            'INPUT': input_layer,
            'MIN_MAX': min_max,
            'STATS': stats,
            'NO_GCP': no_gcp,
            'NO_METADATA': no_metadata
        }

        result = executor.run_algorithm('gdal:gdalinfo', params)
        return {
            "info": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:gdalinfo"
        }

    @mcp.tool()
    def gdal_retile(
        input_layer: str,
        output_directory: str,
        tile_size_x: int = 256,
        tile_size_y: int = 256,
        overlap: int = 0,
        levels: int = 1,
        source_crs: str = None,
        resampling: int = 0,
        delimiter: str = "_",
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Retile raster into smaller tiles

        Args:
            input_layer: Path to input raster
            output_directory: Output directory for tiles
            tile_size_x: Tile width in pixels (default: 256)
            tile_size_y: Tile height in pixels (default: 256)
            overlap: Overlap in pixels (default: 0)
            levels: Number of pyramid levels (default: 1)
            source_crs: Override source CRS (optional)
            resampling: Resampling method - 0:Nearest, 1:Bilinear, 2:Cubic, 3:CubicSpline, 4:Lanczos (default: 0)
            delimiter: Tile name delimiter (default: "_")
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output directory and status

        Algorithm ID: gdal:retile
        """
        params = {
            'INPUT': input_layer,
            'TILE_SIZE_X': tile_size_x,
            'TILE_SIZE_Y': tile_size_y,
            'OVERLAP': overlap,
            'LEVELS': levels,
            'RESAMPLING': resampling,
            'DELIMITER': delimiter,
            'OPTIONS': options,
            'OUTPUT': output_directory
        }

        if source_crs:
            params['SOURCE_CRS'] = source_crs

        result = executor.run_algorithm('gdal:retile', params)
        return {
            "output_directory": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:retile"
        }

    @mcp.tool()
    def gdal_tile_index(
        input_layers: List[str],
        output: str,
        field_name: str = "location",
        proj_difference: bool = False,
        absolute_path: bool = False,
        skip_different_projection: bool = False
    ) -> Dict[str, Any]:
        """
        Build tile index (vector) for raster datasets

        Args:
            input_layers: List of input raster paths
            output: Path for output vector layer
            field_name: Field name for file paths (default: "location")
            proj_difference: Allow different projections (default: False)
            absolute_path: Use absolute paths (default: False)
            skip_different_projection: Skip files with different projection (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:tileindex
        """
        params = {
            'INPUT': input_layers,
            'FIELD_NAME': field_name,
            'PROJ_DIFFERENCE': proj_difference,
            'ABSOLUTE_PATH': absolute_path,
            'SKIP_DIFFERENT_PROJECTION': skip_different_projection,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:tileindex', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:tileindex"
        }

    @mcp.tool()
    def gdal_gdal2tiles(
        input_layer: str,
        output_directory: str,
        profile: int = 0,
        zoom: str = "",
        resampling: int = 0,
        tile_size: int = 256,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Generate tiles from raster (XYZ tiles for web mapping)

        Args:
            input_layer: Path to input raster
            output_directory: Output directory for tiles
            profile: Tile profile - 0:Mercator, 1:Geodetic, 2:Raster (default: 0)
            zoom: Zoom levels (e.g., "1-5") (default: "")
            resampling: Resampling method - 0:Average, 1:Nearest, 2:Bilinear, 3:Cubic, 4:CubicSpline, 5:Lanczos, 6:Antialias (default: 0)
            tile_size: Tile size in pixels (default: 256)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output directory and status

        Algorithm ID: gdal:gdal2tiles
        """
        params = {
            'INPUT': input_layer,
            'PROFILE': profile,
            'ZOOM': zoom,
            'RESAMPLING': resampling,
            'TILE_SIZE': tile_size,
            'OPTIONS': options,
            'OUTPUT': output_directory
        }

        result = executor.run_algorithm('gdal:gdal2tiles', params)
        return {
            "output_directory": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:gdal2tiles"
        }

    @mcp.tool()
    def gdal_pansharp(
        spectral: str,
        panchromatic: str,
        output: str,
        resampling: int = 2,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Perform pansharpening on multispectral image

        Args:
            spectral: Path to spectral (lower resolution multispectral) raster
            panchromatic: Path to panchromatic (higher resolution grayscale) raster
            output: Path for output pansharpened raster
            resampling: Resampling method - 0:Nearest, 1:Average, 2:Cubic, 3:CubicSpline, 4:Lanczos (default: 2)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:pansharp
        """
        params = {
            'SPECTRAL': spectral,
            'PANCHROMATIC': panchromatic,
            'RESAMPLING': resampling,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:pansharp', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:pansharp"
        }

    @mcp.tool()
    def gdal_viewshed(
        input_layer: str,
        output: str,
        band: int = 1,
        observer_x: float = 0.0,
        observer_y: float = 0.0,
        observer_height: float = 1.0,
        target_height: float = 0.0,
        max_distance: float = 0.0,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate viewshed from observer point

        Args:
            input_layer: Path to input DEM raster
            output: Path for output raster
            band: Band to process (default: 1)
            observer_x: Observer X coordinate (default: 0.0)
            observer_y: Observer Y coordinate (default: 0.0)
            observer_height: Observer height above ground (default: 1.0)
            target_height: Target height above ground (default: 0.0)
            max_distance: Maximum visibility distance (0=unlimited) (default: 0.0)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:viewshed
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'OBSERVER_X': observer_x,
            'OBSERVER_Y': observer_y,
            'OBSERVER_HEIGHT': observer_height,
            'TARGET_HEIGHT': target_height,
            'MAX_DISTANCE': max_distance,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:viewshed', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:viewshed"
        }
