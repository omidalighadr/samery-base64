"""Command-line access to Samery's local Base64 converter."""

import argparse
from pathlib import Path
import sys

from . import __version__, decode_text, encode_bytes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="samery-base64", description=__doc__)
    parser.add_argument(
        "--version", action="version", version=f"samery-base64 {__version__}"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    encode = commands.add_parser("encode", help="Encode UTF-8 text or raw bytes")
    decode = commands.add_parser(
        "decode", help="Decode standard or URL-safe Base64 to bytes"
    )
    for command in (encode, decode):
        source = command.add_mutually_exclusive_group()
        source.add_argument(
            "value", nargs="?", help="Input text, or omit to read standard input"
        )
        source.add_argument(
            "-f", "--file", type=Path, help="Read input bytes from a local file"
        )
    encode.add_argument(
        "--url-safe", action="store_true", help="Use the URL-safe alphabet"
    )
    encode.add_argument(
        "--no-padding", action="store_true", help="Omit trailing = characters"
    )
    args = parser.parse_args(argv)

    if args.value is None and args.file is None and sys.stdin.isatty():
        parser.error(
            "Provide input text, use --file, or pipe bytes into standard input."
        )
    try:
        if args.value is not None:
            data = args.value.encode("utf-8")
        elif args.file is not None:
            data = args.file.read_bytes()
        else:
            data = sys.stdin.buffer.read()
    except (OSError, UnicodeError):
        print("Could not read the input.", file=sys.stderr)
        return 2

    try:
        if args.command == "encode":
            result = (
                encode_bytes(
                    data, url_safe=args.url_safe, no_padding=args.no_padding
                ).encode("ascii")
                + b"\n"
            )
        else:
            result = decode_text(data.decode("ascii"))
    except (ValueError, UnicodeError):
        print("Invalid Base64 input. Check the alphabet and padding.", file=sys.stderr)
        return 1

    try:
        sys.stdout.buffer.write(result)
        sys.stdout.buffer.flush()
    except OSError:
        return 2
    return 0
