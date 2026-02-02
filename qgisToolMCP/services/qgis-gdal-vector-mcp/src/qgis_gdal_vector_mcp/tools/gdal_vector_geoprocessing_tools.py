"""
GDAL Vector Geoprocessing Tools
Implements 7 GDAL vector geometry processing tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_gdal_vector_geoprocessing_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register GDAL vector geoprocessing tools"""

    @mcp.tool()
    def gdal_buffer_vectors(
        input_layer: str,
        output: str,
        distance: float = 10.0,
        geometry: str = "geometry",
        dissolve: bool = False,
        explode_collections: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create buffer around vector features using GDAL

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            distance: Buffer distance in layer units (default: 10.0)
            geometry: Geometry column name (default: "geometry")
            dissolve: Dissolve result geometries (default: False)
            explode_collections: Explode geometry collections (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:buffervectors
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'GEOMETRY': geometry,
            'DISSOLVE': dissolve,
            'EXPLODE_COLLECTIONS': explode_collections,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:buffervectors', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:buffervectors"
        }

    @mcp.tool()
    def gdal_clip_vector_by_extent(
        input_layer: str,
        output: str,
        extent: str,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Clip vector layer by extent using GDAL

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            extent: Clipping extent in format "xmin,xmax,ymin,ymax[,crs]"
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:clipvectorbyextent
        """
        params = {
            'INPUT': input_layer,
            'EXTENT': extent,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:clipvectorbyextent', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:clipvectorbyextent"
        }

    @mcp.tool()
    def gdal_clip_vector_by_polygon(
        input_layer: str,
        mask: str,
        output: str,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Clip vector layer by mask polygon using GDAL

        Args:
            input_layer: Path to input vector layer
            mask: Path to mask polygon layer
            output: Path for output layer
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:clipvectorbypolygon
        """
        params = {
            'INPUT': input_layer,
            'MASK': mask,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:clipvectorbypolygon', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:clipvectorbypolygon"
        }

    @mcp.tool()
    def gdal_dissolve_vector(
        input_layer: str,
        output: str,
        field: str = None,
        geometry: str = "geometry",
        explode_collections: bool = False,
        keep_attributes: bool = False,
        count_features: bool = False,
        compute_area: bool = False,
        compute_statistics: bool = False,
        statistics_attribute: str = None,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Dissolve vector features using GDAL

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            field: Dissolve field (optional, dissolves all if not set)
            geometry: Geometry column name (default: "geometry")
            explode_collections: Explode geometry collections (default: False)
            keep_attributes: Keep all attributes (default: False)
            count_features: Count dissolved features (default: False)
            compute_area: Compute area and perimeter (default: False)
            compute_statistics: Compute statistics (default: False)
            statistics_attribute: Attribute for statistics (optional)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:dissolve
        """
        params = {
            'INPUT': input_layer,
            'GEOMETRY': geometry,
            'EXPLODE_COLLECTIONS': explode_collections,
            'KEEP_ATTRIBUTES': keep_attributes,
            'COUNT_FEATURES': count_features,
            'COMPUTE_AREA': compute_area,
            'COMPUTE_STATISTICS': compute_statistics,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if field:
            params['FIELD'] = field
        if statistics_attribute:
            params['STATISTICS_ATTRIBUTE'] = statistics_attribute

        result = executor.run_algorithm('gdal:dissolve', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:dissolve"
        }

    @mcp.tool()
    def gdal_offset_curve(
        input_layer: str,
        output: str,
        distance: float = 10.0,
        geometry: str = "geometry",
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create offset lines (parallel lines) using GDAL

        Args:
            input_layer: Path to input line layer
            output: Path for output layer
            distance: Offset distance in layer units (default: 10.0)
            geometry: Geometry column name (default: "geometry")
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:offsetcurve
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'GEOMETRY': geometry,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:offsetcurve', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:offsetcurve"
        }

    @mcp.tool()
    def gdal_one_side_buffer(
        input_layer: str,
        output: str,
        distance: float = 10.0,
        buffer_side: int = 0,
        geometry: str = "geometry",
        dissolve: bool = False,
        explode_collections: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create one-sided buffer along line geometries using GDAL

        Args:
            input_layer: Path to input line layer
            output: Path for output layer
            distance: Buffer distance in layer units (default: 10.0)
            buffer_side: Side - 0:Right, 1:Left (default: 0)
            geometry: Geometry column name (default: "geometry")
            dissolve: Dissolve result geometries (default: False)
            explode_collections: Explode geometry collections (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:onesidebuffer
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'BUFFER_SIDE': buffer_side,
            'GEOMETRY': geometry,
            'DISSOLVE': dissolve,
            'EXPLODE_COLLECTIONS': explode_collections,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:onesidebuffer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:onesidebuffer"
        }

    @mcp.tool()
    def gdal_points_along_lines(
        input_layer: str,
        output: str,
        distance: float = 1.0,
        geometry: str = "geometry",
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create points at regular intervals along line geometries using GDAL

        Args:
            input_layer: Path to input line layer
            output: Path for output point layer
            distance: Distance between points (default: 1.0)
            geometry: Geometry column name (default: "geometry")
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:pointsalonglines
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'GEOMETRY': geometry,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:pointsalonglines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:pointsalonglines"
        }
