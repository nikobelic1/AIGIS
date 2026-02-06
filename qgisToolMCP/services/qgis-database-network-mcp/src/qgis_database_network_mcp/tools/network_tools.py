"""
Network Analysis Tools for QGIS Database & Network MCP
Implements 5 network analysis tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_network_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register network analysis tools"""

    @mcp.tool()
    def service_area_from_point(
        input_network: str,
        start_point: str,
        travel_cost: float,
        output: str,
        strategy: int = 0,
        direction_field: str = None,
        value_forward: str = "",
        value_backward: str = "",
        value_both: str = "",
        default_direction: int = 2,
        speed_field: str = None,
        default_speed: float = 50.0,
        tolerance: float = 0.0,
        include_bounds: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate service area from point on network

        Args:
            input_network: Path to network layer
            start_point: Start point as "x,y[,crs]"
            travel_cost: Travel cost (time or distance)
            output: Path for output layer
            strategy: Strategy - 0:Shortest, 1:Fastest (default: 0)
            direction_field: Direction field (optional)
            value_forward: Forward direction value (default: "")
            value_backward: Backward direction value (default: "")
            value_both: Both directions value (default: "")
            default_direction: Default direction - 0:Forward, 1:Backward, 2:Both (default: 2)
            speed_field: Speed field (optional)
            default_speed: Default speed (default: 50.0)
            tolerance: Topology tolerance (default: 0.0)
            include_bounds: Include upper/lower bounds (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:serviceareafrompoint
        """
        params = {
            'INPUT': input_network,
            'START_POINT': start_point,
            'TRAVEL_COST': travel_cost,
            'STRATEGY': strategy,
            'VALUE_FORWARD': value_forward,
            'VALUE_BACKWARD': value_backward,
            'VALUE_BOTH': value_both,
            'DEFAULT_DIRECTION': default_direction,
            'DEFAULT_SPEED': default_speed,
            'TOLERANCE': tolerance,
            'INCLUDE_BOUNDS': include_bounds,
            'OUTPUT': output
        }

        if direction_field:
            params['DIRECTION_FIELD'] = direction_field
        if speed_field:
            params['SPEED_FIELD'] = speed_field

        result = executor.run_algorithm('native:serviceareafrompoint', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:serviceareafrompoint"
        }

    @mcp.tool()
    def service_area_from_layer(
        input_network: str,
        start_points: str,
        travel_cost: float,
        output: str,
        strategy: int = 0,
        direction_field: str = None,
        value_forward: str = "",
        value_backward: str = "",
        value_both: str = "",
        default_direction: int = 2,
        speed_field: str = None,
        default_speed: float = 50.0,
        tolerance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Calculate service area from points layer

        Args:
            input_network: Path to network layer
            start_points: Path to start points layer
            travel_cost: Travel cost (time or distance)
            output: Path for output layer
            strategy: Strategy - 0:Shortest, 1:Fastest (default: 0)
            direction_field: Direction field (optional)
            value_forward: Forward direction value (default: "")
            value_backward: Backward direction value (default: "")
            value_both: Both directions value (default: "")
            default_direction: Default direction (default: 2)
            speed_field: Speed field (optional)
            default_speed: Default speed (default: 50.0)
            tolerance: Topology tolerance (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:serviceareafromlayer
        """
        params = {
            'INPUT': input_network,
            'START_POINTS': start_points,
            'TRAVEL_COST': travel_cost,
            'STRATEGY': strategy,
            'VALUE_FORWARD': value_forward,
            'VALUE_BACKWARD': value_backward,
            'VALUE_BOTH': value_both,
            'DEFAULT_DIRECTION': default_direction,
            'DEFAULT_SPEED': default_speed,
            'TOLERANCE': tolerance,
            'OUTPUT': output
        }

        if direction_field:
            params['DIRECTION_FIELD'] = direction_field
        if speed_field:
            params['SPEED_FIELD'] = speed_field

        result = executor.run_algorithm('qgis:serviceareafromlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:serviceareafromlayer"
        }

    @mcp.tool()
    def shortest_path_point_to_point(
        input_network: str,
        start_point: str,
        end_point: str,
        output: str,
        strategy: int = 0,
        direction_field: str = None,
        value_forward: str = "",
        value_backward: str = "",
        value_both: str = "",
        default_direction: int = 2,
        speed_field: str = None,
        default_speed: float = 50.0,
        tolerance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Calculate shortest path between two points

        Args:
            input_network: Path to network layer
            start_point: Start point as "x,y[,crs]"
            end_point: End point as "x,y[,crs]"
            output: Path for output layer
            strategy: Strategy - 0:Shortest, 1:Fastest (default: 0)
            direction_field: Direction field (optional)
            value_forward: Forward direction value (default: "")
            value_backward: Backward direction value (default: "")
            value_both: Both directions value (default: "")
            default_direction: Default direction (default: 2)
            speed_field: Speed field (optional)
            default_speed: Default speed (default: 50.0)
            tolerance: Topology tolerance (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:shortestpathpointtopoint
        """
        params = {
            'INPUT': input_network,
            'START_POINT': start_point,
            'END_POINT': end_point,
            'STRATEGY': strategy,
            'VALUE_FORWARD': value_forward,
            'VALUE_BACKWARD': value_backward,
            'VALUE_BOTH': value_both,
            'DEFAULT_DIRECTION': default_direction,
            'DEFAULT_SPEED': default_speed,
            'TOLERANCE': tolerance,
            'OUTPUT': output
        }

        if direction_field:
            params['DIRECTION_FIELD'] = direction_field
        if speed_field:
            params['SPEED_FIELD'] = speed_field

        result = executor.run_algorithm('native:shortestpathpointtopoint', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:shortestpathpointtopoint"
        }

    @mcp.tool()
    def shortest_path_point_to_layer(
        input_network: str,
        start_point: str,
        end_points: str,
        output: str,
        strategy: int = 0,
        direction_field: str = None,
        value_forward: str = "",
        value_backward: str = "",
        value_both: str = "",
        default_direction: int = 2,
        speed_field: str = None,
        default_speed: float = 50.0,
        tolerance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Calculate shortest path from point to points layer

        Args:
            input_network: Path to network layer
            start_point: Start point as "x,y[,crs]"
            end_points: Path to end points layer
            output: Path for output layer
            strategy: Strategy - 0:Shortest, 1:Fastest (default: 0)
            direction_field: Direction field (optional)
            value_forward: Forward direction value (default: "")
            value_backward: Backward direction value (default: "")
            value_both: Both directions value (default: "")
            default_direction: Default direction (default: 2)
            speed_field: Speed field (optional)
            default_speed: Default speed (default: 50.0)
            tolerance: Topology tolerance (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:shortestpathpointtolayer
        """
        params = {
            'INPUT': input_network,
            'START_POINT': start_point,
            'END_POINTS': end_points,
            'STRATEGY': strategy,
            'VALUE_FORWARD': value_forward,
            'VALUE_BACKWARD': value_backward,
            'VALUE_BOTH': value_both,
            'DEFAULT_DIRECTION': default_direction,
            'DEFAULT_SPEED': default_speed,
            'TOLERANCE': tolerance,
            'OUTPUT': output
        }

        if direction_field:
            params['DIRECTION_FIELD'] = direction_field
        if speed_field:
            params['SPEED_FIELD'] = speed_field

        result = executor.run_algorithm('native:shortestpathpointtolayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:shortestpathpointtolayer"
        }

    @mcp.tool()
    def shortest_path_layer_to_point(
        input_network: str,
        start_points: str,
        end_point: str,
        output: str,
        strategy: int = 0,
        direction_field: str = None,
        value_forward: str = "",
        value_backward: str = "",
        value_both: str = "",
        default_direction: int = 2,
        speed_field: str = None,
        default_speed: float = 50.0,
        tolerance: float = 0.0
    ) -> Dict[str, Any]:
        """
        Calculate shortest path from points layer to point

        Args:
            input_network: Path to network layer
            start_points: Path to start points layer
            end_point: End point as "x,y[,crs]"
            output: Path for output layer
            strategy: Strategy - 0:Shortest, 1:Fastest (default: 0)
            direction_field: Direction field (optional)
            value_forward: Forward direction value (default: "")
            value_backward: Backward direction value (default: "")
            value_both: Both directions value (default: "")
            default_direction: Default direction (default: 2)
            speed_field: Speed field (optional)
            default_speed: Default speed (default: 50.0)
            tolerance: Topology tolerance (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:shortestpathlayertopoint
        """
        params = {
            'INPUT': input_network,
            'START_POINTS': start_points,
            'END_POINT': end_point,
            'STRATEGY': strategy,
            'VALUE_FORWARD': value_forward,
            'VALUE_BACKWARD': value_backward,
            'VALUE_BOTH': value_both,
            'DEFAULT_DIRECTION': default_direction,
            'DEFAULT_SPEED': default_speed,
            'TOLERANCE': tolerance,
            'OUTPUT': output
        }

        if direction_field:
            params['DIRECTION_FIELD'] = direction_field
        if speed_field:
            params['SPEED_FIELD'] = speed_field

        result = executor.run_algorithm('native:shortestpathlayertopoint', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:shortestpathlayertopoint"
        }
