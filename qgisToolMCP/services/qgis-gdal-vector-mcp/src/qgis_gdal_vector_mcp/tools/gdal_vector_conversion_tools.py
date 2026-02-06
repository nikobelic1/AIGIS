"""
GDAL Vector Conversion Tools
Implements 4 GDAL vector format conversion and rasterization tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_gdal_vector_conversion_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register GDAL vector conversion tools"""

    @mcp.tool()
    def gdal_convert_format(
        input_layer: str,
        output: str,
        convert_all_layers: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Convert vector format using GDAL (ogr2ogr)

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            convert_all_layers: Convert all layers in dataset (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:convertformat
        """
        params = {
            'INPUT': input_layer,
            'CONVERT_ALL_LAYERS': convert_all_layers,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:convertformat', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:convertformat"
        }

    @mcp.tool()
    def gdal_rasterize_vector(
        input_layer: str,
        output: str,
        field: str = None,
        burn: float = 0.0,
        use_z: bool = False,
        units: int = 1,
        width: float = 0.0,
        height: float = 0.0,
        extent: str = None,
        nodata: float = 0.0,
        data_type: int = 5,
        init: float = None,
        invert: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Rasterize vector layer using GDAL (create new raster)

        Args:
            input_layer: Path to input vector layer
            output: Path for output raster
            field: Attribute field to use for raster values (optional)
            burn: Fixed value to burn if no field specified (default: 0.0)
            use_z: Use Z values from geometry (default: False)
            units: Size units - 0:Pixels, 1:Georeferenced (default: 1)
            width: Width in units (default: 0.0)
            height: Height in units (default: 0.0)
            extent: Output extent (optional, uses input extent if not set)
            nodata: NoData value (default: 0.0)
            data_type: Output data type (default: 5)
            init: Pre-initialize output (optional)
            invert: Invert rasterization (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:rasterize
        """
        params = {
            'INPUT': input_layer,
            'BURN': burn,
            'USE_Z': use_z,
            'UNITS': units,
            'WIDTH': width,
            'HEIGHT': height,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'INVERT': invert,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if field:
            params['FIELD'] = field
        if extent:
            params['EXTENT'] = extent
        if init is not None:
            params['INIT'] = init

        result = executor.run_algorithm('gdal:rasterize', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:rasterize"
        }

    @mcp.tool()
    def gdal_rasterize_over(
        input_layer: str,
        input_raster: str,
        field: str = None,
        burn: float = 0.0,
        use_z: bool = False,
        add: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Rasterize vector into existing raster (modifies existing raster)

        Args:
            input_layer: Path to input vector layer
            input_raster: Path to existing raster (will be modified)
            field: Attribute field to use for raster values (optional)
            burn: Fixed value to burn if no field specified (default: 0.0)
            use_z: Use Z values from geometry (default: False)
            add: Add values instead of replacing (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with status

        Algorithm ID: gdal:rasterize_over
        """
        params = {
            'INPUT': input_layer,
            'INPUT_RASTER': input_raster,
            'BURN': burn,
            'USE_Z': use_z,
            'ADD': add,
            'OPTIONS': options
        }

        if field:
            params['FIELD'] = field

        result = executor.run_algorithm('gdal:rasterize_over', params)
        return {
            "status": "success",
            "algorithm": "gdal:rasterize_over"
        }

    @mcp.tool()
    def gdal_rasterize_over_fixed_value(
        input_layer: str,
        input_raster: str,
        burn: float = 1.0,
        add: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Rasterize vector into existing raster with fixed burn value

        Args:
            input_layer: Path to input vector layer
            input_raster: Path to existing raster (will be modified)
            burn: Fixed value to burn (default: 1.0)
            add: Add values instead of replacing (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with status

        Algorithm ID: gdal:rasterize_over_fixed_value
        """
        params = {
            'INPUT': input_layer,
            'INPUT_RASTER': input_raster,
            'BURN': burn,
            'ADD': add,
            'OPTIONS': options
        }

        result = executor.run_algorithm('gdal:rasterize_over_fixed_value', params)
        return {
            "status": "success",
            "algorithm": "gdal:rasterize_over_fixed_value"
        }
