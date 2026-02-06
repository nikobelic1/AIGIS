"""
GDAL Raster Extraction Tools
Implements 4 GDAL raster extraction and clipping tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_gdal_raster_extraction_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register GDAL raster extraction tools"""

    @mcp.tool()
    def gdal_clip_raster_by_extent(
        input_layer: str,
        output: str,
        extent: str,
        nodata: float = None,
        data_type: int = 0,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Clip raster by extent

        Args:
            input_layer: Path to input raster
            output: Path for output raster
            extent: Clipping extent in format "xmin,xmax,ymin,ymax[,crs]"
            nodata: NoData value (optional)
            data_type: Output data type - 0:Use input, 1:Byte, 2:Int16, 3:UInt16, 4:UInt32, 5:Int32, 6:Float32, 7:Float64 (default: 0)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:cliprasterbyextent
        """
        params = {
            'INPUT': input_layer,
            'PROJWIN': extent,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if nodata is not None:
            params['NODATA'] = nodata

        result = executor.run_algorithm('gdal:cliprasterbyextent', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:cliprasterbyextent"
        }

    @mcp.tool()
    def gdal_clip_raster_by_mask_layer(
        input_layer: str,
        mask: str,
        output: str,
        source_crs: str = None,
        target_crs: str = None,
        target_extent: str = None,
        nodata: float = None,
        alpha_band: bool = False,
        crop_to_cutline: bool = True,
        keep_resolution: bool = False,
        set_resolution: bool = False,
        x_resolution: float = None,
        y_resolution: float = None,
        multithreading: bool = False,
        data_type: int = 0,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Clip raster by mask layer (vector polygon)

        Args:
            input_layer: Path to input raster
            mask: Path to mask vector layer
            output: Path for output raster
            source_crs: Override source CRS (optional)
            target_crs: Target CRS for reprojection (optional)
            target_extent: Target extent (optional)
            nodata: NoData value (optional)
            alpha_band: Create alpha band (default: False)
            crop_to_cutline: Crop output to cutline extent (default: True)
            keep_resolution: Keep resolution of input raster (default: False)
            set_resolution: Set output resolution (default: False)
            x_resolution: X resolution (optional)
            y_resolution: Y resolution (optional)
            multithreading: Use multithreading (default: False)
            data_type: Output data type (default: 0)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:cliprasterbymasklayer
        """
        params = {
            'INPUT': input_layer,
            'MASK': mask,
            'ALPHA_BAND': alpha_band,
            'CROP_TO_CUTLINE': crop_to_cutline,
            'KEEP_RESOLUTION': keep_resolution,
            'SET_RESOLUTION': set_resolution,
            'MULTITHREADING': multithreading,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if source_crs:
            params['SOURCE_CRS'] = source_crs
        if target_crs:
            params['TARGET_CRS'] = target_crs
        if target_extent:
            params['TARGET_EXTENT'] = target_extent
        if nodata is not None:
            params['NODATA'] = nodata
        if x_resolution is not None:
            params['X_RESOLUTION'] = x_resolution
        if y_resolution is not None:
            params['Y_RESOLUTION'] = y_resolution

        result = executor.run_algorithm('gdal:cliprasterbymasklayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:cliprasterbymasklayer"
        }

    @mcp.tool()
    def gdal_contour(
        input_layer: str,
        output: str,
        band: int = 1,
        interval: float = 10.0,
        offset: float = 0.0,
        field_name: str = "ELEV",
        create_3d: bool = False,
        ignore_nodata: bool = False,
        nodata: float = None,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Extract contour lines from DEM

        Args:
            input_layer: Path to input DEM raster
            output: Path for output vector layer
            band: Band to process (default: 1)
            interval: Contour interval (default: 10.0)
            offset: Offset from zero (default: 0.0)
            field_name: Field name for elevation values (default: "ELEV")
            create_3d: Create 3D contours (default: False)
            ignore_nodata: Ignore NoData values (default: False)
            nodata: NoData value (optional)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:contour
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'INTERVAL': interval,
            'OFFSET': offset,
            'FIELD_NAME': field_name,
            'CREATE_3D': create_3d,
            'IGNORE_NODATA': ignore_nodata,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if nodata is not None:
            params['NODATA'] = nodata

        result = executor.run_algorithm('gdal:contour', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:contour"
        }

    @mcp.tool()
    def gdal_contour_polygon(
        input_layer: str,
        output: str,
        band: int = 1,
        interval: float = 10.0,
        offset: float = 0.0,
        field_name_min: str = "ELEV_MIN",
        field_name_max: str = "ELEV_MAX",
        create_3d: bool = False,
        ignore_nodata: bool = False,
        nodata: float = None,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Extract contour polygons from DEM

        Args:
            input_layer: Path to input DEM raster
            output: Path for output vector layer
            band: Band to process (default: 1)
            interval: Contour interval (default: 10.0)
            offset: Offset from zero (default: 0.0)
            field_name_min: Field name for minimum elevation (default: "ELEV_MIN")
            field_name_max: Field name for maximum elevation (default: "ELEV_MAX")
            create_3d: Create 3D polygons (default: False)
            ignore_nodata: Ignore NoData values (default: False)
            nodata: NoData value (optional)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:contour_polygon
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'INTERVAL': interval,
            'OFFSET': offset,
            'FIELD_NAME_MIN': field_name_min,
            'FIELD_NAME_MAX': field_name_max,
            'CREATE_3D': create_3d,
            'IGNORE_NODATA': ignore_nodata,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if nodata is not None:
            params['NODATA'] = nodata

        result = executor.run_algorithm('gdal:contour_polygon', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:contour_polygon"
        }
