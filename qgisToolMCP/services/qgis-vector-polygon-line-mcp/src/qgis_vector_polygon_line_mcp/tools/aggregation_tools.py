"""
Aggregation Tools for QGIS Vector Polygon & Line MCP
Implements 3 feature aggregation tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_aggregation_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register feature aggregation tools"""

    @mcp.tool()
    def aggregate(
        input_layer: str,
        output: str,
        group_by: str = None,
        aggregates: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Aggregate features by grouping field

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            group_by: Field name to group features by (optional)
            aggregates: List of aggregate definitions (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:aggregate
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        if group_by is not None:
            params['GROUP_BY'] = group_by
        if aggregates is not None:
            params['AGGREGATES'] = aggregates

        result = executor.run_algorithm('native:aggregate', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:aggregate"
        }

    @mcp.tool()
    def collect_geometries(
        input_layer: str,
        output: str,
        field: str = None
    ) -> Dict[str, Any]:
        """
        Collect geometries into multipart features

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            field: Field to group features by (optional, if not set all features collected)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:collect
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        if field is not None:
            params['FIELD'] = field

        result = executor.run_algorithm('native:collect', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:collect"
        }

    @mcp.tool()
    def dissolve(
        input_layer: str,
        output: str,
        field: List[str] = None
    ) -> Dict[str, Any]:
        """
        Dissolve geometries based on field values

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            field: List of field names to dissolve by (optional, if not set dissolves all)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:dissolve
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        if field is not None:
            params['FIELD'] = field

        result = executor.run_algorithm('native:dissolve', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:dissolve"
        }
