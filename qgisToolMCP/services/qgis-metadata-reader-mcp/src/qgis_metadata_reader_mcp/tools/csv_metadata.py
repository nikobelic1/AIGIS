"""
CSV Metadata Reader Tools
Implements tools for reading CSV metadata
"""

from typing import Dict, Any, TYPE_CHECKING, Optional, List
from pathlib import Path

if TYPE_CHECKING:
    from fastmcp import FastMCP


def register_csv_tools(mcp: "FastMCP"):
    """Register CSV metadata reading tools"""

    @mcp.tool()
    def read_csv_metadata(
        file_path: str,
        delimiter: str = ",",
        encoding: str = "utf-8",
        sample_rows: int = 5
    ) -> Dict[str, Any]:
        """
        Read metadata from a CSV file.

        Extracts structure and content information including column names, data types,
        row counts, and basic statistics for numeric columns.

        Args:
            file_path: Path to the CSV file
            delimiter: Field delimiter character (default: ',')
            encoding: File encoding (default: 'utf-8')
            sample_rows: Number of sample rows to include in preview (default: 5)

        Returns:
            Dictionary containing:
            - file_path: Path to the file
            - row_count: Total number of rows (excluding header)
            - column_count: Total number of columns
            - columns: List of column information including:
                - name: Column name
                - dtype: Data type
                - non_null_count: Number of non-null values
                - null_count: Number of null values
                - unique_count: Number of unique values
                - statistics: For numeric columns (min, max, mean, std, quartiles)
            - sample_data: First N rows as a list of dictionaries
            - file_size_bytes: File size in bytes

        Raises:
            FileNotFoundError: If the file does not exist
            RuntimeError: If the file cannot be read or parsed
        """
        try:
            import pandas as pd
        except ImportError:
            raise RuntimeError("pandas is not installed. Install it with: pip install pandas")

        # Check if file exists
        file_obj = Path(file_path)
        if not file_obj.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            # Read CSV file
            df = pd.read_csv(file_path, delimiter=delimiter, encoding=encoding)

            # Basic information
            row_count = len(df)
            column_count = len(df.columns)
            file_size = file_obj.stat().st_size

            # Column information
            columns_info = []
            for col in df.columns:
                col_data = df[col]

                # Basic info
                col_info = {
                    "name": col,
                    "dtype": str(col_data.dtype),
                    "non_null_count": int(col_data.count()),
                    "null_count": int(col_data.isna().sum()),
                    "unique_count": int(col_data.nunique())
                }

                # Statistics for numeric columns
                if pd.api.types.is_numeric_dtype(col_data):
                    try:
                        stats = col_data.describe()
                        col_info["statistics"] = {
                            "min": float(stats['min']) if 'min' in stats else None,
                            "max": float(stats['max']) if 'max' in stats else None,
                            "mean": float(stats['mean']) if 'mean' in stats else None,
                            "std": float(stats['std']) if 'std' in stats else None,
                            "25%": float(stats['25%']) if '25%' in stats else None,
                            "50%": float(stats['50%']) if '50%' in stats else None,
                            "75%": float(stats['75%']) if '75%' in stats else None,
                        }
                    except:
                        col_info["statistics"] = None
                else:
                    # For non-numeric columns, include most common values
                    try:
                        value_counts = col_data.value_counts().head(5)
                        col_info["most_common"] = [
                            {"value": str(val), "count": int(count)}
                            for val, count in value_counts.items()
                        ]
                    except:
                        pass

                columns_info.append(col_info)

            # Sample data
            sample_data = df.head(sample_rows).to_dict(orient='records')
            # Convert any non-JSON serializable values
            for row in sample_data:
                for key, value in row.items():
                    if pd.isna(value):
                        row[key] = None
                    elif not isinstance(value, (str, int, float, bool, type(None))):
                        row[key] = str(value)

            return {
                "file_path": file_path,
                "row_count": row_count,
                "column_count": column_count,
                "columns": columns_info,
                "sample_data": sample_data,
                "file_size_bytes": file_size,
                "encoding": encoding,
                "delimiter": delimiter
            }

        except Exception as e:
            raise RuntimeError(f"Error reading CSV metadata: {str(e)}")
