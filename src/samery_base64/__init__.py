"""Portable Base64 encoder and decoder."""

from .core import decode_text, encode_bytes, encode_text

__version__ = "0.1.0"
__all__ = ["decode_text", "encode_bytes", "encode_text", "__version__"]
