"""Envelope size definitions and utilities."""

from dataclasses import dataclass
from typing import Literal


@dataclass
class EnvelopeSize:
    """Represents an envelope size with dimensions in inches."""

    name: str
    width_inches: float
    height_inches: float

    @property
    def width_mm(self) -> float:
        """Width in millimeters."""
        return self.width_inches * 25.4

    @property
    def height_mm(self) -> float:
        """Height in millimeters."""
        return self.height_inches * 25.4

    @property
    def width_points(self) -> float:
        """Width in points (PDF units, 72 points = 1 inch)."""
        return self.width_inches * 72

    @property
    def height_points(self) -> float:
        """Height in points (PDF units, 72 points = 1 inch)."""
        return self.height_inches * 72

    def __str__(self) -> str:
        return f"{self.name}: {self.width_inches}\" × {self.height_inches}\" ({self.width_mm:.1f}mm × {self.height_mm:.1f}mm)"


# Standard envelope sizes
STANDARD_ENVELOPES = {
    "#10": EnvelopeSize("#10 Business", 9.5, 4.125),
    "#9": EnvelopeSize("#9", 8.875, 3.875),
    "#6-3/4": EnvelopeSize("#6 3/4", 6.5, 3.625),
    "A2": EnvelopeSize("A2", 5.75, 4.375),
    "A6": EnvelopeSize("A6", 6.5, 4.75),
    "A7": EnvelopeSize("A7", 7.25, 5.25),
    "6x9": EnvelopeSize("6×9 Booklet", 9.0, 6.0),
    "9x12": EnvelopeSize("9×12 Catalog", 12.0, 9.0),
}


UnitType = Literal["inches", "mm"]


def create_custom_envelope(
    width: float,
    height: float,
    unit: UnitType = "inches",
    name: str = "Custom"
) -> EnvelopeSize:
    """
    Create a custom envelope size.

    Args:
        width: Width of the envelope
        height: Height of the envelope
        unit: Unit of measurement ("inches" or "mm")
        name: Name for the custom envelope

    Returns:
        EnvelopeSize object with the specified dimensions
    """
    if unit == "mm":
        width_inches = width / 25.4
        height_inches = height / 25.4
    else:
        width_inches = width
        height_inches = height

    return EnvelopeSize(name, width_inches, height_inches)


def get_envelope(size_name: str) -> EnvelopeSize:
    """
    Get an envelope by name.

    Args:
        size_name: Name of the standard envelope size

    Returns:
        EnvelopeSize object

    Raises:
        KeyError: If the envelope size is not found
    """
    if size_name not in STANDARD_ENVELOPES:
        available = ", ".join(STANDARD_ENVELOPES.keys())
        raise KeyError(f"Envelope size '{size_name}' not found. Available sizes: {available}")

    return STANDARD_ENVELOPES[size_name]


def list_envelope_sizes() -> list[str]:
    """Return a list of available standard envelope sizes."""
    return list(STANDARD_ENVELOPES.keys())
