"""Command-line interface for envelope printer."""

from pathlib import Path
import sys

import click

from .config import load_config, create_sample_config
from .envelope import list_envelope_sizes, STANDARD_ENVELOPES
from .parsers import parse_csv, parse_excel
from .pdf_generator import generate_envelopes


@click.group()
def cli():
    """Envelope Printer - Generate printable envelope PDFs from contact lists."""
    pass


@cli.command()
@click.argument("contacts_file", type=click.Path(exists=True))
@click.option(
    "-c",
    "--config",
    type=click.Path(exists=True),
    default="config.yaml",
    help="Path to configuration file (default: config.yaml)",
)
@click.option(
    "-o",
    "--output",
    type=click.Path(),
    help="Output PDF file path (overrides config)",
)
@click.option(
    "--sheet",
    default=0,
    help="Sheet name or index for Excel files (default: 0)",
)
def generate(contacts_file: str, config: str, output: str | None, sheet: int | str):
    """
    Generate envelope PDF from a contact list.

    CONTACTS_FILE: Path to CSV or Excel file containing contact information
    """
    try:
        # Load configuration
        click.echo(f"Loading configuration from {config}...")
        envelope_config = load_config(config)

        # Determine file type and parse
        contacts_path = Path(contacts_file)
        file_ext = contacts_path.suffix.lower()

        click.echo(f"Reading contacts from {contacts_file}...")
        if file_ext == ".csv":
            contacts = parse_csv(contacts_path)
        elif file_ext in [".xlsx", ".xls"]:
            contacts = parse_excel(contacts_path, sheet)
        else:
            click.echo(
                f"Error: Unsupported file format '{file_ext}'. Use .csv, .xlsx, or .xls",
                err=True,
            )
            sys.exit(1)

        click.echo(f"Found {len(contacts)} contacts")

        # Validate we have the required columns
        click.echo("Validating contact data...")
        required_found = True
        if "name" not in contacts.columns and "full_name" not in contacts.columns:
            click.echo("Warning: No 'name' or 'full_name' column found", err=True)
            required_found = False

        if "address" not in contacts.columns and "street" not in contacts.columns:
            click.echo("Warning: No 'address' or 'street' column found", err=True)
            required_found = False

        if not required_found:
            click.echo("\nAvailable columns:", err=True)
            for col in contacts.columns:
                click.echo(f"  - {col}", err=True)
            click.echo(
                "\nPlease ensure your file has at minimum: name, address, city, state, zip",
                err=True,
            )

        # Generate PDF
        output_path = output or envelope_config.output_file
        click.echo(f"\nGenerating envelopes...")
        click.echo(f"  Envelope size: {envelope_config.envelope_size}")
        click.echo(f"  Font: {envelope_config.font.family}")

        result_path = generate_envelopes(envelope_config, contacts, output_path)

        click.echo(f"\nSuccess! PDF generated: {result_path}")
        click.echo(f"Total pages: {len(contacts)}")

    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.option(
    "-o",
    "--output",
    default="config.yaml",
    help="Output path for sample config (default: config.yaml)",
)
def init_config(output: str):
    """Create a sample configuration file."""
    output_path = Path(output)

    if output_path.exists():
        if not click.confirm(f"{output} already exists. Overwrite?"):
            click.echo("Aborted.")
            return

    create_sample_config(output_path)
    click.echo(f"Sample configuration created: {output_path}")
    click.echo("\nEdit this file to configure:")
    click.echo("  - Your return address")
    click.echo("  - Envelope size")
    click.echo("  - Font settings")
    click.echo("  - Address positioning")


@cli.command()
def list_sizes():
    """List all available standard envelope sizes."""
    click.echo("Available standard envelope sizes:\n")

    for size_name in list_envelope_sizes():
        envelope = STANDARD_ENVELOPES[size_name]
        click.echo(f"  {envelope}")

    click.echo("\nYou can also specify a custom size in the configuration file.")


@cli.command()
@click.argument("csv_file", type=click.Path(exists=True))
def validate(csv_file: str):
    """Validate a contact list file without generating PDFs."""
    try:
        contacts_path = Path(csv_file)
        file_ext = contacts_path.suffix.lower()

        if file_ext == ".csv":
            contacts = parse_csv(contacts_path)
        elif file_ext in [".xlsx", ".xls"]:
            contacts = parse_excel(contacts_path)
        else:
            click.echo(
                f"Error: Unsupported file format '{file_ext}'", err=True
            )
            sys.exit(1)

        click.echo(f"File: {csv_file}")
        click.echo(f"Contacts found: {len(contacts)}")
        click.echo(f"\nColumns in file:")
        for col in contacts.columns:
            click.echo(f"  - {col}")

        click.echo(f"\nFirst contact preview:")
        if len(contacts) > 0:
            first = contacts.iloc[0]
            for col in contacts.columns:
                click.echo(f"  {col}: {first[col]}")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


def main():
    """Main entry point."""
    cli()


if __name__ == "__main__":
    main()
