"""Configuration file handling."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import yaml


@dataclass
class AddressConfig:
    """Configuration for an address."""

    name: str
    street: str
    city: str
    state: str
    zip: str
    country: str = ""

    def format_multiline(self) -> list[str]:
        """Format address as multiple lines for printing."""
        lines = [self.name, self.street, f"{self.city}, {self.state} {self.zip}"]
        if self.country:
            lines.append(self.country)
        return lines


@dataclass
class FontConfig:
    """Configuration for fonts."""

    family: str = "Helvetica"
    path: str | None = None
    return_address_size: int = 10
    recipient_address_size: int = 12


@dataclass
class PositionConfig:
    """Configuration for address positioning (in inches from edges)."""

    return_address_left: float = 0.5
    return_address_top: float = 0.5
    recipient_address_left: float = 2.5
    recipient_address_top: float = 2.0


@dataclass
class EnvelopeConfig:
    """Main configuration for envelope printing."""

    return_address: AddressConfig
    envelope_size: str = "#10"
    custom_width: float | None = None
    custom_height: float | None = None
    custom_unit: str = "inches"
    font: FontConfig = field(default_factory=FontConfig)
    position: PositionConfig = field(default_factory=PositionConfig)
    output_file: str = "envelopes.pdf"


def load_config(config_path: Path | str) -> EnvelopeConfig:
    """
    Load configuration from a YAML file.

    Args:
        config_path: Path to the YAML configuration file

    Returns:
        EnvelopeConfig object

    Raises:
        FileNotFoundError: If the config file doesn't exist
        ValueError: If the config file is invalid
    """
    config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path) as f:
        data = yaml.safe_load(f)

    if not data:
        raise ValueError(f"Configuration file is empty: {config_path}")

    # Parse return address
    if "return_address" not in data:
        raise ValueError("Configuration must include 'return_address'")

    return_addr_data = data["return_address"]
    return_address = AddressConfig(
        name=return_addr_data.get("name", ""),
        street=return_addr_data.get("street", ""),
        city=return_addr_data.get("city", ""),
        state=return_addr_data.get("state", ""),
        zip=return_addr_data.get("zip", ""),
        country=return_addr_data.get("country", ""),
    )

    # Parse font config
    font_data = data.get("font", {})
    font = FontConfig(
        family=font_data.get("family", "Helvetica"),
        path=font_data.get("path"),
        return_address_size=font_data.get("return_address_size", 10),
        recipient_address_size=font_data.get("recipient_address_size", 12),
    )

    # Parse position config
    pos_data = data.get("position", {})
    position = PositionConfig(
        return_address_left=pos_data.get("return_address_left", 0.5),
        return_address_top=pos_data.get("return_address_top", 0.5),
        recipient_address_left=pos_data.get("recipient_address_left", 2.5),
        recipient_address_top=pos_data.get("recipient_address_top", 2.0),
    )

    # Create main config
    config = EnvelopeConfig(
        return_address=return_address,
        envelope_size=data.get("envelope_size", "#10"),
        custom_width=data.get("custom_width"),
        custom_height=data.get("custom_height"),
        custom_unit=data.get("custom_unit", "inches"),
        font=font,
        position=position,
        output_file=data.get("output_file", "envelopes.pdf"),
    )

    return config


def create_sample_config(output_path: Path | str) -> None:
    """
    Create a sample configuration file.

    Args:
        output_path: Path where the sample config will be written
    """
    sample = {
        "return_address": {
            "name": "Your Name",
            "street": "123 Your Street",
            "city": "Your City",
            "state": "ST",
            "zip": "12345",
            "country": "",
        },
        "envelope_size": "#10",
        "font": {
            "family": "Helvetica",
            "path": None,
            "return_address_size": 10,
            "recipient_address_size": 12,
        },
        "position": {
            "return_address_left": 0.5,
            "return_address_top": 0.5,
            "recipient_address_left": 2.5,
            "recipient_address_top": 2.0,
        },
        "output_file": "envelopes.pdf",
    }

    output_path = Path(output_path)
    with open(output_path, "w") as f:
        yaml.dump(sample, f, default_flow_style=False, sort_keys=False)
