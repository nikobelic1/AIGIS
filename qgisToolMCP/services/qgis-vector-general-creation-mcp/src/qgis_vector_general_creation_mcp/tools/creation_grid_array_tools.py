"""
Grid and Array Creation Tools for QGIS Vector General & Creation MCP
Implements 5 grid, array, and geometry creation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_grid_array_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register grid and array creation tools"""

    @mcp.tool()
    def create_grid(
        extent: str,
        output: str,
        type: int = 2,
        hspacing: float = 1.0,
        vspacing: float = 1.0,
        hoverlay: float = 0.0,
        voverlay: float = 0.0,
        target_crs: str = None
    ) -> Dict[str, Any]:
        """
        Create vector grid over specified extent

        Args:
            extent: Extent string (xmin,xmax,ymin,ymax) or layer path
            output: Path for output grid layer
            type: Grid type - 0:Point, 1:Line, 2:Rectangle, 3:Diamond, 4:Hexagon (default: 2)
            hspacing: Horizontal spacing (default: 1.0)
            vspacing: Vertical spacing (default: 1.0)
            hoverlay: Horizontal overlay (default: 0.0)
            voverlay: Vertical overlay (default: 0.0)
            target_crs: Optional target CRS (e.g., "EPSG:4326")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:creategrid
        """
        params = {
            'EXTENT': extent,
            'TYPE': type,
            'HSPACING': hspacing,
            'VSPACING': vspacing,
            'HOVERLAY': hoverlay,
            'VOVERLAY': voverlay,
            'OUTPUT': output
        }

        if target_crs is not None:
            params['CRS'] = target_crs

        result = executor.run_algorithm('native:creategrid', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:creategrid"
        }

    @mcp.tool()
    def array_offset_lines(
        input_layer: str,
        count: int,
        offset: float,
        output: str,
        segments: int = 8,
        join_style: int = 0,
        miter_limit: float = 2.0
    ) -> Dict[str, Any]:
        """
        Create offset line array (parallel lines)

        Args:
            input_layer: Path to input line layer
            count: Number of offset copies
            offset: Offset distance between lines
            output: Path for output layer
            segments: Number of segments for rounded joins (default: 8)
            join_style: Join style - 0:Round, 1:Miter, 2:Bevel (default: 0)
            miter_limit: Miter ratio limit (default: 2.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:arrayoffsetlines
        """
        params = {
            'INPUT': input_layer,
            'COUNT': count,
            'OFFSET': offset,
            'SEGMENTS': segments,
            'JOIN_STYLE': join_style,
            'MITER_LIMIT': miter_limit,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:arrayoffsetlines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:arrayoffsetlines"
        }

    @mcp.tool()
    def array_translated_features(
        input_layer: str,
        count: int,
        delta_x: float,
        delta_y: float,
        output: str,
        delta_z: float = 0.0,
        delta_m: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create array of translated (moved) feature copies

        Args:
            input_layer: Path to input vector layer
            count: Number of translated copies
            delta_x: X offset for each copy
            delta_y: Y offset for each copy
            output: Path for output layer
            delta_z: Z offset for each copy (default: 0.0)
            delta_m: M offset for each copy (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:arraytranslatedfeatures
        """
        params = {
            'INPUT': input_layer,
            'COUNT': count,
            'DELTA_X': delta_x,
            'DELTA_Y': delta_y,
            'DELTA_Z': delta_z,
            'DELTA_M': delta_m,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:arraytranslatedfeatures', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:arraytranslatedfeatures"
        }

    @mcp.tool()
    def pixels_to_polygons(
        input_raster: str,
        band: int,
        output: str,
        field_name: str = "VALUE"
    ) -> Dict[str, Any]:
        """
        Create polygon for each pixel in raster

        Args:
            input_raster: Path to input raster layer
            band: Raster band to process
            output: Path for output polygon layer
            field_name: Name for value field (default: "VALUE")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:pixelstopolygons
        """
        params = {
            'INPUT_RASTER': input_raster,
            'RASTER_BAND': band,
            'FIELD_NAME': field_name,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:pixelstopolygons', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:pixelstopolygons"
        }

    @mcp.tool()
    def points_to_path(
        input_layer: str,
        output: str,
        close_path: bool = False,
        order_field: str = None,
        group_field: str = None,
        date_format: str = None
    ) -> Dict[str, Any]:
        """
        Convert points to path (line) by connecting them in order

        Args:
            input_layer: Path to input point layer
            output: Path for output line layer
            close_path: Create closed paths (default: False)
            order_field: Field to order points by (optional)
            group_field: Field to group points by (optional)
            date_format: Date format if order field is date (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:pointstopath
        """
        params = {
            'INPUT': input_layer,
            'CLOSE_PATH': close_path,
            'OUTPUT': output
        }

        if order_field is not None:
            params['ORDER_FIELD'] = order_field
        if group_field is not None:
            params['GROUP_FIELD'] = group_field
        if date_format is not None:
            params['DATE_FORMAT'] = date_format

        result = executor.run_algorithm('native:pointstopath', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:pointstopath"
        }
