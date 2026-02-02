"""
GDAL Raster Projection Tools
Implements 3 GDAL raster projection and CRS tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_gdal_raster_projection_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register GDAL raster projection tools"""

    @mcp.tool()
    def gdal_assign_projection(
        input_layer: str,
        crs: str
    ) -> Dict[str, Any]:
        """
        Assign projection to raster (without reprojection)

        Args:
            input_layer: Path to input raster (will be modified in-place)
            crs: Target CRS authority ID (e.g., "EPSG:4326")

        Returns:
            Dictionary with status

        Algorithm ID: gdal:assignprojection
        """
        params = {
            'INPUT': input_layer,
            'CRS': crs
        }

        result = executor.run_algorithm('gdal:assignprojection', params)
        return {
            "status": "success",
            "algorithm": "gdal:assignprojection"
        }

    @mcp.tool()
    def gdal_extract_projection(
        input_layer: str
    ) -> Dict[str, Any]:
        """
        Extract projection from raster

        Args:
            input_layer: Path to input raster

        Returns:
            Dictionary with CRS information

        Algorithm ID: gdal:extractprojection
        """
        params = {
            'INPUT': input_layer
        }

        result = executor.run_algorithm('gdal:extractprojection', params)
        return {
            "crs": result.get('CRS'),
            "proj_string": result.get('PROJ_STRING'),
            "status": "success",
            "algorithm": "gdal:extractprojection"
        }

    @mcp.tool()
    def gdal_warp_reproject(
        input_layer: str,
        output: str,
        source_crs: str = None,
        target_crs: str = None,
        resampling: int = 0,
        nodata: float = None,
        target_resolution: float = None,
        target_extent: str = None,
        target_extent_crs: str = None,
        multithreading: bool = False,
        data_type: int = 0,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Warp (reproject) raster to different CRS

        Args:
            input_layer: Path to input raster
            output: Path for output raster
            source_crs: Override source CRS (optional)
            target_crs: Target CRS (optional, keeps original if not set)
            resampling: Resampling method - 0:Nearest, 1:Bilinear, 2:Cubic, 3:CubicSpline, 4:Lanczos, 5:Average, 6:Mode, 7:Max, 8:Min, 9:Median, 10:Q1, 11:Q3 (default: 0)
            nodata: NoData value (optional)
            target_resolution: Target resolution (optional)
            target_extent: Target extent in format "xmin,xmax,ymin,ymax" (optional)
            target_extent_crs: CRS of target extent (optional)
            multithreading: Use multithreading (default: False)
            data_type: Output data type - 0:Use input, 1:Byte, 2:Int16, 3:UInt16, 4:UInt32, 5:Int32, 6:Float32, 7:Float64 (default: 0)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:warpreproject
        """
        params = {
            'INPUT': input_layer,
            'RESAMPLING': resampling,
            'MULTITHREADING': multithreading,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if source_crs:
            params['SOURCE_CRS'] = source_crs
        if target_crs:
            params['TARGET_CRS'] = target_crs
        if nodata is not None:
            params['NODATA'] = nodata
        if target_resolution is not None:
            params['TARGET_RESOLUTION'] = target_resolution
        if target_extent:
            params['TARGET_EXTENT'] = target_extent
        if target_extent_crs:
            params['TARGET_EXTENT_CRS'] = target_extent_crs

        result = executor.run_algorithm('gdal:warpreproject', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:warpreproject"
        }
