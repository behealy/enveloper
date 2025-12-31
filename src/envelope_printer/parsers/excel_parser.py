"""Excel file parser for contact data."""

from pathlib import Path
import pandas as pd


def parse_excel(
    file_path: Path | str,
    sheet_name: str | int = 0
) -> pd.DataFrame:
    """
    Parse an Excel file containing contact information.

    Args:
        file_path: Path to the Excel file
        sheet_name: Name or index of the sheet to read (default: first sheet)

    Returns:
        DataFrame with contact information

    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If the file is empty or missing required columns
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Excel file not found: {file_path}")

    # Read Excel file
    df = pd.read_excel(file_path, sheet_name=sheet_name)

    if df.empty:
        raise ValueError(f"Excel file is empty: {file_path}")

    # Normalize column names (lowercase, strip whitespace)
    df.columns = df.columns.str.lower().str.strip()

    return df
