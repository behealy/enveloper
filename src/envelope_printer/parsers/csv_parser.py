"""CSV file parser for contact data."""

from pathlib import Path
import pandas as pd


def parse_csv(file_path: Path | str) -> pd.DataFrame:
    """
    Parse a CSV file containing contact information.

    Args:
        file_path: Path to the CSV file

    Returns:
        DataFrame with contact information

    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If the file is empty or missing required columns
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    # Read CSV file
    df = pd.read_csv(file_path)

    if df.empty:
        raise ValueError(f"CSV file is empty: {file_path}")

    # Normalize column names (lowercase, strip whitespace)
    df.columns = df.columns.str.lower().str.strip()

    return df


def validate_contacts(df: pd.DataFrame) -> tuple[bool, list[str]]:
    """
    Validate that the DataFrame has the necessary contact information.

    This function checks for various common column name patterns.

    Args:
        df: DataFrame to validate

    Returns:
        Tuple of (is_valid, list_of_missing_fields)
    """
    required_fields = {
        "name": ["name", "full_name", "fullname", "recipient", "contact"],
        "address": ["address", "street", "address1", "street_address"],
    }

    missing = []
    found_columns = {}

    for field, possible_names in required_fields.items():
        found = False
        for col_name in possible_names:
            if col_name in df.columns:
                found_columns[field] = col_name
                found = True
                break

        if not found:
            missing.append(f"{field} (tried: {', '.join(possible_names)})")

    is_valid = len(missing) == 0
    return is_valid, missing
