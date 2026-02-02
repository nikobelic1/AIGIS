"""
Buffer Tools for QGIS Vector Geometry Buffer MCP
Implements 6 buffer-related tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_buffer_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register buffer-related tools"""

    @mcp.tool()
    def buffer(
        input_layer: str,
        distance: float,
        output: str,
        segments: int = 5,
        end_cap_style: int = 0,
        join_style: int = 0,
        miter_limit: float = 2.0,
        dissolve: bool = False
    ) -> Dict[str, Any]:
        """
        Create buffer around vector features

        Args:
            input_layer: Path to input vector layer (e.g., "/data/input.shp")
            distance: Buffer distance in layer units
            output: Path for output layer (e.g., "/data/output.shp")
            segments: Number of segments to approximate curves (default: 5)
            end_cap_style: End cap style - 0:Round, 1:Flat, 2:Square (default: 0)
            join_style: Join style - 0:Round, 1:Miter, 2:Bevel (default: 0)
            miter_limit: Miter ratio limit for miter join style (default: 2.0)
            dissolve: Dissolve output buffer features (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:buffer
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'SEGMENTS': segments,
            'END_CAP_STYLE': end_cap_style,
            'JOIN_STYLE': join_style,
            'MITER_LIMIT': miter_limit,
            'DISSOLVE': dissolve,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:buffer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:buffer"
        }

    @mcp.tool()
    def wedge_buffers(
        input_layer: str,
        azimuth: float,
        width: float,
        outer_radius: float,
        output: str,
        inner_radius: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create wedge-shaped buffers from input points

        Args:
            input_layer: Path to input point layer
            azimuth: Angle (in degrees) for the middle of the wedge to point
            width: Width (in degrees) of the buffer wedge
            outer_radius: The outer size (radius) of the wedge in map units
            output: Path for output layer
            inner_radius: Inner radius value (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:wedgebuffers
        """
        params = {
            'INPUT': input_layer,
            'AZIMUTH': azimuth,
            'WIDTH': width,
            'OUTER_RADIUS': outer_radius,
            'INNER_RADIUS': inner_radius,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:wedgebuffers', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:wedgebuffers"
        }

    @mcp.tool()
    def single_sided_buffer(
        input_layer: str,
        distance: float,
        output: str,
        side: int = 0,
        segments: int = 8,
        join_style: int = 0,
        miter_limit: float = 2.0
    ) -> Dict[str, Any]:
        """
        Create buffer on one side of line geometries only

        Args:
            input_layer: Path to input line layer
            distance: Buffer distance in layer units
            output: Path for output layer
            side: Buffer side - 0:Left, 1:Right (default: 0)
            segments: Number of segments to approximate curves (default: 8)
            join_style: Join style - 0:Round, 1:Miter, 2:Bevel (default: 0)
            miter_limit: Miter ratio limit for miter join style (default: 2.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:singlesidedbuffer
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'SIDE': side,
            'SEGMENTS': segments,
            'JOIN_STYLE': join_style,
            'MITER_LIMIT': miter_limit,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:singlesidedbuffer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:singlesidedbuffer"
        }

    @mcp.tool()
    def tapered_buffer(
        input_layer: str,
        start_width: float,
        end_width: float,
        output: str,
        segments: int = 16
    ) -> Dict[str, Any]:
        """
        Create buffer along lines with start and end diameters

        Args:
            input_layer: Path to input line layer
            start_width: Width of buffer at start of line
            end_width: Width of buffer at end of line
            output: Path for output layer
            segments: Number of segments to approximate curves (default: 16)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:taperedbuffer
        """
        params = {
            'INPUT': input_layer,
            'START_WIDTH': start_width,
            'END_WIDTH': end_width,
            'SEGMENTS': segments,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:taperedbuffer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:taperedbuffer"
        }

    @mcp.tool()
    def variable_width_buffer(
        input_layer: str,
        distance: str,
        output: str,
        segments: int = 16
    ) -> Dict[str, Any]:
        """
        Create buffer with distance from M values stored in geometry

        Args:
            input_layer: Path to input layer with M values
            distance: Field or expression for buffer distance (can use M value)
            output: Path for output layer
            segments: Number of segments to approximate curves (default: 16)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:bufferbym
        """
        params = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'SEGMENTS': segments,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:bufferbym', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:bufferbym"
        }

    @mcp.tool()
    def multi_ring_constant_buffer(
        input_layer: str,
        rings_number: int,
        distance: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Create fixed-distance multi-ring buffers around input features

        Args:
            input_layer: Path to input vector layer
            rings_number: Number of rings to create
            distance: Distance between rings in layer units
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:multiringconstantbuffer
        """
        params = {
            'INPUT': input_layer,
            'RINGS': rings_number,
            'DISTANCE': distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:multiringconstantbuffer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:multiringconstantbuffer"
        }
