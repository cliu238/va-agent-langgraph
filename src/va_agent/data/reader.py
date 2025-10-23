"""WHO format verbal autopsy data reader."""

from pathlib import Path
from typing import Any

import pandas as pd


class WHODataReader:
    """Reader for WHO format verbal autopsy CSV data.

    This class provides read access to the WHO verbal autopsy dataset,
    similar to the R script's read.csv functionality.
    """

    def __init__(self, data_path: str | Path) -> None:
        """Initialize the WHO data reader.

        Args:
            data_path: Path to the WHO format CSV file
        """
        self.data_path = Path(data_path)
        if not self.data_path.exists():
            raise FileNotFoundError(f"Data file not found: {self.data_path}")

    def read_data(
        self,
        nrows: int | None = None,
        na_values: list[str] | None = None
    ) -> pd.DataFrame:
        """Read WHO format data from CSV.

        Args:
            nrows: Number of rows to read (None for all)
            na_values: List of strings to recognize as NA/NaN

        Returns:
            DataFrame containing the WHO verbal autopsy data
        """
        if na_values is None:
            na_values = ["NULL", ""]

        df = pd.read_csv(
            self.data_path,
            nrows=nrows,
            na_values=na_values,
            low_memory=False
        )

        return df

    def get_data_info(self) -> dict[str, Any]:
        """Get basic information about the dataset.

        Returns:
            Dictionary with dataset information (shape, columns, etc.)
        """
        df = self.read_data(nrows=1)

        # Get total rows by reading with no nrows limit
        total_rows = sum(1 for _ in open(self.data_path)) - 1  # -1 for header

        return {
            "file_path": str(self.data_path),
            "total_rows": total_rows,
            "total_columns": len(df.columns),
            "columns": df.columns.tolist(),
            "file_size_mb": self.data_path.stat().st_size / (1024 * 1024)
        }

    def read_subset(self, start: int = 0, limit: int = 10) -> pd.DataFrame:
        """Read a subset of rows from the dataset.

        Args:
            start: Starting row number (0-indexed)
            limit: Number of rows to read

        Returns:
            DataFrame with the requested subset
        """
        df = pd.read_csv(
            self.data_path,
            skiprows=range(1, start + 1) if start > 0 else None,
            nrows=limit,
            na_values=["NULL", ""],
            low_memory=False
        )
        return df

    def get_column_names(self) -> list[str]:
        """Get list of all column names in the dataset.

        Returns:
            List of column names
        """
        # Read just the header
        df = pd.read_csv(self.data_path, nrows=0)
        return df.columns.tolist()
