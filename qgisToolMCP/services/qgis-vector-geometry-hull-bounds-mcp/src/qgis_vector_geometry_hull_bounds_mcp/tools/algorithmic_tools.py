"""
Algorithmic Geometry Tools for QGIS Vector Geometry Hull & Bounds MCP
Implements 4 computational geometry tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_algorithmic_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register algorithmic geometry tools"""

    @mcp.tool()
    def voronoi_polygons(
        input_layer: str,
        output: str,
        buffer: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create Voronoi polygons from point features

        Args:
            input_layer: Path to input point layer
            output: Path for output polygon layer
            buffer: Buffer region around diagram (% of extent) (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:voronoipolygons
        """
        params = {
            'INPUT': input_layer,
            'BUFFER': buffer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:voronoipolygons', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:voronoipolygons"
        }

    @mcp.tool()
    def delaunay_triangulation(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Create Delaunay triangulation from point features

        Args:
            input_layer: Path to input point layer
            output: Path for output polygon layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:delaunaytriangulation
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:delaunaytriangulation', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:delaunaytriangulation"
        }

    @mcp.tool()
    def tessellate(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Tessellate polygon geometries into triangular facets

        Args:
            input_layer: Path to input polygon layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:tessellate
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:tessellate', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:tessellate"
        }

    @mcp.tool()
    def subdivide(
        input_layer: str,
        output: str,
        max_nodes: int = 256
    ) -> Dict[str, Any]:
        """
        Subdivide geometries into smaller parts

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            max_nodes: Maximum number of nodes in subdivided parts (default: 256)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:subdivide
        """
        params = {
            'INPUT': input_layer,
            'MAX_NODES': max_nodes,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:subdivide', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:subdivide"
        }
