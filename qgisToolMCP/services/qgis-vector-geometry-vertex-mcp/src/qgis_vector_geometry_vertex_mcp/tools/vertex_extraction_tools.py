"""
Vertex Extraction Tools for QGIS Vector Geometry Vertex MCP
Implements 5 vertex extraction and manipulation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_vertex_extraction_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register vertex extraction and manipulation tools"""

    @mcp.tool()
    def extract_vertices(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Extract vertices from line or polygon geometries as points

        Args:
            input_layer: Path to input vector layer
            output: Path for output point layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:extractvertices
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:extractvertices', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:extractvertices"
        }

    @mcp.tool()
    def extract_specific_vertices(
        input_layer: str,
        vertices: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Extract specific vertices by index from geometries

        Args:
            input_layer: Path to input vector layer
            vertices: Comma-separated vertex indices (0-based, negative for end), e.g. "0,1,-1"
            output: Path for output point layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:extractspecificvertices
        """
        params = {
            'INPUT': input_layer,
            'VERTICES': vertices,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:extractspecificvertices', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:extractspecificvertices"
        }

    @mcp.tool()
    def remove_duplicate_vertices(
        input_layer: str,
        output: str,
        tolerance: float = 0.000001,
        use_z_value: bool = False
    ) -> Dict[str, Any]:
        """
        Remove duplicate vertices from geometries

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            tolerance: Tolerance for considering vertices as duplicates (default: 0.000001)
            use_z_value: Consider Z values when detecting duplicates (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:removeduplicatevertices
        """
        params = {
            'INPUT': input_layer,
            'TOLERANCE': tolerance,
            'USE_Z_VALUE': use_z_value,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:removeduplicatevertices', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:removeduplicatevertices"
        }

    @mcp.tool()
    def snap_points_to_grid(
        input_layer: str,
        output: str,
        hspacing: float = 1.0,
        vspacing: float = 1.0,
        zspacing: float = 0.0,
        mspacing: float = 0.0
    ) -> Dict[str, Any]:
        """
        Snap point geometries to a regular grid

        Args:
            input_layer: Path to input point layer
            output: Path for output layer
            hspacing: Horizontal spacing of grid (default: 1.0)
            vspacing: Vertical spacing of grid (default: 1.0)
            zspacing: Z spacing of grid (default: 0.0)
            mspacing: M spacing of grid (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:snappointstogrid
        """
        params = {
            'INPUT': input_layer,
            'HSPACING': hspacing,
            'VSPACING': vspacing,
            'ZSPACING': zspacing,
            'MSPACING': mspacing,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:snappointstogrid', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:snappointstogrid"
        }

    @mcp.tool()
    def snap_geometries(
        input_layer: str,
        reference_layer: str,
        output: str,
        tolerance: float = 10.0,
        behavior: int = 0
    ) -> Dict[str, Any]:
        """
        Snap geometries to reference layer features

        Args:
            input_layer: Path to input vector layer
            reference_layer: Path to reference layer to snap to
            output: Path for output layer
            tolerance: Snap tolerance in layer units (default: 10.0)
            behavior: Snap behavior - 0:Prefer aligning nodes, 1:Prefer closest point, 2:Insert extra vertices (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:snapgeometries
        """
        params = {
            'INPUT': input_layer,
            'REFERENCE_LAYER': reference_layer,
            'TOLERANCE': tolerance,
            'BEHAVIOR': behavior,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:snapgeometries', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:snapgeometries"
        }
