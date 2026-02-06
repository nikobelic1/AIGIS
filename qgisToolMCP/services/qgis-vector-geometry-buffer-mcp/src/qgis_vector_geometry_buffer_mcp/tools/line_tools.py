"""
Line Tools for QGIS Vector Geometry Buffer MCP
Implements 6 line operation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_line_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register line operation tools"""

    @mcp.tool()
    def offset_line(
        input_layer: str,
        distance: float,
        output: str,
        segments: int = 8,
        join_style: int = 0,
        miter_limit: float = 2.0
    ) -> Dict[str, Any]:
        """
        Offset lines by a specified distance

        Args:
            input_layer: Path to input line layer
            distance: Offset distance (positive = left, negative = right)
            output: Path for output layer
            segments: Number of segments to approximate curves (default: 8)
            join_style: Join style - 0:Round, 1:Miter, 2:Bevel (default: 0)
            miter_limit: Miter ratio limit for miter join style (default: 2.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:offsetline
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'SEGMENTS': segments,
            'JOIN_STYLE': join_style,
            'MITER_LIMIT': miter_limit,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:offsetline', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:offsetline"
        }

    @mcp.tool()
    def extend_lines(
        input_layer: str,
        start_distance: float,
        end_distance: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Extend line geometries by a specified amount at start and end

        Args:
            input_layer: Path to input line layer
            start_distance: Distance to extend at start of line
            end_distance: Distance to extend at end of line
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:extendlines
        """
        params = {
            'INPUT': input_layer,
            'START_DISTANCE': start_distance,
            'END_DISTANCE': end_distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:extendlines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:extendlines"
        }

    @mcp.tool()
    def line_substring(
        input_layer: str,
        start_distance: float,
        end_distance: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Return the portion of a line which falls between start and end distances

        Args:
            input_layer: Path to input line layer
            start_distance: Distance along line for substring start
            end_distance: Distance along line for substring end
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:linesubstring
        """
        params = {
            'INPUT': input_layer,
            'START_DISTANCE': start_distance,
            'END_DISTANCE': end_distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:linesubstring', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:linesubstring"
        }

    @mcp.tool()
    def reverse_line_direction(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Reverse the direction of line geometries

        Args:
            input_layer: Path to input line layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:reverselinedirection
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:reverselinedirection', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:reverselinedirection"
        }

    @mcp.tool()
    def split_lines_by_length(
        input_layer: str,
        length: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Split line features into segments of a specified maximum length

        Args:
            input_layer: Path to input line layer
            length: Maximum length of each segment
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:splitlinesbylength
        """
        params = {
            'INPUT': input_layer,
            'LENGTH': length,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:splitlinesbylength', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:splitlinesbylength"
        }

    @mcp.tool()
    def merge_lines(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Join all connected line features into single features

        Args:
            input_layer: Path to input line layer
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:mergelines
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:mergelines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:mergelines"
        }
