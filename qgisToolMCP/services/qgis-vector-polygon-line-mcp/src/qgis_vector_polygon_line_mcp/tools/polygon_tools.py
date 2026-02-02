"""
Polygon Tools for QGIS Vector Polygon & Line MCP
Implements 4 polygon operation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_polygon_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register polygon operation tools"""

    @mcp.tool()
    def delete_holes(
        input_layer: str,
        output: str,
        min_area: float = 0.0
    ) -> Dict[str, Any]:
        """
        Remove holes from polygon geometries

        Args:
            input_layer: Path to input polygon layer
            output: Path for output layer
            min_area: Minimum hole area to remove (0 = remove all) (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:deleteholes
        """
        params = {
            'INPUT': input_layer,
            'MIN_AREA': min_area,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:deleteholes', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:deleteholes"
        }

    @mcp.tool()
    def eliminate_selected_polygons(
        input_layer: str,
        output: str,
        mode: int = 0
    ) -> Dict[str, Any]:
        """
        Eliminate selected polygons by merging with neighboring features

        Args:
            input_layer: Path to input polygon layer
            output: Path for output layer
            mode: Merge mode - 0:Largest area, 1:Smallest area, 2:Largest common boundary (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:eliminateselectedpolygons
        """
        params = {
            'INPUT': input_layer,
            'MODE': mode,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:eliminateselectedpolygons', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:eliminateselectedpolygons"
        }

    @mcp.tool()
    def keep_n_biggest_parts(
        input_layer: str,
        output: str,
        to_keep: int = 1
    ) -> Dict[str, Any]:
        """
        Keep only N largest parts of multipart geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            to_keep: Number of largest parts to keep (default: 1)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:keepnbiggestparts
        """
        params = {
            'INPUT': input_layer,
            'TO_KEEP': to_keep,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:keepnbiggestparts', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:keepnbiggestparts"
        }

    @mcp.tool()
    def polygonize(
        input_layer: str,
        output: str,
        keep_fields: bool = False
    ) -> Dict[str, Any]:
        """
        Create polygons from lines (must form closed areas)

        Args:
            input_layer: Path to input line layer
            output: Path for output polygon layer
            keep_fields: Keep input layer attributes (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:polygonize
        """
        params = {
            'INPUT': input_layer,
            'KEEP_FIELDS': keep_fields,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:polygonize', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:polygonize"
        }
