"""
Overlap Analysis Tool for QGIS Vector Analysis MCP
Implements 1 overlap analysis tool
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_overlap_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register overlap analysis tool"""

    @mcp.tool()
    def calculate_vector_overlaps(
        input_layer: str,
        overlay_layers: List[str],
        output: str
    ) -> Dict[str, Any]:
        """
        Calculate overlap area and percentage between features in two layers

        Args:
            input_layer: Path to input polygon layer
            overlay_layers: List of paths to overlay polygon layers
            output: Path for output layer with overlap statistics

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:calculatevectoroverlaps
        """
        params = {
            'INPUT': input_layer,
            'LAYERS': overlay_layers,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:calculatevectoroverlaps', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:calculatevectoroverlaps"
        }
