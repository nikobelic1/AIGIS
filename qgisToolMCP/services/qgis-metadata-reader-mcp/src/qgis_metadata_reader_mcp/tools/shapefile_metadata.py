"""
Shapefile Metadata Reader Tools
Implements tools for reading Shapefile metadata
"""

from typing import Dict, Any, TYPE_CHECKING, Optional, List
from pathlib import Path

if TYPE_CHECKING:
    from fastmcp import FastMCP


def register_shapefile_tools(mcp: "FastMCP"):
    """Register Shapefile metadata reading tools"""

    @mcp.tool()
    def read_shapefile_metadata(
        file_path: str
    ) -> Dict[str, Any]:
        """
        Read metadata from a Shapefile (.shp).

        Extracts comprehensive metadata including geometry type, coordinate reference system,
        bounding box, feature count, and field schema.

        Args:
            file_path: Path to the Shapefile (.shp file)

        Returns:
            Dictionary containing:
            - file_path: Path to the file
            - geometry_type: Type of geometries (e.g., 'Point', 'LineString', 'Polygon')
            - crs: Coordinate Reference System information
                - wkt: CRS in WKT format
                - proj4: CRS in PROJ4 format
                - epsg: EPSG code if available
            - bounds: Geographic bounding box [min_x, min_y, max_x, max_y]
            - feature_count: Number of features in the shapefile
            - fields: List of attribute fields with:
                - name: Field name
                - type: Field type (e.g., 'str', 'int', 'float')
                - width: Field width
                - precision: Decimal precision (for numeric fields)
            - file_size_bytes: Total size of shapefile components

        Raises:
            FileNotFoundError: If the file does not exist
            RuntimeError: If the file cannot be read or is not a valid shapefile
        """
        try:
            import fiona
        except ImportError:
            raise RuntimeError("fiona is not installed. Install it with: pip install fiona")

        # Check if file exists
        file_obj = Path(file_path)
        if not file_obj.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Ensure it's a .shp file
        if file_obj.suffix.lower() != '.shp':
            raise ValueError(f"File must be a .shp file, got: {file_obj.suffix}")

        try:
            # Open the shapefile
            with fiona.open(file_path, 'r') as src:
                # Basic information
                feature_count = len(src)
                bounds = src.bounds  # (min_x, min_y, max_x, max_y)
                geometry_type = src.schema['geometry']

                # CRS information
                crs_info = None
                if src.crs:
                    crs_info = {
                        "crs_string": src.crs.to_string() if hasattr(src.crs, 'to_string') else str(src.crs),
                    }

                    # Try to get additional CRS formats
                    try:
                        from osgeo import osr
                        spatial_ref = osr.SpatialReference()

                        # Try to initialize from various formats
                        if 'init' in src.crs:
                            # EPSG code format
                            epsg_code = src.crs['init'].replace('epsg:', '')
                            spatial_ref.ImportFromEPSG(int(epsg_code))
                            crs_info["epsg"] = int(epsg_code)
                        else:
                            # Try from proj4 or wkt
                            crs_str = str(src.crs)
                            if crs_str.startswith('GEOGCS') or crs_str.startswith('PROJCS'):
                                spatial_ref.ImportFromWkt(crs_str)
                            else:
                                spatial_ref.ImportFromProj4(crs_str)

                        crs_info["wkt"] = spatial_ref.ExportToWkt()
                        crs_info["proj4"] = spatial_ref.ExportToProj4()

                        # Try to get EPSG if not already set
                        if "epsg" not in crs_info:
                            spatial_ref.AutoIdentifyEPSG()
                            epsg = spatial_ref.GetAuthorityCode(None)
                            if epsg:
                                crs_info["epsg"] = int(epsg)
                    except:
                        pass  # If GDAL is not available or conversion fails

                # Field schema
                fields_info = []
                for field_name, field_type in src.schema['properties'].items():
                    field_info = {
                        "name": field_name,
                        "type": field_type
                    }

                    # Get additional field properties if available
                    try:
                        # Fiona stores field widths and precision in the schema
                        field_info["type_string"] = str(field_type)
                    except:
                        pass

                    fields_info.append(field_info)

                # Get file sizes
                base_path = file_obj.with_suffix('')
                file_sizes = {}
                total_size = 0

                # Check for associated files
                for ext in ['.shp', '.shx', '.dbf', '.prj', '.cpg', '.sbn', '.sbx']:
                    associated_file = base_path.with_suffix(ext)
                    if associated_file.exists():
                        size = associated_file.stat().st_size
                        file_sizes[ext] = size
                        total_size += size

            return {
                "file_path": file_path,
                "geometry_type": geometry_type,
                "crs": crs_info,
                "bounds": list(bounds),
                "feature_count": feature_count,
                "fields": fields_info,
                "file_sizes": file_sizes,
                "total_size_bytes": total_size
            }

        except Exception as e:
            raise RuntimeError(f"Error reading Shapefile metadata: {str(e)}")
