"""
Raster Tools for QGIS Raster Tools & Creation MCP
Implements 4 raster utility tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_raster_utility_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register raster utility tools"""

    @mcp.tool()
    def rasterize(
        input_layer: str,
        output: str,
        field: str = None,
        burn: float = 1.0,
        units: int = 0,
        width: float = 1.0,
        height: float = 1.0,
        extent: str = None,
        nodata: float = 0.0,
        data_type: int = 5
    ) -> Dict[str, Any]:
        """
        Convert vector features to raster

        Args:
            input_layer: Path to input vector layer
            output: Path for output raster
            field: Field to use for raster values (optional)
            burn: Fixed value to burn if no field specified (default: 1.0)
            units: Size units - 0:Pixels, 1:Georeferenced (default: 0)
            width: Width in units (default: 1.0)
            height: Height in units (default: 1.0)
            extent: Extent (optional, uses input extent if not set)
            nodata: NoData value (default: 0.0)
            data_type: Output data type (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:rasterize
        """
        params = {
            'INPUT': input_layer,
            'BURN': burn,
            'UNITS': units,
            'WIDTH': width,
            'HEIGHT': height,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'OUTPUT': output
        }

        if field is not None:
            params['FIELD'] = field
        if extent is not None:
            params['EXTENT'] = extent

        result = executor.run_algorithm('native:rasterize', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:rasterize"
        }

    @mcp.tool()
    def fill_nodata(
        input_layer: str,
        output: str,
        band: int = 1,
        fill_value: float = 0.0
    ) -> Dict[str, Any]:
        """
        Fill NoData regions in raster using interpolation

        Args:
            input_layer: Path to input raster layer
            output: Path for output raster
            band: Band to process (default: 1)
            fill_value: Value to use for filling (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fillnodata
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'FILL_VALUE': fill_value,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fillnodata', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fillnodata"
        }

    @mcp.tool()
    def generate_xyz_tiles_directory(
        input_layer: str,
        output_directory: str,
        zoom_min: int = 12,
        zoom_max: int = 12,
        dpi: int = 96,
        background_color: str = "255,255,255",
        tile_format: int = 0,
        quality: int = 75,
        metatilesize: int = 4,
        tile_width: int = 256,
        tile_height: int = 256
    ) -> Dict[str, Any]:
        """
        Generate XYZ tiles (directory)

        Args:
            input_layer: Path to input raster layer
            output_directory: Directory for output tiles
            zoom_min: Minimum zoom level (default: 12)
            zoom_max: Maximum zoom level (default: 12)
            dpi: DPI (default: 96)
            background_color: Background color (default: "255,255,255")
            tile_format: Format - 0:PNG, 1:JPG (default: 0)
            quality: JPEG quality (default: 75)
            metatilesize: Metatile size (default: 4)
            tile_width: Tile width (default: 256)
            tile_height: Tile height (default: 256)

        Returns:
            Dictionary with output directory and status

        Algorithm ID: qgis:tilesxyzdirectory
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT_DIRECTORY': output_directory,
            'ZOOM_MIN': zoom_min,
            'ZOOM_MAX': zoom_max,
            'DPI': dpi,
            'BACKGROUND_COLOR': background_color,
            'TILE_FORMAT': tile_format,
            'QUALITY': quality,
            'METATILESIZE': metatilesize,
            'TILE_WIDTH': tile_width,
            'TILE_HEIGHT': tile_height
        }

        result = executor.run_algorithm('qgis:tilesxyzdirectory', params)
        return {
            "output_directory": result.get('OUTPUT_DIRECTORY'),
            "status": "success",
            "algorithm": "qgis:tilesxyzdirectory"
        }

    @mcp.tool()
    def generate_xyz_tiles_mbtiles(
        input_layer: str,
        output_file: str,
        zoom_min: int = 12,
        zoom_max: int = 12,
        dpi: int = 96,
        background_color: str = "255,255,255",
        tile_format: int = 0,
        quality: int = 75,
        metatilesize: int = 4
    ) -> Dict[str, Any]:
        """
        Generate XYZ tiles (MBTiles)

        Args:
            input_layer: Path to input raster layer
            output_file: Output MBTiles file path
            zoom_min: Minimum zoom level (default: 12)
            zoom_max: Maximum zoom level (default: 12)
            dpi: DPI (default: 96)
            background_color: Background color (default: "255,255,255")
            tile_format: Format - 0:PNG, 1:JPG (default: 0)
            quality: JPEG quality (default: 75)
            metatilesize: Metatile size (default: 4)

        Returns:
            Dictionary with output file and status

        Algorithm ID: qgis:tilesxyzmbtiles
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT_FILE': output_file,
            'ZOOM_MIN': zoom_min,
            'ZOOM_MAX': zoom_max,
            'DPI': dpi,
            'BACKGROUND_COLOR': background_color,
            'TILE_FORMAT': tile_format,
            'QUALITY': quality,
            'METATILESIZE': metatilesize
        }

        result = executor.run_algorithm('qgis:tilesxyzmbtiles', params)
        return {
            "output_file": result.get('OUTPUT_FILE'),
            "status": "success",
            "algorithm": "qgis:tilesxyzmbtiles"
        }
