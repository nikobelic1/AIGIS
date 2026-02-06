"""
TIFF Metadata Reader Tools
Implements tools for reading TIFF/GeoTIFF metadata
"""

from typing import Dict, Any, TYPE_CHECKING, Optional, List
from pathlib import Path

if TYPE_CHECKING:
    from fastmcp import FastMCP


def register_tiff_tools(mcp: "FastMCP"):
    """Register TIFF metadata reading tools"""

    @mcp.tool()
    def read_tiff_metadata(
        file_path: str
    ) -> Dict[str, Any]:
        """
        Read metadata from a TIFF or GeoTIFF file.

        Extracts comprehensive metadata including dimensions, coordinate reference system,
        geotransform information, data types, and band statistics.

        Args:
            file_path: Path to the TIFF or GeoTIFF file

        Returns:
            Dictionary containing:
            - width: Number of columns/pixels in width
            - height: Number of rows/pixels in height
            - bands: Number of bands in the raster
            - crs: Coordinate Reference System (WKT format)
            - crs_proj4: Coordinate Reference System (PROJ4 format)
            - geotransform: 6-element geotransform array [origin_x, pixel_width, rotation_x, origin_y, rotation_y, pixel_height]
            - bounds: Geographic bounds [min_x, min_y, max_x, max_y]
            - nodata_value: NoData value for each band
            - data_type: Data type for each band (e.g., 'Byte', 'Float32')
            - band_statistics: Min, max, mean, std dev for each band (if available)
            - metadata: Additional file-level metadata

        Raises:
            FileNotFoundError: If the file does not exist
            RuntimeError: If the file cannot be opened or is not a valid TIFF
        """
        try:
            from osgeo import gdal
            gdal.UseExceptions()
        except ImportError:
            raise RuntimeError("GDAL is not installed. Install it with: pip install gdal")

        # Check if file exists
        if not Path(file_path).exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            # Open the dataset
            dataset = gdal.Open(file_path, gdal.GA_ReadOnly)
            if dataset is None:
                raise RuntimeError(f"Failed to open file: {file_path}")

            # Basic information
            width = dataset.RasterXSize
            height = dataset.RasterYSize
            bands = dataset.RasterCount

            # Get CRS information
            crs_wkt = dataset.GetProjection()
            spatial_ref = None
            crs_proj4 = None
            if crs_wkt:
                from osgeo import osr
                spatial_ref = osr.SpatialReference()
                spatial_ref.ImportFromWkt(crs_wkt)
                crs_proj4 = spatial_ref.ExportToProj4()

            # Get geotransform
            geotransform = dataset.GetGeoTransform()

            # Calculate bounds
            bounds = None
            if geotransform:
                min_x = geotransform[0]
                max_x = geotransform[0] + width * geotransform[1]
                max_y = geotransform[3]
                min_y = geotransform[3] + height * geotransform[5]
                bounds = [min_x, min_y, max_x, max_y]

            # Get band information
            band_info = []
            for i in range(1, bands + 1):
                band = dataset.GetRasterBand(i)

                # Get band data type
                data_type = gdal.GetDataTypeName(band.DataType)

                # Get NoData value
                nodata = band.GetNoDataValue()

                # Get statistics if available (without forcing computation)
                stats = None
                try:
                    stats_values = band.GetStatistics(False, False)
                    if stats_values:
                        stats = {
                            "min": stats_values[0],
                            "max": stats_values[1],
                            "mean": stats_values[2],
                            "std_dev": stats_values[3]
                        }
                except:
                    stats = None

                # Get band metadata
                band_metadata = band.GetMetadata()

                band_info.append({
                    "band_number": i,
                    "data_type": data_type,
                    "nodata_value": nodata,
                    "statistics": stats,
                    "metadata": band_metadata if band_metadata else None
                })

            # Get file-level metadata
            file_metadata = dataset.GetMetadata()

            # Close dataset
            dataset = None

            return {
                "file_path": file_path,
                "width": width,
                "height": height,
                "bands": bands,
                "crs_wkt": crs_wkt if crs_wkt else None,
                "crs_proj4": crs_proj4 if crs_proj4 else None,
                "geotransform": list(geotransform) if geotransform else None,
                "bounds": bounds,
                "band_info": band_info,
                "file_metadata": file_metadata if file_metadata else None
            }

        except Exception as e:
            raise RuntimeError(f"Error reading TIFF metadata: {str(e)}")
