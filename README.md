# Samery Base64

**A lightweight Base64 encoder and decoder for your terminal and Python applications.**

The portable conversion library behind Samery's Base64 tool supports text and arbitrary bytes with Python's standard library. All conversion takes place locally.

## Features

- Standard and URL-safe Base64 alphabets.
- Optional padding when encoding, with automatic padding recognition when decoding.
- UTF-8 text, including Persian, accented characters and emoji.
- Binary input and output through standard streams or local files.
- Strict validation of malformed input, mixed alphabets and noncanonical trailing bits.
- No third-party runtime dependencies.

## Installation

Python 3.10 or later is required. Install from GitHub using Git and pip.

```sh
python3 -m pip install git+https://github.com/omidalighadr/samery-base64.git
samery-base64 --version
```

For development in a virtual environment:

```sh
git clone https://github.com/omidalighadr/samery-base64.git
cd samery-base64
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

## Usage

### Encode text

```sh
samery-base64 encode "Hello, Samery!"
```

```text
SGVsbG8sIFNhbWVyeSE=
```

Use the URL-safe alphabet and omit trailing padding if your application requires it.

```sh
samery-base64 encode "Hello, Samery!" --url-safe --no-padding
```

### Decode Base64

```sh
samery-base64 decode "SGVsbG8sIFNhbWVyeSE="
```

```text
Hello, Samery!
```

Both alphabets and valid padded or unpadded strings are accepted. Line breaks
and ASCII spaces in the encoded input are ignored.

### Work with files or pipes

Encode any local file into a Base64 text file, then recover the original bytes.

```sh
samery-base64 encode --file input.bin > encoded.txt
samery-base64 decode --file encoded.txt > recovered.bin
```

Standard input also works.

```sh
printf '%s' 'سلام سامری' | samery-base64 encode
printf '%s' 'SGVsbG8=' | samery-base64 decode
```

Encoding writes one newline after the Base64 string. Decoding writes the
original bytes with their original whitespace, including any final newline
contained in the payload. Redirect binary output to a file.

## Python API

```python
from samery_base64 import encode_text, encode_bytes, decode_text

encoded = encode_text("سلام سامری", url_safe=True, no_padding=True)
original = decode_text(encoded).decode("utf-8")

binary = b"\x00\xff\x80"
restored = decode_text(encode_bytes(binary))
assert restored == binary
```

`decode_text` returns bytes. Decode those bytes as UTF-8 when the original
payload is text. It raises `ValueError` on malformed Base64.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Conversion completed |
| 1 | Invalid Base64 input |
| 2 | Invalid arguments or input/output error |

Base64 is a reversible encoding format. The CLI avoids network requests and
does not include input content in error messages.

## Tests

```sh
python -m unittest discover -s tests -v
```

The test suite checks standard Base64 vectors, padding, URL-safe variants,
Unicode, binary round trips, malformed input, file input and shell pipelines.
