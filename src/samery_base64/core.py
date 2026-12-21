"""The local Base64 conversion logic used by Samery."""

import base64
import binascii
import re


def encode_bytes(
    data: bytes, *, url_safe: bool = False, no_padding: bool = False
) -> str:
    """Encode arbitrary bytes with standard or URL-safe Base64."""
    encoded = (base64.urlsafe_b64encode if url_safe else base64.b64encode)(data).decode(
        "ascii"
    )
    return encoded.rstrip("=") if no_padding else encoded


def encode_text(value: str, *, url_safe: bool = False, no_padding: bool = False) -> str:
    """Encode UTF-8 text with standard or URL-safe Base64."""
    return encode_bytes(value.encode("utf-8"), url_safe=url_safe, no_padding=no_padding)


def decode_text(value: str) -> bytes:
    """Accept standard and URL-safe Base64 with or without valid padding."""
    clean = re.sub(r"[ \t\r\n]+", "", value)
    if not clean:
        return b""
    if not re.fullmatch(r"[A-Za-z0-9+/_-]+={0,2}", clean):
        raise ValueError("Invalid Base64 characters.")
    if any(c in clean for c in "+/") and any(c in clean for c in "-_"):
        raise ValueError("Mixed Base64 alphabets.")
    if "=" in clean:
        if len(clean) % 4:
            raise ValueError("Invalid Base64 padding.")
        padded = clean
    else:
        if len(clean) % 4 == 1:
            raise ValueError("Invalid Base64 length.")
        padded = clean + "=" * (-len(clean) % 4)
    try:
        data = base64.b64decode(padded, altchars=b"-_", validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("Invalid Base64 input.") from None
    # Reject noncanonical padding and nonzero unused bits rather than guessing.
    canonical = base64.b64encode(data).decode("ascii")
    if padded.translate(str.maketrans("-_", "+/")) != canonical:
        raise ValueError("Invalid Base64 padding or trailing bits.")
    return data
