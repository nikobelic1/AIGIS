"""
Clustering Tools for QGIS Vector Analysis MCP
Implements 3 clustering analysis tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_clustering_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register clustering analysis tools"""

    @mcp.tool()
    def dbscan_clustering(
        input_layer: str,
        min_size: int,
        eps: float,
        output: str,
        field_name: str = "CLUSTER_ID"
    ) -> Dict[str, Any]:
        """
        Density-based spatial clustering (DBSCAN) of point features

        Args:
            input_layer: Path to input point layer
            min_size: Minimum number of features to form a cluster
            eps: Maximum distance between clustered points
            output: Path for output layer with cluster IDs
            field_name: Name for cluster ID field (default: "CLUSTER_ID")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:dbscanclustering
        """
        params = {
            'INPUT': input_layer,
            'MIN_SIZE': min_size,
            'EPS': eps,
            'FIELD_NAME': field_name,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:dbscanclustering', params)
        return {
            "output": result.get('OUTPUT'),
            "num_clusters": result.get('NUM_CLUSTERS', 0),
            "status": "success",
            "algorithm": "native:dbscanclustering"
        }

    @mcp.tool()
    def kmeans_clustering(
        input_layer: str,
        clusters: int,
        output: str,
        field_name: str = "CLUSTER_ID"
    ) -> Dict[str, Any]:
        """
        K-means clustering of point features

        Args:
            input_layer: Path to input point layer
            clusters: Number of clusters to create
            output: Path for output layer with cluster IDs
            field_name: Name for cluster ID field (default: "CLUSTER_ID")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:kmeansclustering
        """
        params = {
            'INPUT': input_layer,
            'CLUSTERS': clusters,
            'FIELD_NAME': field_name,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:kmeansclustering', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:kmeansclustering"
        }

    @mcp.tool()
    def stdbscan_clustering(
        input_layer: str,
        min_size: int,
        eps: float,
        eps2: float,
        output: str,
        datetime_field: str = None,
        field_name: str = "CLUSTER_ID"
    ) -> Dict[str, Any]:
        """
        Spatio-temporal DBSCAN clustering (ST-DBSCAN)

        Args:
            input_layer: Path to input point layer
            min_size: Minimum number of features to form a cluster
            eps: Maximum spatial distance between clustered points
            eps2: Maximum temporal distance between clustered points
            output: Path for output layer with cluster IDs
            datetime_field: Field containing datetime values (optional)
            field_name: Name for cluster ID field (default: "CLUSTER_ID")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:stdbscanclustering
        """
        params = {
            'INPUT': input_layer,
            'MIN_SIZE': min_size,
            'EPS': eps,
            'EPS2': eps2,
            'FIELD_NAME': field_name,
            'OUTPUT': output
        }

        if datetime_field is not None:
            params['DATETIME_FIELD'] = datetime_field

        result = executor.run_algorithm('native:stdbscanclustering', params)
        return {
            "output": result.get('OUTPUT'),
            "num_clusters": result.get('NUM_CLUSTERS', 0),
            "status": "success",
            "algorithm": "native:stdbscanclustering"
        }
