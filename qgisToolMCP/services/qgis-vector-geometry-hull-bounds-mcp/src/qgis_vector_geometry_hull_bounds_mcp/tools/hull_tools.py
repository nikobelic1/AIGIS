"""
Hull Tools for QGIS Vector Geometry Hull & Bounds MCP
Implements 3 convex and concave hull tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_hull_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register hull generation tools"""

    @mcp.tool()
    def convex_hull(
        input_layer: str,
        output: str,
        by_feature: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate convex hull for features

        Args:
            input_layer: Path to input vector layer
            output: Path for output polygon layer
            by_feature: Create hull for each feature separately (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:convexhull
        """
        params = {
            'INPUT': input_layer,
            'BY_FEATURE': by_feature,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:convexhull', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:convexhull"
        }

    @mcp.tool()
    def concave_hull(
        input_layer: str,
        output: str,
        alpha: float = 0.3,
        holes: bool = True,
        no_multigeometry: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate concave hull (alpha shapes) for features

        Args:
            input_layer: Path to input vector layer
            output: Path for output polygon layer
            alpha: Alpha parameter (0-1, smaller = tighter hull) (default: 0.3)
            holes: Allow holes in hull (default: True)
            no_multigeometry: Force single polygon output (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:concavehull
        """
        params = {
            'INPUT': input_layer,
            'ALPHA': alpha,
            'HOLES': holes,
            'NO_MULTIGEOMETRY': no_multigeometry,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:concavehull', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:concavehull"
        }

    @mcp.tool()
    def k_nearest_concave_hull(
        input_layer: str,
        output: str,
        k_neighbors: int = 3
    ) -> Dict[str, Any]:
        """
        Calculate concave hull using k-nearest neighbors algorithm

        Args:
            input_layer: Path to input point layer
            output: Path for output polygon layer
            k_neighbors: Number of nearest neighbors to consider (default: 3)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:knearestconcavehull
        """
        params = {
            'INPUT': input_layer,
            'KNEIGHBORS': k_neighbors,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:knearestconcavehull', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:knearestconcavehull"
        }
