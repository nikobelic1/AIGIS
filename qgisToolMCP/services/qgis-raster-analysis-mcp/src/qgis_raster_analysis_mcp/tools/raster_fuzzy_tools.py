"""
Raster Fuzzy Membership Tools for QGIS Raster Analysis MCP
Implements 6 fuzzy membership transformation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_fuzzy_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register fuzzy membership tools"""

    @mcp.tool()
    def fuzzify_raster_gaussian_membership(
        input_raster: str,
        output: str,
        band: int = 1,
        fuzzymidpoint: float = 10.0,
        fuzzyspread: float = 0.01
    ) -> Dict[str, Any]:
        """
        Fuzzify raster using Gaussian membership function

        Args:
            input_raster: Path to input raster layer
            output: Path for output raster
            band: Band number (default: 1)
            fuzzymidpoint: Midpoint value (default: 10.0)
            fuzzyspread: Spread value (default: 0.01)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fuzzifyrastergaussianmembership
        """
        params = {
            'INPUT': input_raster,
            'BAND': band,
            'FUZZYMIDPOINT': fuzzymidpoint,
            'FUZZYSPREAD': fuzzyspread,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fuzzifyrastergaussianmembership', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fuzzifyrastergaussianmembership"
        }

    @mcp.tool()
    def fuzzify_raster_large_membership(
        input_raster: str,
        output: str,
        band: int = 1,
        fuzzylowbound: float = 0.0,
        fuzzyhighbound: float = 1.0
    ) -> Dict[str, Any]:
        """
        Fuzzify raster using Large membership function

        Args:
            input_raster: Path to input raster layer
            output: Path for output raster
            band: Band number (default: 1)
            fuzzylowbound: Low bound (default: 0.0)
            fuzzyhighbound: High bound (default: 1.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fuzzifyrasterlargemembership
        """
        params = {
            'INPUT': input_raster,
            'BAND': band,
            'FUZZYLOWBOUND': fuzzylowbound,
            'FUZZYHIGHBOUND': fuzzyhighbound,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fuzzifyrasterlargemembership', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fuzzifyrasterlargemembership"
        }

    @mcp.tool()
    def fuzzify_raster_linear_membership(
        input_raster: str,
        output: str,
        band: int = 1,
        fuzzylowbound: float = 0.0,
        fuzzyhighbound: float = 1.0
    ) -> Dict[str, Any]:
        """
        Fuzzify raster using Linear membership function

        Args:
            input_raster: Path to input raster layer
            output: Path for output raster
            band: Band number (default: 1)
            fuzzylowbound: Low bound (default: 0.0)
            fuzzyhighbound: High bound (default: 1.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fuzzifyrasterlinearmembership
        """
        params = {
            'INPUT': input_raster,
            'BAND': band,
            'FUZZYLOWBOUND': fuzzylowbound,
            'FUZZYHIGHBOUND': fuzzyhighbound,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fuzzifyrasterlinearmembership', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fuzzifyrasterlinearmembership"
        }

    @mcp.tool()
    def fuzzify_raster_near_membership(
        input_raster: str,
        output: str,
        band: int = 1,
        fuzzymidpoint: float = 50.0,
        fuzzyspread: float = 0.01
    ) -> Dict[str, Any]:
        """
        Fuzzify raster using Near membership function

        Args:
            input_raster: Path to input raster layer
            output: Path for output raster
            band: Band number (default: 1)
            fuzzymidpoint: Midpoint value (default: 50.0)
            fuzzyspread: Spread value (default: 0.01)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fuzzifyrasternearmembership
        """
        params = {
            'INPUT': input_raster,
            'BAND': band,
            'FUZZYMIDPOINT': fuzzymidpoint,
            'FUZZYSPREAD': fuzzyspread,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fuzzifyrasternearmembership', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fuzzifyrasternearmembership"
        }

    @mcp.tool()
    def fuzzify_raster_power_membership(
        input_raster: str,
        output: str,
        band: int = 1,
        fuzzylowbound: float = 0.0,
        fuzzyhighbound: float = 1.0,
        fuzzyexponent: float = 2.0
    ) -> Dict[str, Any]:
        """
        Fuzzify raster using Power membership function

        Args:
            input_raster: Path to input raster layer
            output: Path for output raster
            band: Band number (default: 1)
            fuzzylowbound: Low bound (default: 0.0)
            fuzzyhighbound: High bound (default: 1.0)
            fuzzyexponent: Exponent value (default: 2.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fuzzifyrasterpowermembership
        """
        params = {
            'INPUT': input_raster,
            'BAND': band,
            'FUZZYLOWBOUND': fuzzylowbound,
            'FUZZYHIGHBOUND': fuzzyhighbound,
            'FUZZYEXPONENT': fuzzyexponent,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fuzzifyrasterpowermembership', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fuzzifyrasterpowermembership"
        }

    @mcp.tool()
    def fuzzify_raster_small_membership(
        input_raster: str,
        output: str,
        band: int = 1,
        fuzzylowbound: float = 0.0,
        fuzzyhighbound: float = 1.0
    ) -> Dict[str, Any]:
        """
        Fuzzify raster using Small membership function

        Args:
            input_raster: Path to input raster layer
            output: Path for output raster
            band: Band number (default: 1)
            fuzzylowbound: Low bound (default: 0.0)
            fuzzyhighbound: High bound (default: 1.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:fuzzifyrastersmallmembership
        """
        params = {
            'INPUT': input_raster,
            'BAND': band,
            'FUZZYLOWBOUND': fuzzylowbound,
            'FUZZYHIGHBOUND': fuzzyhighbound,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:fuzzifyrastersmallmembership', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:fuzzifyrastersmallmembership"
        }
