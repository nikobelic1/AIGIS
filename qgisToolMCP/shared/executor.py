"""
QGIS Executor Module
Handles execution of QGIS processing algorithms via subprocess
"""

import json
import subprocess
import os
from typing import Dict, Any, Optional
from pathlib import Path


class QGISExecutor:
    """
    Executor for running QGIS processing algorithms in an isolated environment
    """

    def __init__(
        self,
        qgis_python_path: Optional[str] = None,
        qgis_prefix_path: Optional[str] = None
    ):
        """
        Initialize QGIS executor

        Args:
            qgis_python_path: Path to Python interpreter in QGIS environment
            qgis_prefix_path: QGIS installation prefix path
        """
        self.qgis_python_path = qgis_python_path or os.environ.get(
            "QGIS_PYTHON_PATH",
            "/usr/bin/python3"
        )
        self.qgis_prefix_path = qgis_prefix_path or os.environ.get(
            "QGIS_PREFIX_PATH",
            "/usr"
        )

        # Get the path to qgis_runner.py (in shared/ directory)
        self.runner_script = Path(__file__).parent / "qgis_runner.py"

        if not self.runner_script.exists():
            raise FileNotFoundError(f"QGIS runner script not found: {self.runner_script}")

    def run_algorithm(
        self,
        algorithm_id: str,
        parameters: Dict[str, Any],
        timeout: int = 300
    ) -> Dict[str, Any]:
        """
        Run a QGIS processing algorithm

        Args:
            algorithm_id: The QGIS algorithm ID (e.g., 'native:buffer')
            parameters: Dictionary of algorithm parameters
            timeout: Maximum execution time in seconds

        Returns:
            Dictionary containing the algorithm result or error information

        Raises:
            subprocess.TimeoutExpired: If execution exceeds timeout
            RuntimeError: If algorithm execution fails
        """
        # Prepare environment
        env = os.environ.copy()
        env["QGIS_PREFIX_PATH"] = self.qgis_prefix_path
        env["QT_QPA_PLATFORM"] = "offscreen"

        # Prepare command
        parameters_json = json.dumps(parameters)
        cmd = [
            self.qgis_python_path,
            str(self.runner_script),
            algorithm_id,
            parameters_json
        ]

        try:
            # Execute the command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                env=env,
                check=False
            )

            # Parse output
            if result.returncode == 0:
                try:
                    output = json.loads(result.stdout)
                    if output.get("success"):
                        return output["result"]
                    else:
                        raise RuntimeError(f"Algorithm execution failed: {output.get('error')}")
                except json.JSONDecodeError as e:
                    raise RuntimeError(f"Failed to parse algorithm output: {e}\nOutput: {result.stdout}")
            else:
                # Try to parse error from stdout
                try:
                    error_output = json.loads(result.stdout)
                    error_msg = error_output.get("error", result.stderr)
                except:
                    error_msg = result.stderr or result.stdout

                raise RuntimeError(f"Algorithm execution failed: {error_msg}")

        except subprocess.TimeoutExpired:
            raise TimeoutError(f"Algorithm execution timed out after {timeout} seconds")
        except Exception as e:
            raise RuntimeError(f"Failed to execute algorithm: {e}")

    def list_algorithms(self) -> list:
        """
        Get a list of available QGIS processing algorithms

        Returns:
            List of algorithm IDs

        Note: This requires a separate script to query QGIS processing registry
        """
        # TODO: Implement algorithm listing
        # This would require a separate QGIS script to list all available algorithms
        raise NotImplementedError("Algorithm listing not yet implemented")
