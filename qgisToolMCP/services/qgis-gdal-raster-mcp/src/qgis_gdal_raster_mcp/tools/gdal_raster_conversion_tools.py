"""
GDAL Raster Conversion Tools
Implements 6 GDAL raster format conversion tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_gdal_raster_conversion_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register GDAL raster conversion tools"""

    @mcp.tool()
    def gdal_translate(
        input_layer: str,
        output: str,
        target_crs: str = None,
        nodata: float = None,
        copy_subdatasets: bool = False,
        data_type: int = 0,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Convert raster data between formats using GDAL translate

        Args:
            input_layer: Path to input raster
            output: Path for output raster
            target_crs: Target CRS (optional, keeps original if not set)
            nodata: NoData value (optional)
            copy_subdatasets: Copy all subdatasets (default: False)
            data_type: Output data type - 0:Use input, 1:Byte, 2:Int16, 3:UInt16, 4:UInt32, 5:Int32, 6:Float32, 7:Float64, 8:CInt16, 9:CInt32, 10:CFloat32, 11:CFloat64 (default: 0)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:translate
        """
        params = {
            'INPUT': input_layer,
            'COPY_SUBDATASETS': copy_subdatasets,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if target_crs:
            params['TARGET_CRS'] = target_crs
        if nodata is not None:
            params['NODATA'] = nodata

        result = executor.run_algorithm('gdal:translate', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:translate"
        }

    @mcp.tool()
    def gdal_rearrange_bands(
        input_layer: str,
        output: str,
        bands: str,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Rearrange raster bands by creating new raster with selected bands

        Args:
            input_layer: Path to input raster
            output: Path for output raster
            bands: Space or comma separated list of band numbers (e.g., "3 2 1" or "3,2,1")
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:rearrange_bands
        """
        params = {
            'INPUT': input_layer,
            'BANDS': bands,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:rearrange_bands', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:rearrange_bands"
        }

    @mcp.tool()
    def gdal_rgb_to_pct(
        input_layer: str,
        output: str,
        ncolors: int = 2,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Convert 24bit RGB image to 8bit paletted (pseudocolor)

        Args:
            input_layer: Path to input RGB raster
            output: Path for output raster
            ncolors: Number of colors in palette (2-256) (default: 2)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:rgbtopct
        """
        params = {
            'INPUT': input_layer,
            'NCOLORS': ncolors,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:rgbtopct', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:rgbtopct"
        }

    @mcp.tool()
    def gdal_pct_to_rgb(
        input_layer: str,
        output: str,
        band: int = 1,
        rgba: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Convert 8bit paletted image to 24bit RGB

        Args:
            input_layer: Path to input paletted raster
            output: Path for output raster
            band: Band to convert (default: 1)
            rgba: Generate RGBA 4-band output (default: False for RGB 3-band)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:pcttorgb
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'RGBA': rgba,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:pcttorgb', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:pcttorgb"
        }

    @mcp.tool()
    def gdal_polygonize(
        input_layer: str,
        output: str,
        band: int = 1,
        field: str = "DN",
        eight_connectedness: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Convert raster to polygon vector layer

        Args:
            input_layer: Path to input raster
            output: Path for output vector layer
            band: Band to polygonize (default: 1)
            field: Field name for raster values (default: "DN")
            eight_connectedness: Use 8-connectedness (default: False uses 4-connectedness)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:polygonize
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'FIELD': field,
            'EIGHT_CONNECTEDNESS': eight_connectedness,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:polygonize', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:polygonize"
        }

    @mcp.tool()
    def gdal_raster_to_xyz(
        input_layer: str,
        output: str,
        band: int = 1,
        csv: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Export raster pixel values to XYZ ASCII file

        Args:
            input_layer: Path to input raster
            output: Path for output text file
            band: Band to export (default: 1)
            csv: Generate CSV format instead of space-delimited (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:gdal2xyz
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'CSV': csv,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:gdal2xyz', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:gdal2xyz"
        }
