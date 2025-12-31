"""Envelope Printer - Generate printable envelope PDFs from contact lists."""

from .cli import main
from .config import load_config, create_sample_config, EnvelopeConfig
from .envelope import (
    EnvelopeSize,
    get_envelope,
    create_custom_envelope,
    list_envelope_sizes,
)
from .parsers import parse_csv, parse_excel
from .pdf_generator import generate_envelopes

__version__ = "0.1.0"

__all__ = [
    "main",
    "load_config",
    "create_sample_config",
    "EnvelopeConfig",
    "EnvelopeSize",
    "get_envelope",
    "create_custom_envelope",
    "list_envelope_sizes",
    "parse_csv",
    "parse_excel",
    "generate_envelopes",
]
