"""
QGIS Processing Runner Script
Runs QGIS processing algorithms in an isolated QGIS environment
"""
import json
import os
import sys

# Configure QGIS environment
# These can be overridden by environment variables
sys.path.append('/usr/share/qgis/python/plugins')
QGIS_PREFIX_PATH = os.environ.get("QGIS_PREFIX_PATH", "/usr")
os.environ["QGIS_PREFIX_PATH"] = QGIS_PREFIX_PATH
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from qgis.core import QgsApplication
import processing
from qgis.analysis import QgsNativeAlgorithms
from processing.core.Processing import Processing


def run_algorithm(algorithm_id: str, parameters: dict):
    """
    Run a QGIS processing algorithm with given parameters

    Args:
        algorithm_id: The QGIS algorithm ID (e.g., 'native:buffer')
        parameters: Dictionary of algorithm parameters

    Returns:
        Result dictionary from processing.run()
    """
    # Initialize QGIS Application
    QgsApplication.setPrefixPath(QGIS_PREFIX_PATH, True)
    qgs = QgsApplication([], False)
    qgs.initQgis()

    # Initialize Processing framework
    Processing.initialize()
    QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())

    try:
        # Run the algorithm
        result = processing.run(algorithm_id, parameters)

        # Convert result to JSON-serializable format
        output = {}
        for key, value in result.items():
            if isinstance(value, str):
                output[key] = value
            else:
                output[key] = str(value)

        # Print result as JSON
        print(json.dumps({
            "success": True,
            "result": output
        }))

    except Exception as e:
        # Print error as JSON
        print(json.dumps({
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__
        }))
        sys.exit(1)

    finally:
        qgs.exitQgis()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(json.dumps({
            "success": False,
            "error": "Usage: qgis_runner.py <algorithm_id> <parameters_json>"
        }))
        sys.exit(1)

    algorithm_id = sys.argv[1]
    try:
        parameters = json.loads(sys.argv[2])
    except json.JSONDecodeError as e:
        print(json.dumps({
            "success": False,
            "error": f"Invalid JSON parameters: {e}"
        }))
        sys.exit(1)

    run_algorithm(algorithm_id, parameters)
    # run_algorithm("native:buffer",
    #               {'INPUT':'/mnt/data/zx23/data/gis_case1/zhejiang-260104-free.shp/gis_osm_roads_free_1.shp',
    #                'DISTANCE':10,
    #                'SEGMENTS':5,
    #                'END_CAP_STYLE':0,
    #                'JOIN_STYLE':0,
    #                'MITER_LIMIT':2,
    #                'DISSOLVE':False,
    #                'OUTPUT':'/mnt/data/zx23/data/gis_case1/buffer.shp'})
