"""PDF generation for envelopes."""

from pathlib import Path
from typing import Any

import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from .config import EnvelopeConfig, AddressConfig
from .envelope import EnvelopeSize, get_envelope, create_custom_envelope


class EnvelopePDFGenerator:
    """Generates PDF files with envelopes."""

    def __init__(self, config: EnvelopeConfig):
        """
        Initialize the PDF generator.

        Args:
            config: Configuration for envelope printing
        """
        self.config = config
        self.envelope_size = self._get_envelope_size()
        self.font_name = self._setup_font()

    def _get_envelope_size(self) -> EnvelopeSize:
        """Get the envelope size from config."""
        if self.config.custom_width and self.config.custom_height:
            return create_custom_envelope(
                self.config.custom_width,
                self.config.custom_height,
                self.config.custom_unit,  # type: ignore
                "Custom",
            )
        return get_envelope(self.config.envelope_size)

    def _setup_font(self) -> str:
        """Set up custom font if specified, return font name."""
        if self.config.font.path:
            font_path = Path(self.config.font.path)
            if not font_path.exists():
                raise FileNotFoundError(f"Font file not found: {font_path}")

            # Register the custom font
            font_name = self.config.font.family
            pdfmetrics.registerFont(TTFont(font_name, str(font_path)))
            return font_name

        # Use built-in font
        return self.config.font.family
    
    def _draw_address_centered(
        self,
        c: canvas.Canvas,
        address_lines: list[str],
        x: float,
        y: float,
        font_size: int,
    ) -> None:
        """
        Draw an address on the canvas.

        Args:
            c: Canvas to draw on
            address_lines: List of address lines
            x: X coordinate (in points)
            y: Y coordinate (in points)
            font_size: Font size
        """
        c.setFont(self.font_name, font_size)
        xoff = x
        maxwidth = 0
        offsets = []
        for line in address_lines:
            offsets.append(c.stringWidth(line, self.font_name, font_size))
        maxwidth = max(*offsets)
        # xoff = x + maxwidth/2.0
        print(x, maxwidth, xoff)

        # Draw each line of the address
        line_height = font_size + 5
        for i, line in enumerate(address_lines):
            yoff = y - (i * line_height)
            c.drawCentredString(xoff, yoff, line)

    def _draw_address(
        self,
        c: canvas.Canvas,
        address_lines: list[str],
        x: float,
        y: float,
        font_size: int,
        alignment: str | None = None
    ) -> None:
        """
        Draw an address on the canvas.

        Args:
            c: Canvas to draw on
            address_lines: List of address lines
            x: X coordinate (in points)
            y: Y coordinate (in points)
            font_size: Font size
        """
       
        c.setFont(self.font_name, font_size)
        xoff = x
        maxwidth = 0
        if alignment == "center":
            offsets = []
            for line in address_lines:
                offsets.append(c.stringWidth(line, self.font_name, font_size))
            maxwidth = max(*offsets)
            xoff = x + maxwidth/2.0
            print(x, maxwidth, xoff)

        # Draw each line of the address
        line_height = font_size + 4
        for i, line in enumerate(address_lines):
            yoff = y - (i * line_height)
            if alignment == "center":
                # c.rect(x=xoff, y=yoff, width=maxwidth, height=50, stroke=3, fill=0)
                # c.line(xoff, yoff, xoff+maxwidth, yoff)
                c.drawCentredString(xoff, yoff, line)
            else:
                c.drawString(x, y - (i * line_height), line)

    def _format_recipient_address(self, row: pd.Series) -> list[str]:
        """
        Format recipient address from a DataFrame row.

        This function tries to handle various column naming conventions.

        Args:
            row: DataFrame row containing address data

        Returns:
            List of address lines
        """
        lines = []

        # Name - try various column names
        name_fields = ["name", "full_name", "fullname", "recipient", "contact"]
        for field in name_fields:
            if field in row.index and pd.notna(row[field]):
                lines.append(str(row[field]))
                break

        # Street address
        street_fields = ["address", "street", "address1", "street_address"]
        for field in street_fields:
            if field in row.index and pd.notna(row[field]):
                lines.append(str(row[field]))
                break

        # Address line 2 (optional)
        street2_fields = ["address2", "street2", "address_line_2"]
        for field in street2_fields:
            if field in row.index and pd.notna(row[field]) and str(row[field]).strip():
                lines.append(str(row[field]))
                break

        # City, State, ZIP
        city = None
        state = None
        zip_code = None

        city_fields = ["city"]
        for field in city_fields:
            if field in row.index and pd.notna(row[field]):
                city = str(row[field])
                break

        state_fields = ["state"]
        for field in state_fields:
            if field in row.index and pd.notna(row[field]):
                state = str(row[field])
                break

        zip_fields = ["zip", "zipcode", "zip_code", "postal_code"]
        for field in zip_fields:
            if field in row.index and pd.notna(row[field]):
                zip_code = str(row[field])
                break

        # Combine city, state, zip
        if city and state and zip_code:
            lines.append(f"{city}, {state} {zip_code}")
        elif city and state:
            lines.append(f"{city}, {state}")
        elif city:
            lines.append(city)

        # Country (optional)
        country_fields = ["country"]
        for field in country_fields:
            if field in row.index and pd.notna(row[field]) and str(row[field]).strip():
                country_val = str(row[field])
                # Only add country if it's not USA/US (common case)
                if country_val.upper() not in ["USA", "US", "UNITED STATES"]:
                    lines.append(country_val)
                break

        return lines

    def generate_pdf(
        self,
        contacts: pd.DataFrame,
        output_path: Path | str,
    ) -> None:
        """
        Generate a PDF with envelopes for all contacts.

        Args:
            contacts: DataFrame containing contact information
            output_path: Path where the PDF will be saved
        """
        output_path = Path(output_path)

        # Create canvas with envelope dimensions
        c = canvas.Canvas(
            str(output_path),
            pagesize=(self.envelope_size.width_points, self.envelope_size.height_points),
        )

        # Convert positions from inches to points
        return_x = self.config.position.return_address_left * 72
        return_y = (
            self.envelope_size.height_points
            - (self.config.position.return_address_top * 72)
        )

        recipient_x = self.config.position.recipient_address_left * 72
        recipient_y = (
            self.envelope_size.height_points
            - (self.config.position.recipient_address_top * 72)
        )

        # Get return address lines
        return_address_lines = self.config.return_address.format_multiline()

        # Generate a page for each contact
        for idx, row in contacts.iterrows():
            # Draw return address
            self._draw_address(
                c,
                return_address_lines,
                return_x,
                return_y,
                self.config.font.return_address_size,
                "center"
            )

            # Draw recipient address
            recipient_lines = self._format_recipient_address(row)
            self._draw_address_centered(
                c,
                recipient_lines,
                recipient_x,
                recipient_y,
                self.config.font.recipient_address_size
            )

            # Create new page for next envelope
            c.showPage()

        # Save the PDF
        c.save()


def generate_envelopes(
    config: EnvelopeConfig,
    contacts: pd.DataFrame,
    output_path: Path | str | None = None,
) -> Path:
    """
    Generate envelope PDF from configuration and contact data.

    Args:
        config: Envelope configuration
        contacts: DataFrame with contact information
        output_path: Optional output path (uses config.output_file if not specified)

    Returns:
        Path to the generated PDF file
    """
    if output_path is None:
        output_path = Path(config.output_file)

    generator = EnvelopePDFGenerator(config)
    generator.generate_pdf(contacts, output_path)

    return Path(output_path)
