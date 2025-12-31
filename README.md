# Envelope Printer

A Python CLI tool that generates printable envelope PDFs from contact lists in CSV or Excel format.

## Features

- **Multiple input formats**: Supports both CSV and Excel (.xlsx, .xls) files
- **Standard envelope sizes**: Includes common sizes (#10, #9, A2, A6, A7, 6×9, 9×12)
- **Custom envelope sizes**: Specify dimensions in inches or millimeters
- **Custom fonts**: Load any TrueType font (TTF) or OpenType font (OTF)
- **Multi-page PDFs**: Generates a single PDF with one envelope per page
- **Flexible configuration**: YAML-based configuration for easy customization
- **Address positioning**: Configurable margins and positioning for return and recipient addresses

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for dependency management.

```bash
# Install dependencies
uv sync

# Or install the package
uv pip install -e .
```

## Quick Start

### 1. Create a configuration file

```bash
uv run envelope-printer init-config
```

This creates a `config.yaml` file with default settings. Edit it to add your return address and preferences:

```yaml
return_address:
  name: Your Name
  street: 123 Your Street
  city: Your City
  state: ST
  zip: '12345'
  country: ''
envelope_size: '#10'
font:
  family: Helvetica
  path: null
  return_address_size: 10
  recipient_address_size: 12
position:
  return_address_left: 0.5
  return_address_top: 0.5
  recipient_address_left: 2.5
  recipient_address_top: 2.0
output_file: envelopes.pdf
```

### 2. Prepare your contact list

Create a CSV or Excel file with your contacts. Required columns:
- `name` (or `full_name`, `fullname`, `recipient`)
- `address` (or `street`, `address1`)
- `city`
- `state`
- `zip` (or `zipcode`, `postal_code`)

Optional columns:
- `address2` (for apartment numbers, etc.)
- `country`

Example CSV (`contacts.csv`):
```csv
name,address,city,state,zip
John Smith,123 Main Street,Springfield,IL,62701
Jane Doe,456 Oak Avenue,Portland,OR,97201
```

### 3. Generate envelopes

```bash
uv run envelope-printer generate contacts.csv
```

This creates `envelopes.pdf` with one envelope per page, ready to print!

## Commands

### `generate`

Generate envelope PDF from a contact list.

```bash
uv run envelope-printer generate CONTACTS_FILE [OPTIONS]

Options:
  -c, --config PATH    Path to configuration file (default: config.yaml)
  -o, --output PATH    Output PDF file path (overrides config)
  --sheet TEXT         Sheet name or index for Excel files (default: 0)
```

Examples:
```bash
# Basic usage
uv run envelope-printer generate contacts.csv

# Use custom config file
uv run envelope-printer generate contacts.csv -c my_config.yaml

# Specify output file
uv run envelope-printer generate contacts.csv -o my_envelopes.pdf

# Use specific Excel sheet
uv run envelope-printer generate contacts.xlsx --sheet "Sheet2"
```

### `init-config`

Create a sample configuration file.

```bash
uv run envelope-printer init-config [OPTIONS]

Options:
  -o, --output PATH    Output path for sample config (default: config.yaml)
```

### `list-sizes`

List all available standard envelope sizes.

```bash
uv run envelope-printer list-sizes
```

Output:
```
#10 Business: 9.5" × 4.125" (241.3mm × 104.8mm)
#9: 8.875" × 3.875" (225.4mm × 98.4mm)
#6 3/4: 6.5" × 3.625" (165.1mm × 92.1mm)
A2: 5.75" × 4.375" (146.0mm × 111.1mm)
A6: 6.5" × 4.75" (165.1mm × 120.6mm)
A7: 7.25" × 5.25" (184.1mm × 133.3mm)
6×9 Booklet: 9.0" × 6.0" (228.6mm × 152.4mm)
9×12 Catalog: 12.0" × 9.0" (304.8mm × 228.6mm)
```

### `validate`

Validate a contact list file without generating PDFs.

```bash
uv run envelope-printer validate contacts.csv
```

This shows:
- Number of contacts found
- Available columns
- Preview of first contact

## Configuration

### Envelope Sizes

Use standard sizes by name:
```yaml
envelope_size: '#10'
```

Or specify custom dimensions:
```yaml
custom_width: 9.5
custom_height: 4.125
custom_unit: inches  # or 'mm'
```

### Custom Fonts

To use a custom font (e.g., a specific TTF file):

```yaml
font:
  family: MyFont
  path: /path/to/font.ttf
  return_address_size: 10
  recipient_address_size: 12
```

If no path is specified, it uses built-in PDF fonts (Helvetica, Times-Roman, Courier).

### Address Positioning

All positions are in inches from the edges:

```yaml
position:
  return_address_left: 0.5   # Distance from left edge
  return_address_top: 0.5    # Distance from top edge
  recipient_address_left: 2.5
  recipient_address_top: 2.0
```

## CSV/Excel Column Flexibility

The tool recognizes various column naming conventions:

| Data | Recognized Column Names |
|------|-------------------------|
| Name | name, full_name, fullname, recipient, contact |
| Street | address, street, address1, street_address |
| Street 2 | address2, street2, address_line_2 |
| City | city |
| State | state |
| ZIP | zip, zipcode, zip_code, postal_code |
| Country | country |

## Development

### Project Structure

```
envelope_printer/
├── src/
│   └── envelope_printer/
│       ├── __init__.py
│       ├── cli.py              # Command-line interface
│       ├── config.py           # Configuration handling
│       ├── envelope.py         # Envelope size definitions
│       ├── pdf_generator.py   # PDF creation logic
│       └── parsers/
│           ├── __init__.py
│           ├── csv_parser.py
│           └── excel_parser.py
├── pyproject.toml
└── README.md
```

### Running Tests

```bash
# Validate a test file
uv run envelope-printer validate sample_contacts.csv

# Generate test envelopes
uv run envelope-printer generate sample_contacts.csv
```

## License

MIT

## Contributing

Contributions welcome! Please feel free to submit a Pull Request.
