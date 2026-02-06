"""
Vector Tiles Tools for QGIS Vector Table & Selection MCP
Implements 2 vector tiles generation tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_vectortiles_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register vector tiles tools"""

    @mcp.tool()
    def write_vector_tiles_mbtiles(
        input_layers: List[str],
        output: str,
        min_zoom: int = 0,
        max_zoom: int = 14,
        extent: str = None
    ) -> Dict[str, Any]:
        """
        Write vector tiles to MBTiles file

        Args:
            input_layers: List of paths to input vector layers
            output: Path for output MBTiles file
            min_zoom: Minimum zoom level (default: 0)
            max_zoom: Maximum zoom level (default: 14)
            extent: Optional extent string (xmin,xmax,ymin,ymax)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:writevectortiles_mbtiles
        """
        params = {
            'INPUT': input_layers,
            'MIN_ZOOM': min_zoom,
            'MAX_ZOOM': max_zoom,
            'OUTPUT': output
        }

        if extent is not None:
            params['EXTENT'] = extent

        result = executor.run_algorithm('native:writevectortiles_mbtiles', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:writevectortiles_mbtiles"
        }

    @mcp.tool()
    def write_vector_tiles_xyz(
        input_layers: List[str],
        output_dir: str,
        min_zoom: int = 0,
        max_zoom: int = 14,
        extent: str = None
    ) -> Dict[str, Any]:
        """
        Write vector tiles to XYZ directory structure

        Args:
            input_layers: List of paths to input vector layers
            output_dir: Directory for output tiles (XYZ structure)
            min_zoom: Minimum zoom level (default: 0)
            max_zoom: Maximum zoom level (default: 14)
            extent: Optional extent string (xmin,xmax,ymin,ymax)

        Returns:
            Dictionary with output directory and status

        Algorithm ID: native:writevectortiles_xyz
        """
        params = {
            'INPUT': input_layers,
            'MIN_ZOOM': min_zoom,
            'MAX_ZOOM': max_zoom,
            'OUTPUT_DIRECTORY': output_dir
        }

        if extent is not None:
            params['EXTENT'] = extent

        result = executor.run_algorithm('native:writevectortiles_xyz', params)
        return {
            "output": result.get('OUTPUT_DIRECTORY'),
            "status": "success",
            "algorithm": "native:writevectortiles_xyz"
        }
