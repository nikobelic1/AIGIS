"""
Point Creation Tools for QGIS Vector General & Creation MCP
Implements 11 point generation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_point_creation_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register point creation tools"""

    @mcp.tool()
    def create_points_layer_from_table(
        input_table: str,
        xfield: str,
        yfield: str,
        output: str,
        zfield: str = None,
        mfield: str = None,
        target_crs: str = None
    ) -> Dict[str, Any]:
        """
        Create point layer from table with X,Y coordinates

        Args:
            input_table: Path to input table layer
            xfield: Field containing X coordinates
            yfield: Field containing Y coordinates
            output: Path for output point layer
            zfield: Optional field containing Z values
            mfield: Optional field containing M values
            target_crs: Optional target CRS (e.g., "EPSG:4326")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createpointslayerfromtable
        """
        params = {
            'INPUT': input_table,
            'XFIELD': xfield,
            'YFIELD': yfield,
            'OUTPUT': output
        }

        if zfield is not None:
            params['ZFIELD'] = zfield
        if mfield is not None:
            params['MFIELD'] = mfield
        if target_crs is not None:
            params['TARGET_CRS'] = target_crs

        result = executor.run_algorithm('native:createpointslayerfromtable', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createpointslayerfromtable"
        }

    @mcp.tool()
    def random_points_in_extent(
        extent: str,
        points_number: int,
        output: str,
        min_distance: float = 0.0,
        target_crs: str = None
    ) -> Dict[str, Any]:
        """
        Create random points within specified extent

        Args:
            extent: Extent string (xmin,xmax,ymin,ymax) or layer path
            points_number: Number of points to generate
            output: Path for output point layer
            min_distance: Minimum distance between points (default: 0.0)
            target_crs: Optional target CRS (e.g., "EPSG:4326")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:randompointsinextent
        """
        params = {
            'EXTENT': extent,
            'POINTS_NUMBER': points_number,
            'MIN_DISTANCE': min_distance,
            'OUTPUT': output
        }

        if target_crs is not None:
            params['TARGET_CRS'] = target_crs

        result = executor.run_algorithm('native:randompointsinextent', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:randompointsinextent"
        }

    @mcp.tool()
    def random_points_in_layer_bounds(
        input_layer: str,
        points_number: int,
        output: str,
        min_distance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create random points within layer bounds

        Args:
            input_layer: Path to input layer (defines bounds)
            points_number: Number of points to generate
            output: Path for output point layer
            min_distance: Minimum distance between points (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:randompointsinlayerbounds
        """
        params = {
            'INPUT': input_layer,
            'POINTS_NUMBER': points_number,
            'MIN_DISTANCE': min_distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:randompointsinlayerbounds', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:randompointsinlayerbounds"
        }

    @mcp.tool()
    def random_points_in_polygons(
        input_layer: str,
        points_number: int,
        output: str,
        min_distance: float = 0.0,
        strategy: int = 0
    ) -> Dict[str, Any]:
        """
        Create random points inside polygons

        Args:
            input_layer: Path to input polygon layer
            points_number: Number of points per polygon or total
            output: Path for output point layer
            min_distance: Minimum distance between points (default: 0.0)
            strategy: Point count strategy - 0:Points count, 1:Points density (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:randompointsinpolygons
        """
        params = {
            'INPUT': input_layer,
            'POINTS_NUMBER': points_number,
            'MIN_DISTANCE': min_distance,
            'STRATEGY': strategy,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:randompointsinpolygons', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:randompointsinpolygons"
        }

    @mcp.tool()
    def random_points_inside_polygons(
        input_layer: str,
        points_number: int,
        output: str,
        min_distance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create random points inside polygons (alternative implementation)

        Args:
            input_layer: Path to input polygon layer
            points_number: Number of points to generate per polygon
            output: Path for output point layer
            min_distance: Minimum distance between points (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:randompointsinsidepolygons
        """
        params = {
            'INPUT': input_layer,
            'POINTS_NUMBER': points_number,
            'MIN_DISTANCE': min_distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:randompointsinsidepolygons', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:randompointsinsidepolygons"
        }

    @mcp.tool()
    def random_points_on_lines(
        input_layer: str,
        points_number: int,
        output: str,
        min_distance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create random points along lines

        Args:
            input_layer: Path to input line layer
            points_number: Number of points to generate per line
            output: Path for output point layer
            min_distance: Minimum distance between points (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:randompointsonlines
        """
        params = {
            'INPUT': input_layer,
            'POINTS_NUMBER': points_number,
            'MIN_DISTANCE': min_distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:randompointsonlines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:randompointsonlines"
        }

    @mcp.tool()
    def random_points_along_line(
        input_layer: str,
        points_number: int,
        output: str,
        min_distance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create random points along lines (alternative implementation)

        Args:
            input_layer: Path to input line layer
            points_number: Number of points to generate
            output: Path for output point layer
            min_distance: Minimum distance between points (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:qgisrandompointsalongline
        """
        params = {
            'INPUT': input_layer,
            'POINTS_NUMBER': points_number,
            'MIN_DISTANCE': min_distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:qgisrandompointsalongline', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:qgisrandompointsalongline"
        }

    @mcp.tool()
    def regular_points(
        extent: str,
        spacing: float,
        output: str,
        inset: float = 0.0,
        randomize: bool = False,
        target_crs: str = None
    ) -> Dict[str, Any]:
        """
        Create regular grid of points

        Args:
            extent: Extent string (xmin,xmax,ymin,ymax) or layer path
            spacing: Point spacing distance
            output: Path for output point layer
            inset: Inset distance from extent (default: 0.0)
            randomize: Apply random offset to points (default: False)
            target_crs: Optional target CRS (e.g., "EPSG:4326")

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:regularpoints
        """
        params = {
            'EXTENT': extent,
            'SPACING': spacing,
            'INSET': inset,
            'RANDOMIZE': randomize,
            'OUTPUT': output
        }

        if target_crs is not None:
            params['CRS'] = target_crs

        result = executor.run_algorithm('qgis:regularpoints', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:regularpoints"
        }

    @mcp.tool()
    def pixels_to_points(
        input_raster: str,
        band: int,
        output: str,
        field_name: str = "VALUE"
    ) -> Dict[str, Any]:
        """
        Create point for each pixel in raster

        Args:
            input_raster: Path to input raster layer
            band: Raster band to process
            output: Path for output point layer
            field_name: Name for value field (default: "VALUE")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:pixelstopoints
        """
        params = {
            'INPUT_RASTER': input_raster,
            'RASTER_BAND': band,
            'FIELD_NAME': field_name,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:pixelstopoints', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:pixelstopoints"
        }

    @mcp.tool()
    def generate_points_pixel_centroids_along_line(
        input_raster: str,
        input_vector: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Generate points at pixel centroids along line

        Args:
            input_raster: Path to input raster layer
            input_vector: Path to input line layer
            output: Path for output point layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:generatepointspixelcentroidsalongline
        """
        params = {
            'INPUT_RASTER': input_raster,
            'INPUT_VECTOR': input_vector,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:generatepointspixelcentroidsalongline', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:generatepointspixelcentroidsalongline"
        }

    @mcp.tool()
    def generate_points_pixel_centroids_inside_polygons(
        input_raster: str,
        input_vector: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Generate points at pixel centroids inside polygons

        Args:
            input_raster: Path to input raster layer
            input_vector: Path to input polygon layer
            output: Path for output point layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:generatepointspixelcentroidsinsidepolygons
        """
        params = {
            'INPUT_RASTER': input_raster,
            'INPUT_VECTOR': input_vector,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:generatepointspixelcentroidsinsidepolygons', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:generatepointspixelcentroidsinsidepolygons"
        }
