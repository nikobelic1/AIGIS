"""
Vector Selection Tools for QGIS Vector Table & Selection MCP
Implements 12 feature selection and extraction tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_selection_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register feature selection and extraction tools"""

    @mcp.tool()
    def extract_by_attribute(
        input_layer: str,
        field: str,
        operator: int,
        value: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Extract features based on attribute value

        Args:
            input_layer: Path to input vector layer
            field: Field name to filter by
            operator: Comparison operator - 0:=, 1:≠, 2:>, 3:>=, 4:<, 5:<=, 6:begins with, 7:contains, 8:is null, 9:is not null, 10:does not contain
            value: Value to compare against
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:extractbyattribute
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'OPERATOR': operator,
            'VALUE': value,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:extractbyattribute', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:extractbyattribute"
        }

    @mcp.tool()
    def extract_by_expression(
        input_layer: str,
        expression: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Extract features matching QGIS expression

        Args:
            input_layer: Path to input vector layer
            expression: QGIS expression to filter features
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:extractbyexpression
        """
        params = {
            'INPUT': input_layer,
            'EXPRESSION': expression,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:extractbyexpression', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:extractbyexpression"
        }

    @mcp.tool()
    def extract_by_location(
        input_layer: str,
        intersect_layer: str,
        output: str,
        predicate: List[int] = None
    ) -> Dict[str, Any]:
        """
        Extract features by spatial location

        Args:
            input_layer: Path to input vector layer
            intersect_layer: Path to comparison layer
            output: Path for output layer
            predicate: List of spatial predicates - 0:intersect, 1:contain, 2:disjoint, 3:equal, 4:touch, 5:overlap, 6:are within, 7:cross (default: [0])

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:extractbylocation
        """
        params = {
            'INPUT': input_layer,
            'PREDICATE': predicate if predicate is not None else [0],
            'INTERSECT': intersect_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:extractbylocation', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:extractbylocation"
        }

    @mcp.tool()
    def extract_within_distance(
        input_layer: str,
        reference_layer: str,
        distance: float,
        output: str
    ) -> Dict[str, Any]:
        """
        Extract features within distance of reference features

        Args:
            input_layer: Path to input vector layer
            reference_layer: Path to reference layer
            distance: Distance threshold
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:extractwithindistance
        """
        params = {
            'INPUT': input_layer,
            'REFERENCE': reference_layer,
            'DISTANCE': distance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:extractwithindistance', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:extractwithindistance"
        }

    @mcp.tool()
    def random_extract(
        input_layer: str,
        method: int,
        number: int,
        output: str
    ) -> Dict[str, Any]:
        """
        Randomly extract features

        Args:
            input_layer: Path to input vector layer
            method: Selection method - 0:Number of features, 1:Percentage of features
            number: Number or percentage of features to extract
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:randomextract
        """
        params = {
            'INPUT': input_layer,
            'METHOD': method,
            'NUMBER': number,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:randomextract', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:randomextract"
        }

    @mcp.tool()
    def random_extract_within_subsets(
        input_layer: str,
        field: str,
        method: int,
        number: int,
        output: str
    ) -> Dict[str, Any]:
        """
        Randomly extract features within subsets based on field value

        Args:
            input_layer: Path to input vector layer
            field: Field to define subsets
            method: Selection method - 0:Number of features, 1:Percentage of features
            number: Number or percentage per subset
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:randomextractwithinsubsets
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'METHOD': method,
            'NUMBER': number,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:randomextractwithinsubsets', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:randomextractwithinsubsets"
        }

    @mcp.tool()
    def select_by_attribute(
        input_layer: str,
        field: str,
        operator: int,
        value: str,
        method: int = 0
    ) -> Dict[str, Any]:
        """
        Select features based on attribute value

        Args:
            input_layer: Path to input vector layer
            field: Field name to filter by
            operator: Comparison operator - 0:=, 1:≠, 2:>, 3:>=, 4:<, 5:<=, 6:begins with, 7:contains
            value: Value to compare against
            method: Selection method - 0:creating new selection, 1:adding to current selection, 2:removing from current selection, 3:selecting within current selection

        Returns:
            Dictionary with status

        Algorithm ID: qgis:selectbyattribute
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'OPERATOR': operator,
            'VALUE': value,
            'METHOD': method
        }

        result = executor.run_algorithm('qgis:selectbyattribute', params)
        return {
            "status": "success",
            "algorithm": "qgis:selectbyattribute"
        }

    @mcp.tool()
    def select_by_expression(
        input_layer: str,
        expression: str,
        method: int = 0
    ) -> Dict[str, Any]:
        """
        Select features matching QGIS expression

        Args:
            input_layer: Path to input vector layer
            expression: QGIS expression to filter features
            method: Selection method - 0:creating new selection, 1:adding to current selection, 2:removing from current selection, 3:selecting within current selection

        Returns:
            Dictionary with status

        Algorithm ID: qgis:selectbyexpression
        """
        params = {
            'INPUT': input_layer,
            'EXPRESSION': expression,
            'METHOD': method
        }

        result = executor.run_algorithm('qgis:selectbyexpression', params)
        return {
            "status": "success",
            "algorithm": "qgis:selectbyexpression"
        }

    @mcp.tool()
    def select_by_location(
        input_layer: str,
        intersect_layer: str,
        predicate: List[int] = None,
        method: int = 0
    ) -> Dict[str, Any]:
        """
        Select features by spatial location

        Args:
            input_layer: Path to input vector layer
            intersect_layer: Path to comparison layer
            predicate: List of spatial predicates - 0:intersect, 1:contain, 2:disjoint, 3:equal, 4:touch, 5:overlap, 6:are within, 7:cross (default: [0])
            method: Selection method - 0:creating new selection, 1:adding to current selection, 2:removing from current selection, 3:selecting within current selection

        Returns:
            Dictionary with status

        Algorithm ID: qgis:selectbylocation
        """
        params = {
            'INPUT': input_layer,
            'PREDICATE': predicate if predicate is not None else [0],
            'INTERSECT': intersect_layer,
            'METHOD': method
        }

        result = executor.run_algorithm('qgis:selectbylocation', params)
        return {
            "status": "success",
            "algorithm": "qgis:selectbylocation"
        }

    @mcp.tool()
    def select_within_distance(
        input_layer: str,
        reference_layer: str,
        distance: float,
        method: int = 0
    ) -> Dict[str, Any]:
        """
        Select features within distance of reference features

        Args:
            input_layer: Path to input vector layer
            reference_layer: Path to reference layer
            distance: Distance threshold
            method: Selection method - 0:creating new selection, 1:adding to current selection, 2:removing from current selection, 3:selecting within current selection

        Returns:
            Dictionary with status

        Algorithm ID: native:selectwithindistance
        """
        params = {
            'INPUT': input_layer,
            'REFERENCE': reference_layer,
            'DISTANCE': distance,
            'METHOD': method
        }

        result = executor.run_algorithm('native:selectwithindistance', params)
        return {
            "status": "success",
            "algorithm": "native:selectwithindistance"
        }

    @mcp.tool()
    def random_selection(
        input_layer: str,
        method: int,
        number: int
    ) -> Dict[str, Any]:
        """
        Randomly select features

        Args:
            input_layer: Path to input vector layer
            method: Selection method - 0:Number of features, 1:Percentage of features
            number: Number or percentage of features to select

        Returns:
            Dictionary with status

        Algorithm ID: qgis:randomselection
        """
        params = {
            'INPUT': input_layer,
            'METHOD': method,
            'NUMBER': number
        }

        result = executor.run_algorithm('qgis:randomselection', params)
        return {
            "status": "success",
            "algorithm": "qgis:randomselection"
        }

    @mcp.tool()
    def random_selection_within_subsets(
        input_layer: str,
        field: str,
        method: int,
        number: int
    ) -> Dict[str, Any]:
        """
        Randomly select features within subsets based on field value

        Args:
            input_layer: Path to input vector layer
            field: Field to define subsets
            method: Selection method - 0:Number of features, 1:Percentage of features
            number: Number or percentage per subset

        Returns:
            Dictionary with status

        Algorithm ID: qgis:randomselectionwithinsubsets
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'METHOD': method,
            'NUMBER': number
        }

        result = executor.run_algorithm('qgis:randomselectionwithinsubsets', params)
        return {
            "status": "success",
            "algorithm": "qgis:randomselectionwithinsubsets"
        }
